"""Helpers for the tagMeshOps nodes.

    import tag_mesh_ops as tmo
    tmo.list_tags("pCube1")                                  # {'face': [...], 'edge': [...], 'vertex': [...]}
    ext = tmo.extrude("pCube1", ["roof"], divisions=3, thickness=2)      # emits gpuExtrude1_top, ...
    bev = tmo.bevel("pCube1", ["gpuExtrude1_topBorder", "gpuExtrude1_rails"], width=0.1, segments=3)
    tmo.delete("pCube1", ["gpuExtrude1_top"])                 # faces: open the cap; edges/verts: dissolve
    tmo.smooth("pCube1", ["roof"], divisions=2)                 # subdivide + smooth just those faces
    tmo.extrude("pCube1", ["roof"], curve="curve1", divisions=12)   # follow a curve
    tmo.add_group(bev, "gpuExtrude1_baseBorder", name="base")
    tmo.transform("pCube1", ["roof_top"], translate=(0, 0.5, 0), falloffRadius=1.0)
    tmo.bridge("pCube1", [("holeA", "holeB")], divisions=4, curvature=0.5)
    tmo.merge_vertices("pCube1", ["seam"], distance=0.01)
    tmo.insert_loop("pCube1", ["ringEdge"], count=2)
    tmo.fill_holes("pCube1", ["tagDelete1_holeBorder"], fillMode=1)
Output tags are named <node>_<what> (or <tagPrefix><what> when tagPrefix is set), plus <groupName>_<what>.
    tmo.mirror("pCube1", axis=0, pivot=0.0)                      # whole mesh
    gen, curves, mesher, mesh = tmo.vessel("curve1", generations=4, splitRatio=0.4)   # editable curves -> mesh
    node, mesh = tmo.combine(["pCube1", "pSphere1"])        # live; then e.g. tmo.smooth(mesh, ["tagCombine1_pSphere1"])
    tmo.assign_material("pCube1", ["roof"], "lambert2")        # per-face material that follows the tag
    tmo.copy_ops("pCube1", ["pCube2", "pCube3"])            # same ops on other meshes (by tag name)
    tmo.swap_base("pCube1", "pSphere1")                       # the ops now start from pSphere1, live
"""
from maya import cmds
import maya.api.OpenMaya as om

PLUGIN = "briansPlugins"  # tagMeshOps nodes live in briansPlugins.mll
_GROUP_ATTR = {"gpuExtrude": "extrudeGroup", "tagBevel": "bevelGroup", "tagDelete": "deleteGroup",
              "tagTransform": "transformGroup", "tagMergeVertices": "mergeGroup", "tagInsertLoop": "loopGroup",
              "tagFillHoles": "fillGroup", "tagMirror": "mirrorGroup", "tagSmooth": "smoothGroup"}

# tag types each op can use, best first (for picking a default tag)
_OP_TAG_KINDS = {"extrude": ["face"], "bevel": ["edge", "face", "vertex"], "delete": ["face", "edge", "vertex"],
                 "transform": ["face", "edge", "vertex"], "smooth": ["face"], "loop": ["edge"],
                 "merge": ["vertex", "edge", "face"], "fill": ["edge"], "mirror": ["face"]}


def _load():
    if not cmds.pluginInfo(PLUGIN, q=True, loaded=True):
        cmds.loadPlugin(PLUGIN)


def _shape(obj):
    if cmds.nodeType(obj) == "mesh":
        return obj
    shapes = cmds.listRelatives(obj, s=True, ni=True, type="mesh", f=True) or []
    if not shapes:
        raise RuntimeError("%s has no mesh shape" % obj)
    return shapes[0]


def list_tags(obj):
    """Component tags on the mesh's evaluated output, by type."""
    return _plug_tags(_shape(obj) + ".outMesh")


def input_tags(node):
    """Tags reaching a tagMeshOps node's inMesh, as UI items: ['[f] roof', '[e] rails', ...]."""
    try:
        tags = _plug_tags(node + ".inMesh")
    except RuntimeError:
        return []
    return ["[%s] %s" % (k[0], t) for k in ("face", "edge", "vertex") for t in sorted(tags[k])]


def _plug_tags(plug_name):
    plug = om.MSelectionList().add(plug_name).getPlug(0)
    data = plug.asMObject()
    if data.isNull():
        return {"face": [], "edge": [], "vertex": []}
    geo = om.MFnGeometryData(data)
    kinds = {om.MFn.kMeshPolygonComponent: "face", om.MFn.kMeshEdgeComponent: "edge",
             om.MFn.kMeshVertComponent: "vertex"}
    out = {"face": [], "edge": [], "vertex": []}
    for key in geo.componentTags():
        comp = geo.componentTagContents(key)
        if not comp.isNull() and comp.apiType() in kinds:
            out[kinds[comp.apiType()]].append(key)
    return out


def tag_items(obj):
    """list_tags flattened for a UI list: ['[f] roof', '[e] extrude_rails', ...]."""
    tags = list_tags(obj)
    return ["[%s] %s" % (k[0], t) for k in ("face", "edge", "vertex") for t in sorted(tags[k])]


def has_history(obj):
    return bool(cmds.listConnections(_shape(obj) + ".inMesh", s=True, d=False))


def target_from_selection():
    """Mesh transform for the selection. A selected tagMeshOps node resolves to the mesh it feeds."""
    for item in cmds.ls(sl=True, o=True, l=True) or []:
        kind = cmds.nodeType(item)
        if kind in _GROUP_ATTR or kind in ("tagBridge", "tagCreate"):
            shapes = [s for s in cmds.ls(cmds.listHistory(item, f=True) or [], type="mesh")
                      if not cmds.getAttr(s + ".intermediateObject")]
            if shapes:
                return cmds.listRelatives(shapes[0], p=True)[0]
        elif kind == "mesh":
            return cmds.listRelatives(item, p=True)[0]
        elif cmds.listRelatives(item, s=True, ni=True, type="mesh"):
            return item.split("|")[-1]
    return None


def _write_tag(shape, name, items):
    """Stores component tag `name` (items like 'f[3]', 'e[0:5]', 'vtx[*]') on the mesh's evaluated output."""
    if has_history(shape):
        # Tags on the shape would sit after the history; store them in a tagCreate node at its end instead
        # (before a tagMaterial, which has to stay last).
        _load()
        dst = shape + ".inMesh"
        src = cmds.listConnections(dst, s=True, d=False, p=True)[0]
        if cmds.nodeType(src.split(".")[0]) == "tagMaterial":
            dst = src.split(".")[0] + ".inMesh"
            src = cmds.listConnections(dst, s=True, d=False, p=True)[0]
        node = src.split(".")[0]
        if cmds.nodeType(node) != "tagCreate":
            node = cmds.createNode("tagCreate", skipSelect=True)
            cmds.connectAttr(src, node + ".inMesh")
            cmds.connectAttr(node + ".outMesh", dst, f=True)
        multi, name_attr, comp_attr = node + ".tag", "tagName", "tagComponents"
    else:
        multi, name_attr, comp_attr = shape + ".componentTags", "componentTagName", "componentTagContents"
    indices = cmds.getAttr(multi, mi=True) or []
    idx = next((i for i in indices if cmds.getAttr("%s[%d].%s" % (multi, i, name_attr)) == name),
               max(indices) + 1 if indices else 0)
    base = "%s[%d]." % (multi, idx)
    cmds.setAttr(base + name_attr, name, type="string")
    cmds.setAttr(base + comp_attr, len(items), *items, type="componentList")
    return name


def tag_selection(name):
    """Store the selected faces, edges or vertices as component tag `name` on the mesh shape."""
    comps = [c for c in cmds.ls(sl=True) or [] if "." in c and "[" in c]
    if not comps:
        raise RuntimeError("Select faces, edges or vertices first")
    objs = {c.rsplit(".", 1)[0] for c in comps}
    kinds = {c.rsplit(".", 1)[1].split("[")[0] for c in comps}
    if len(objs) > 1:
        raise RuntimeError("Components must come from one mesh")
    if len(kinds) > 1 or not kinds <= {"f", "e", "vtx"}:
        raise RuntimeError("Select only faces, only edges or only vertices")
    return _write_tag(_shape(objs.pop()), name, [c.rsplit(".", 1)[1] for c in comps])


_KIND_CODE = {"face": "f", "edge": "e", "vertex": "vtx"}
_KIND_WORD = {"f": "Faces", "e": "Edges", "vtx": "Verts"}
_TO_KIND = {"f": {"toFace": True}, "e": {"toEdge": True}, "vtx": {"toVertex": True}}


def _free_tag_name(shape, base):
    have = set(t for kind in _plug_tags(shape + ".outMesh").values() for t in kind)
    n = 1
    while "%s%d" % (base, n) in have:
        n += 1
    return "%s%d" % (base, n)


def selection_tag(op, whole=True):
    """For an op button: selected faces/edges/vertices become a new tag (converted to what `op` uses), named
    <op>Sel1, <op>Sel2 ...; with whole=True a selected object gets a tag of all its faces/edges/vertices.
    Returns the tag name, or '' when there is nothing to tag."""
    kinds = [_KIND_CODE[k] for k in _OP_TAG_KINDS.get(op, ["face", "edge", "vertex"])]
    comps = [c for c in cmds.ls(sl=True) or [] if "." in c and "[" in c]
    comps = [c for c in comps if c.rsplit(".", 1)[1].split("[")[0] in ("f", "e", "vtx")]
    if comps:
        obj = comps[0].rsplit(".", 1)[0]
        comps = [c for c in comps if c.rsplit(".", 1)[0] == obj]
        kind = comps[0].rsplit(".", 1)[1].split("[")[0]
        if kind not in kinds:   # e.g. faces picked for an edge op: their edges
            comps = cmds.polyListComponentConversion(comps, **_TO_KIND[kinds[0]]) or []
            kind = kinds[0]
        shape = _shape(obj)
        items = [c.rsplit(".", 1)[1] for c in cmds.ls(comps) if c.rsplit(".", 1)[1].startswith(kind + "[")]
        if not items:
            return ""
        return _write_tag(shape, _free_tag_name(shape, op + "Sel"), items)
    if not whole:
        return ""
    obj = target_from_selection()
    if not obj:
        return ""
    shape = _shape(obj)
    name = "all" + _KIND_WORD[kinds[0]]
    m = om.MFnMesh(om.MSelectionList().add(shape).getDagPath(0))
    count = {"f": m.numPolygons, "e": m.numEdges, "vtx": m.numVertices}[kinds[0]]
    if count:
        _write_tag(shape, name, ["%s[0:%d]" % (kinds[0], count - 1)])   # rewritten each time: follows the mesh
    return name


_OP_TYPES = set(_GROUP_ATTR) | {"tagBridge", "tagCreate"}


def _upstream_ops(node):
    """tagMeshOps nodes feeding `node`, nearest first."""
    chain = []
    cur = node
    while True:
        src = cmds.listConnections(cur + ".inMesh", s=True, d=False) or []
        if not src or cmds.nodeType(src[0]) not in _OP_TYPES or src[0] in chain:
            return chain
        chain.append(src[0])
        cur = src[0]


def _made_by(op):
    """(exact tag names, name prefixes) that op emits."""
    kind = cmds.nodeType(op)
    if kind == "tagCreate":
        idx = cmds.getAttr(op + ".tag", mi=True) or []
        return {cmds.getAttr("%s.tag[%d].tagName" % (op, i)) for i in idx}, []
    prefix = cmds.getAttr(op + ".tagPrefix") or (op.split(":")[-1] + "_")
    multi = "bridgePair" if kind == "tagBridge" else _GROUP_ATTR[kind]
    groups = [cmds.getAttr("%s.%s[%d].groupName" % (op, multi, i)) for i in cmds.getAttr(op + "." + multi, mi=True) or []]
    return set(), [prefix] + [g + "_" for g in groups if g]


def tag_menu(node):
    """Tags reaching `node`, grouped by the op that made them (nearest first, then the mesh's own),
    as 'group|[f] tag' strings for the AE menus."""
    items = input_tags(node)
    ops = [(op, _made_by(op)) for op in _upstream_ops(node)]
    groups = {}
    for item in items:
        tag = item[4:]
        owner = next((op for op, (exact, prefixes) in ops
                      if tag in exact or any(tag.startswith(p) for p in prefixes)), "Mesh")
        groups.setdefault(owner, []).append(item)
    order = [op for op, _ in ops] + ["Mesh"]
    return ["%s|%s" % (g, item) for g in order for item in groups.get(g, [])]


def _ensure_history(shape):
    src = cmds.listConnections(shape + ".inMesh", s=True, d=False, p=True)
    if src:
        return src[0]
    xform = cmds.listRelatives(shape, p=True, f=True)[0]
    dup = cmds.duplicate(shape, rr=True)[0]
    dup_shape = cmds.listRelatives(dup, s=True, f=True)[0]
    orig = cmds.parent(dup_shape, xform, s=True, r=True)[0]
    cmds.delete(dup)
    orig = cmds.rename(orig, shape.split("|")[-1] + "Orig")
    cmds.setAttr(orig + ".intermediateObject", 1)
    return orig + ".outMesh"


def add_group(node, expression, name="", enable=True):
    attr = _GROUP_ATTR[cmds.nodeType(node)]
    idx = len(cmds.getAttr("%s.%s" % (node, attr), mi=True) or [])
    base = "%s.%s[%d]" % (node, attr, idx)
    cmds.setAttr(base + ".tagExpression", expression, type="string")
    cmds.setAttr(base + ".groupName", name, type="string")
    cmds.setAttr(base + ".enable", enable)
    return idx


def _insert(node_type, obj, tags, names=None, **attrs):
    _load()
    shape = _shape(obj)
    src = _ensure_history(shape)
    dst = shape + ".inMesh"
    feeding = src.split(".")[0]
    if cmds.nodeType(feeding) == "tagMaterial":   # materials stay last: ops go in before them
        dst = feeding + ".inMesh"
        src = cmds.listConnections(dst, s=True, d=False, p=True)[0]
    node = cmds.createNode(node_type)
    cmds.connectAttr(src, node + ".inMesh")
    cmds.connectAttr(node + ".outMesh", dst, f=True)
    for expr, nm in zip(tags, names or [""] * len(tags)):
        add_group(node, expr, nm)   # an empty expression leaves a row to fill in from the Attribute Editor
    for k, v in attrs.items():
        if isinstance(v, str):
            cmds.setAttr("%s.%s" % (node, k), v, type="string")
        elif isinstance(v, (list, tuple)):
            cmds.setAttr("%s.%s" % (node, k), *v)
        else:
            cmds.setAttr("%s.%s" % (node, k), v)
    cmds.select(node)
    return node


def first_tag(obj, op):
    """The first tag on obj that op can use ('' if none): faces for extrude, edges for bevel, ..."""
    tags = list_tags(obj)
    for kind in _OP_TAG_KINDS.get(op, ["face", "edge", "vertex"]):
        if tags[kind]:
            return sorted(tags[kind])[0]
    return ""


def extrude(obj, tags, names=None, curve=None, **attrs):
    """Face tags -> extrude. Emits <prefix>top/sides/... and <group>_top/...
    curve: a NURBS curve the extrude follows, start to end (curveReverse=True for end to start)."""
    node = _insert("gpuExtrude", obj, tags, names, **attrs)
    if curve:
        set_curve(node, curve)
    if not cmds.about(batch=True):
        cmds.setToolTo("ShowManips")   # move/rotate/scale handles on the cap, like polyExtrudeFace
    return node


def bevel(obj, tags, names=None, **attrs):
    """Edge tags (or face tags = region border, vertex tags = edges between tagged verts) -> bevel."""
    return _insert("tagBevel", obj, tags, names, **attrs)


def _connect_curve(plug, curve):
    """Connects a NURBS curve (transform or shape) to plug; None disconnects."""
    for src in cmds.listConnections(plug, s=True, d=False, p=True) or []:
        cmds.disconnectAttr(src, plug)
    if curve:
        shapes = [curve] if cmds.nodeType(curve) == "nurbsCurve" else             cmds.listRelatives(curve, s=True, ni=True, type="nurbsCurve") or []
        if not shapes:
            raise RuntimeError("%s is not a NURBS curve" % curve)
        cmds.connectAttr(shapes[0] + ".worldSpace[0]", plug)


def set_curve(node, curve):
    """Connects a NURBS curve (transform or shape) to a gpuExtrude's or vesselGen's inCurve; None disconnects."""
    _connect_curve(node + ".inCurve", curve)


def delete(obj, tags, **attrs):
    """Face tags -> delete the faces (invert=True keeps them instead).
    Edge / vertex tags -> dissolve them like Maya's Delete Edge/Vertex (cleanVertices=False keeps the leftovers)."""
    return _insert("tagDelete", obj, tags, None, **attrs)


delete_faces = delete   # old name


def smooth(obj, tags, names=None, **attrs):
    """Face tags -> subdivide and smooth only those faces. divisions, smoothness (0 flat .. 1 Catmull-Clark),
    keepQuads (split neighbouring quads so no 5-sided faces are left). Emits <prefix>faces / transition."""
    return _insert("tagSmooth", obj, tags, names, **attrs)


def transform(obj, tags, names=None, **attrs):
    """Any tag type -> move/rotate/scale those vertices (+ soft falloff). Emits xform_affected."""
    return _insert("tagTransform", obj, tags, names, **attrs)


def add_pair(node, tag_a, tag_b, name="", enable=True):
    idx = len(cmds.getAttr(node + ".bridgePair", mi=True) or [])
    base = "%s.bridgePair[%d]" % (node, idx)
    cmds.setAttr(base + ".tagA", tag_a, type="string")
    cmds.setAttr(base + ".tagB", tag_b, type="string")
    cmds.setAttr(base + ".groupName", name, type="string")
    cmds.setAttr(base + ".enable", enable)
    return idx


def bridge(obj, pairs, names=None, **attrs):
    """pairs: [(tagA, tagB), ...] of border-edge tags (or faces/verts on the border)."""
    node = _insert("tagBridge", obj, [], None, **attrs)
    for (a, b), nm in zip(pairs, names or [""] * len(pairs)):
        add_pair(node, a, b, nm)
    return node


def merge_vertices(obj, tags, **attrs):
    """Merge tagged vertices closer than `distance`. Emits merged_verts."""
    return _insert("tagMergeVertices", obj, tags, None, **attrs)


def insert_loop(obj, tags, names=None, **attrs):
    """Edge tags pick edge rings; face tags use the region's border. Inserts `count` loops (slide when count=1).
    direction=1 (Along) runs the loop beside the tagged edges / around a tagged band instead of across them.
    invert=True (face tags) keeps the loops out of the tagged faces. Emits <node>_edges."""
    return _insert("tagInsertLoop", obj, tags, names, **attrs)


def fill_holes(obj, tags=(), names=None, **attrs):
    """Fill holes touching the tags (or every hole with fillAll=True)."""
    return _insert("tagFillHoles", obj, list(tags), names, **attrs)


def mirror(obj, tags=(), **attrs):
    """Mirror tagged faces, or the whole mesh when no tags (mirrorAll)."""
    return _insert("tagMirror", obj, list(tags), None, **attrs)


# ---- vessels: vesselGen grows the branch curves, vesselMesher turns curves into the mesh

_LEVEL_ATTRS = ("lengthMin", "lengthMax", "spread", "roll", "randomness", "curl", "taper", "thickness", "branchesMin",
                "branchesMax")
_MESHER_ATTRS = ("radiusScale", "radiusAdd", "sides", "minSides", "ringSpacing", "attachDistance", "capEnds",
                 "capStart", "junctionLength", "junctionDivisions", "junctionSmooth", "junctionBulge", "junctionTaper",
                 "grow", "generateUVs", "tagPrefix")


def _mesh_shapes(objs):
    out = []
    for o in ([objs] if isinstance(objs, str) else objs or []):
        out.append(_shape(o))
    return out


def _curve_shapes(objs):
    """Every NURBS curve shape of the given transforms / shapes (all the shapes under a transform)."""
    out = []
    for o in ([objs] if isinstance(objs, str) else objs or []):
        if cmds.nodeType(o) == "nurbsCurve":
            shapes = [o]
        else:
            shapes = cmds.listRelatives(o, s=True, ni=True, type="nurbsCurve", f=True) or []
        for shp in shapes:
            full = cmds.ls(shp, l=True)[0]
            if full not in out:
                out.append(full)
    return out


def vessel(curve=None, levels=None, collide=(), name="vessel", avoid=(), surface=None, live=True,
           mesh=True, **attrs):
    """Grows a branching vessel as editable curves and meshes them. Returns (generator, curves, mesher, mesh).
    mesh=False makes only the curves (mesher and mesh None): mesh them later with vessel_mesh(curves).
    The curves are ordinary curves, all under one transform (`curves`), each with startRadius / endRadius
    attributes: move and edit them, change radii, add your own; the mesh follows. Regenerating (vessel_curves,
    or any generator change while live) replaces them.
    curve: the trunk follows it. None: the trunk grows from the curves transform along trunkAxis (Y), trunkLength
    long; move/rotate/scale that transform to place it before regenerating.
    levels: one dict per generation (the last repeats): lengthMin/lengthMax (x parent length), spread, roll, curl
    (degrees), randomness, taper, thickness, branchesMin/Max, guide (a curve whose shape the branches copy).
    collide: meshes the branches run along instead of through (stay inside a closed one the trunk starts in).
    live: regenerate the curves whenever a generator setting changes (this Maya session).
    attrs: generator settings (generations, seed, splitRatio, splitRandom, trunkRadius, collideGap, ...) and mesher settings (sides, minSides, ringSpacing, radiusScale, junctionLength, grow, ...)."""
    _load()
    gen = cmds.createNode("vesselGen")
    set_curve(gen, curve)
    grp = cmds.createNode("transform", n=name + "#")
    cmds.connectAttr(grp + ".worldMatrix[0]", gen + ".placementMatrix")
    for i, lv in enumerate(levels or [{}]):
        lv = dict(lv)
        for old in ("sides", "divisions"):   # meshing settings now: on the mesher
            lv.pop(old, None)
        set_level(gen, i, **lv)
    mesher_attrs = {k: v for k, v in attrs.items() if k in _MESHER_ATTRS}
    for k, v in attrs.items():
        if k in ("trunkSides", "trunkDivisions"):
            continue
        if k not in _MESHER_ATTRS:
            cmds.setAttr(gen + "." + k, v)
    if "trunkSides" in attrs:
        mesher_attrs.setdefault("sides", attrs["trunkSides"])
    meshes = list(_mesh_shapes(collide)) + list(_mesh_shapes(avoid)) + ([_shape(surface)] if surface else [])
    set_collide(gen, meshes)
    vessel_curves(gen)
    if live:
        vessel_live(gen, True)
    if not mesh:
        cmds.select(grp)
        return gen, grp, None, None
    mesher, xf = vessel_mesh(grp, name=name + "Mesh", **mesher_attrs)   # links the generator to the mesher
    cmds.select(xf)
    return gen, grp, mesher, xf


def vessel_group(gen):
    """The transform a vesselGen's curves live under (its placement)."""
    src = cmds.listConnections(gen + ".placementMatrix", s=True, d=False) or []
    return src[0] if src else None


def _link_generators(mesher, shapes):
    """A generator whose curves the mesher now uses (and that has no mesher yet) keeps it fed when it regenerates."""
    for xf in {cmds.listRelatives(shp, p=True, f=True)[0] for shp in shapes}:
        for gen in cmds.listConnections(xf + ".worldMatrix[0]", s=False, d=True, type="vesselGen") or []:
            if vessel_mesher(gen):
                continue
            if not cmds.attributeQuery("mesher", n=gen, ex=True):
                cmds.addAttr(gen, ln="mesher", at="message")
            cmds.connectAttr(mesher + ".message", gen + ".mesher", f=True)


def vessel_mesher(gen):
    src = cmds.listConnections(gen + ".mesher", s=True, d=False) if cmds.attributeQuery("mesher", n=gen, ex=True) else None
    return src[0] if src else None


def vessel_curves(gen):
    """(Re)makes the generator's curves under its transform, replacing the ones it made before (curves you added
    yourself stay), and keeps the mesher using them. Returns the new curve shapes."""
    grp = vessel_group(gen)
    if not grp:
        grp = cmds.createNode("transform", n="vessel#")
        cmds.connectAttr(grp + ".worldMatrix[0]", gen + ".placementMatrix")
    old = [shp for shp in cmds.listRelatives(grp, s=True, f=True, type="nurbsCurve") or []
           if cmds.attributeQuery("vesselGenerated", n=shp, ex=True)]
    mesher = vessel_mesher(gen)
    keep = [xf for xf, _ in vessel_mesher_transforms(mesher)] if mesher else []
    if old:
        # let go of them first: deleting every input of the mesher would delete the mesher with them
        if mesher:
            vessel_remove_curves(mesher, old)
        cmds.delete(old)
    pts = cmds.getAttr(gen + ".outPoints") or []
    counts = cmds.getAttr(gen + ".outCounts") or []
    r0 = cmds.getAttr(gen + ".outStartRadius") or []
    r1 = cmds.getAttr(gen + ".outEndRadius") or []
    short = grp.split("|")[-1]
    made, o = [], 0
    for i, n in enumerate(counts):
        line = [tuple(q[:3]) for q in pts[o:o + n]]
        o += n
        if n < 2:
            continue
        # edit points through the branch, about one per diameter: smooth, few enough to edit
        length = sum(om.MVector(*line[k]).__sub__(om.MVector(*line[k - 1])).length() for k in range(1, n))
        k = max(4, min(30, int(length / max(r0[i] + r1[i], 1e-4)) + 2))
        ep = [line[int(round(j * (n - 1) / float(k - 1)))] for j in range(k)]
        tmp = cmds.curve(d=3, ep=ep)
        shp = cmds.listRelatives(tmp, s=True, f=True)[0]
        shp = cmds.parent(shp, grp, s=True, r=True)[0]
        cmds.delete(tmp)
        shp = cmds.rename(shp, "%s_branch%dShape" % (short, i))
        _vessel_curve_attrs(shp, r0[i], r1[i], False)
        cmds.addAttr(shp, ln="vesselGenerated", at="bool", dv=1, h=True)
        made.append(cmds.ls(shp, l=True)[0])
    if mesher:
        _vessel_prune(mesher)
        vessel_add_curves(mesher, made)
        vessel_order(mesher, [xf for xf in keep if cmds.objExists(xf)])   # where they were in the list
    return made


def _vessel_curve_attrs(shp, r0=0.25, r1=None, ret=False):
    """startRadius / endRadius / returnFlow on a curve shape (added if missing)."""
    for ln, v in (("startRadius", r0), ("endRadius", r0 if r1 is None else r1)):
        if not cmds.attributeQuery(ln, n=shp, ex=True):
            cmds.addAttr(shp, ln=ln, at="double", min=0.0, dv=v, k=True)
        cmds.setAttr(shp + "." + ln, v)
    if not cmds.attributeQuery("returnFlow", n=shp, ex=True):
        cmds.addAttr(shp, ln="returnFlow", at="bool", dv=0, k=True)
    cmds.setAttr(shp + ".returnFlow", ret)


def vessel_mesh(curves, name="vesselMesh", radius=0.25, **attrs):
    """A vesselMesher meshing curves (transforms - every curve shape under them - or curve shapes) into one
    welded mesh. A curve starting at another's end continues or splits off it; one starting on another's side
    joins it there (a main vessel the others attach to); two ending together close onto each other. Curves
    without startRadius / endRadius get them (radius). Returns (mesher, transform)."""
    _load()
    node = cmds.createNode("vesselMesher")
    xf = cmds.createNode("transform", n=name + "#")
    shape = cmds.createNode("mesh", p=xf, n=xf + "Shape")
    cmds.connectAttr(node + ".outMesh", shape + ".inMesh")
    cmds.sets(shape, e=True, forceElement="initialShadingGroup")
    for k, v in attrs.items():
        if isinstance(v, str):
            cmds.setAttr("%s.%s" % (node, k), v, type="string")
        else:
            cmds.setAttr("%s.%s" % (node, k), v)
    vessel_add_curves(node, curves, radius)
    return node, xf


def _indices(plug):
    """Logical indices of a multi (none for an empty one)."""
    try:
        return cmds.getAttr(plug, mi=True) or []
    except ValueError:
        return []


def vessel_mesher_curves(mesher):
    """{curve index: curve shape} the mesher uses."""
    out = {}
    for i in _indices(mesher + ".curve"):
        src = cmds.listConnections("%s.curve[%d].inCurve" % (mesher, i), s=True, d=False, sh=True)
        if src:
            out[i] = cmds.ls(src[0], l=True)[0]
    return out


def _vessel_prune(mesher):
    """Drops curve[] entries whose curve is gone."""
    for i in _indices(mesher + ".curve"):
        if not cmds.listConnections("%s.curve[%d].inCurve" % (mesher, i), s=True, d=False):
            cmds.removeMultiInstance("%s.curve[%d]" % (mesher, i), b=True)


def vessel_add_curves(mesher, curves, radius=0.25):
    """Adds curves (transforms or shapes) to a mesher, e.g. a main vessel for other trunks to join onto. Curves
    without startRadius / endRadius get them (radius). Returns the shapes added."""
    have = set(vessel_mesher_curves(mesher).values())
    used = _indices(mesher + ".curve")
    i = (max(used) + 1) if used else 0
    added = []
    for shp in _curve_shapes(curves):
        if shp in have:
            continue
        if not cmds.attributeQuery("startRadius", n=shp, ex=True):
            _vessel_curve_attrs(shp, radius)
        base = "%s.curve[%d]" % (mesher, i)
        cmds.connectAttr(shp + ".worldSpace[0]", base + ".inCurve")
        cmds.connectAttr(shp + ".startRadius", base + ".startRadius")
        cmds.connectAttr(shp + ".endRadius", base + ".endRadius")
        cmds.connectAttr(shp + ".returnFlow", base + ".returnFlow")
        added.append(shp)
        i += 1
    if added:
        _link_generators(mesher, added)
    return added


def vessel_remove_curves(mesher, curves):
    """Stops a mesher using these curves (they are not deleted)."""
    drop = set(_curve_shapes(curves))
    for i, shp in vessel_mesher_curves(mesher).items():
        if shp in drop:
            cmds.removeMultiInstance("%s.curve[%d]" % (mesher, i), b=True)


def vessel_mesher_transforms(mesher):
    """The transforms of the curves a mesher uses, in its order, each with its curve shapes:
    [(transform, [shape, ...]), ...]. The first curve of the first transform is the trunk the flow starts from."""
    out, where = [], {}
    curves = vessel_mesher_curves(mesher)
    for i in sorted(curves):
        shp = curves[i]
        xf = cmds.listRelatives(shp, p=True, f=True)[0]
        if xf not in where:
            where[xf] = len(out)
            out.append((xf, []))
        out[where[xf]][1].append(shp)
    return out


def vessel_order(mesher, order):
    """Reorders a mesher's curves: order lists transforms and / or curve shapes (by their names), first first;
    curves it leaves out keep their order after them. The first curve is the trunk: it never joins another, and
    where curves could join each other either way round, the earlier one is the one joined onto."""
    curves = vessel_mesher_curves(mesher)
    slots = sorted(curves)
    current = [curves[i] for i in slots]
    want = []
    for shp in _curve_shapes(order):
        if shp in current and shp not in want:
            want.append(shp)
    want += [shp for shp in current if shp not in want]
    if want == current:
        return want
    # the same slots, each now fed by its new curve (no slot is emptied, so the mesher always has inputs)
    for i, shp in zip(slots, want):
        base = "%s.curve[%d]" % (mesher, i)
        for src, dst in ((".worldSpace[0]", ".inCurve"), (".startRadius", ".startRadius"),
                         (".endRadius", ".endRadius"), (".returnFlow", ".returnFlow")):
            cmds.connectAttr(shp + src, base + dst, f=True)
    return want


def vessel_move(mesher, transform, step):
    """Moves a transform's curves up (step < 0) or down the mesher's list by step places; step=None: to the top."""
    xfs = [xf for xf, _ in vessel_mesher_transforms(mesher)]
    xf = cmds.ls(transform, l=True)[0]
    if xf not in xfs:
        return
    k = xfs.index(xf)
    xfs.pop(k)
    xfs.insert(0 if step is None else max(0, min(len(xfs), k + step)), xf)
    vessel_order(mesher, xfs)


def vessel_separate(curves):
    """Gives each of these curve shapes that shares its transform with others a transform of its own (same place,
    same parent), so it can be ordered, moved or picked on its own. A generated curve moved out becomes yours:
    regenerating no longer replaces it. Returns the curves' transforms."""
    out = []
    for shp in _curve_shapes(curves):
        xf = cmds.listRelatives(shp, p=True, f=True)[0]
        if len(cmds.listRelatives(xf, s=True, type="nurbsCurve") or []) < 2:
            out.append(xf)
            continue
        name = shp.split("|")[-1]
        name = name[:-5] if name.endswith("Shape") else name + "_xf"
        new = cmds.createNode("transform", n=name)
        parent = cmds.listRelatives(xf, p=True, f=True)
        if parent:
            new = cmds.parent(new, parent[0], r=True)[0]
        cmds.xform(new, ws=True, m=cmds.xform(xf, q=True, ws=True, m=True))
        shp = cmds.parent(shp, new, s=True, r=True)[0]
        if cmds.attributeQuery("vesselGenerated", n=shp, ex=True):
            cmds.deleteAttr(shp + ".vesselGenerated")
        out.append(cmds.ls(new, l=True)[0])
    return out


def vessel_radius(curves, start, end=None):
    """Sets startRadius (and endRadius: same as start when None) on curves (transforms or shapes)."""
    for shp in _curve_shapes(curves):
        _vessel_curve_attrs(shp, start, end, cmds.getAttr(shp + ".returnFlow")
                            if cmds.attributeQuery("returnFlow", n=shp, ex=True) else False)


# live regenerating: an attribute-changed callback on the generator (this session only)
_VESSEL_LIVE = {}


def vessel_live(gen, on=True):
    """While on, any change to the generator's settings regenerates its curves (replacing the generated ones)."""
    cb = _VESSEL_LIVE.pop(gen, None)
    if cb is not None:
        try:
            om.MMessage.removeCallback(cb)
        except RuntimeError:
            pass
    if not on:
        return
    obj = om.MSelectionList().add(gen).getDependNode(0)
    pending = {"on": False}

    def regen():
        pending["on"] = False
        if cmds.objExists(gen):
            vessel_curves(gen)

    def changed(msg, plug, other, data):
        if not msg & (om.MNodeMessage.kAttributeSet | om.MNodeMessage.kConnectionMade |
                      om.MNodeMessage.kConnectionBroken | om.MNodeMessage.kAttributeArrayAdded |
                      om.MNodeMessage.kAttributeArrayRemoved):
            return
        if plug.partialName(useLongNames=True) in ("mesher", "placementMatrix") or pending["on"]:
            return
        pending["on"] = True
        cmds.evalDeferred(regen)
    _VESSEL_LIVE[gen] = om.MNodeMessage.addAttributeChangedCallback(obj, changed)


def vessel_is_live(gen):
    return gen in _VESSEL_LIVE


def set_level(node, index, guide=None, **attrs):
    """Sets level[index] (generation index+1). New levels start as a copy of the one before.
    guide: curve to copy the shape of, False to disconnect."""
    plug = "%s.level[%d]" % (node, index)
    existing = cmds.getAttr(node + ".level", mi=True) or []
    if index not in existing:
        prev = [i for i in existing if i < index]
        for a in _LEVEL_ATTRS:
            if prev:
                cmds.setAttr(plug + "." + a, cmds.getAttr("%s.level[%d].%s" % (node, prev[-1], a)))
            else:
                cmds.setAttr(plug + "." + a, cmds.getAttr(plug + "." + a))   # makes the element
    for k, v in attrs.items():
        cmds.setAttr(plug + "." + k, v)
    if guide is not None:
        _connect_curve(plug + ".guideCurve", guide or None)
    return index


def add_level(node, **attrs):
    """Appends a generation level (copying the last one). Returns its index."""
    existing = cmds.getAttr(node + ".level", mi=True) or []
    return set_level(node, (existing[-1] + 1) if existing else 0, **attrs)


def remove_level(node, index=None):
    """Removes level[index] (default: the last one)."""
    existing = cmds.getAttr(node + ".level", mi=True) or []
    if existing:
        cmds.removeMultiInstance("%s.level[%d]" % (node, existing[-1] if index is None else index), b=True)


def set_collide(node, meshes):
    """Meshes (world space) the branches run along instead of through. A closed mesh the trunk starts inside
    keeps them inside. collideGap sets the gap between the tube and the mesh."""
    for i in cmds.getAttr(node + ".collideMesh", mi=True) or []:
        cmds.removeMultiInstance("%s.collideMesh[%d]" % (node, i), b=True)
    for i, shp in enumerate(_mesh_shapes(meshes)):
        cmds.connectAttr(shp + ".worldMesh[0]", "%s.collideMesh[%d]" % (node, i))


set_avoid = set_collide   # old names: avoid and surface meshes are both collide meshes now


def set_surface(node, mesh):
    set_collide(node, [mesh] if mesh else [])


# ---- vessel bridge: two vessel meshes, their tips joined by tubes, as one mesh
def _vessel_mesher_of(obj):
    """The vesselMesher making a vessel mesh (its transform or shape), or the mesher itself."""
    if cmds.nodeType(obj) == "vesselMesher":
        return obj
    shp = obj if cmds.nodeType(obj) == "mesh" else (cmds.listRelatives(obj, s=True, ni=True, type="mesh", f=True) or [None])[0]
    m = cmds.listConnections(shp + ".inMesh", s=True, d=False, type="vesselMesher") if shp else None
    if not m:
        raise RuntimeError("%s is not a vessel mesh (made by a vesselMesher)" % obj)
    return m[0]


def is_vessel_mesh(obj):
    """True for a vessel mesh (made by a vesselMesher) or a vesselMesher."""
    try:
        return bool(_vessel_mesher_of(obj))
    except Exception:
        return False


def _mesher_meshes(mesher):
    """The transforms showing a mesher's mesh."""
    out = []
    for shp in cmds.listConnections(mesher + ".outMesh", s=False, d=True, type="mesh", sh=True) or []:
        out += cmds.listRelatives(shp, p=True, f=True) or []
    return out


def vessel_bridge(*vessels, guides=(), name="vesselBridge", combined=False, hide=None, **attrs):
    """The tubes joining the tips of two or more vessel meshes (or their vesselMeshers; a list works too). Tips on
    different meshes pair up nearest first, within maxDistance (default 10), each tip taking at most
    maxConnections tubes (default 1); guides: curves shaping tubes, each between the free tips nearest its two
    ends. Each tube starts and ends exactly on its tips' end rings, leaving each tip the way its branch goes and
    with the same normals there, so vessels and tubes shade as one, easing from one tip's width and shape to the
    other's. attrs: autoPair, maxDistance, maxConnections, divisions, tension, guideBlend, tagPrefix.
    combined: output one welded mesh with the vessels in it instead (paired caps removed, tags carried over) and
    hide them (hide: override). Tube faces are tagged "bridge"; colour set "bridge" runs black (the earlier
    vessel in the list) to white along each tube. Returns (bridge, transform)."""
    _load()
    flat = []
    for v in vessels:
        flat += [v] if isinstance(v, str) else list(v)
    node = cmds.createNode("vesselBridge")
    xf = cmds.createNode("transform", n=name + "#")
    shape = cmds.createNode("mesh", p=xf, n=xf + "Shape")
    cmds.connectAttr(node + ".outMesh", shape + ".inMesh")
    cmds.sets(shape, e=True, forceElement="initialShadingGroup")
    for k, v in attrs.items():
        if isinstance(v, str):
            cmds.setAttr("%s.%s" % (node, k), v, type="string")
        else:
            cmds.setAttr("%s.%s" % (node, k), v)
    cmds.setAttr(node + ".outputMode", 1 if combined else 0)
    meshers = vessel_bridge_add_vessels(node, flat)
    if len(meshers) < 2:
        cmds.delete(node, xf)
        raise RuntimeError("Pick two or more different vessel meshes")
    vessel_bridge_add_guides(node, guides)
    if combined if hide is None else hide:
        for m in meshers:
            if _mesher_meshes(m):
                cmds.hide(_mesher_meshes(m))
    cmds.select(xf)
    return node, xf


def vessel_bridge_meshers(node):
    """The vesselMeshers a vesselBridge joins, in order."""
    out = []
    for i in _indices(node + ".vessel"):
        src = cmds.listConnections("%s.vessel[%d].mesh" % (node, i), s=True, d=False)
        if src:
            out.append(src[0])
    return out


def vessel_bridge_add_vessels(node, vessels):
    """Adds vessel meshes (or their meshers) to a vesselBridge, after the ones it has. Returns all its meshers."""
    have = vessel_bridge_meshers(node)
    used = _indices(node + ".vessel")
    i = (max(used) + 1) if used else 0
    for v in [vessels] if isinstance(vessels, str) else vessels:
        m = _vessel_mesher_of(v)
        if m in have:
            continue
        base = "%s.vessel[%d]" % (node, i)
        cmds.connectAttr(m + ".outMesh", base + ".mesh")
        for src, dst in (("outTipRings", "tipRings"), ("outTipCaps", "tipCaps"), ("outTipFrames", "tipFrames")):
            cmds.connectAttr(m + "." + src, base + "." + dst)
        have.append(m)
        i += 1
    return have


def vessel_bridge_remove_vessels(node, vessels):
    drop = {_vessel_mesher_of(v) for v in ([vessels] if isinstance(vessels, str) else vessels) if is_vessel_mesh(v)}
    for i in _indices(node + ".vessel"):
        src = cmds.listConnections("%s.vessel[%d].mesh" % (node, i), s=True, d=False)
        if not src or src[0] in drop:
            cmds.removeMultiInstance("%s.vessel[%d]" % (node, i), b=True)


def vessel_bridge_guides(node):
    """{guide index: curve shape} of a vesselBridge."""
    out = {}
    for i in _indices(node + ".guide"):
        src = cmds.listConnections("%s.guide[%d]" % (node, i), s=True, d=False, sh=True)
        if src:
            out[i] = cmds.ls(src[0], l=True)[0]
    return out


def vessel_bridge_add_guides(node, curves):
    """Curves (transforms or shapes) shaping the tubes: each shapes the tube between the tip of A nearest one of
    its ends and the tip of B nearest the other. Returns the shapes added."""
    have = set(vessel_bridge_guides(node).values())
    used = _indices(node + ".guide")
    i = (max(used) + 1) if used else 0
    added = []
    for shp in _curve_shapes(curves):
        if shp in have:
            continue
        cmds.connectAttr(shp + ".worldSpace[0]", "%s.guide[%d]" % (node, i))
        added.append(shp)
        i += 1
    return added


def vessel_bridge_remove_guides(node, curves):
    drop = set(_curve_shapes(curves))
    for i, shp in vessel_bridge_guides(node).items():
        if shp in drop:
            cmds.removeMultiInstance("%s.guide[%d]" % (node, i), b=True)


# ---- combine: several meshes -> one live mesh
def combine(objs, name="combined", sources="wire", **attrs):
    """One mesh built live from several (world space). Move/scale a source and its part follows, like an instance.
    Each source's faces are tagged <prefix><source name>; source tags, UVs and hard edges carry over.
    sources: how the originals show afterwards - "wire" (wireframe, still selectable), "hide", or "keep".
    Returns (node, transform); run any op on the transform."""
    _load()
    node = cmds.createNode("tagCombine")
    xf = cmds.createNode("transform", n=name + "#")
    shape = cmds.createNode("mesh", p=xf, n=xf + "Shape")
    cmds.connectAttr(node + ".outMesh", shape + ".inMesh")
    cmds.sets(shape, e=True, forceElement="initialShadingGroup")
    for k, v in attrs.items():
        if isinstance(v, str):
            cmds.setAttr("%s.%s" % (node, k), v, type="string")
        else:
            cmds.setAttr("%s.%s" % (node, k), v)
    add_inputs(node, objs, sources)
    cmds.select(xf)
    return node, xf


def combine_inputs(node):
    """{input index: source mesh shape}"""
    out = {}
    for i in cmds.getAttr(node + ".input", mi=True) or []:
        src = cmds.listConnections("%s.input[%d].inMesh" % (node, i), s=True, d=False, sh=True)
        if src:
            out[i] = src[0]
    return out


def _show_source(shape, mode):
    if mode == "wire":
        cmds.setAttr(shape + ".overrideEnabled", 1)
        cmds.setAttr(shape + ".overrideShading", 0)
    elif mode == "hide":
        cmds.setAttr(shape + ".visibility", 0)
    elif mode == "restore":
        cmds.setAttr(shape + ".overrideShading", 1)
        cmds.setAttr(shape + ".overrideEnabled", 0)
        cmds.setAttr(shape + ".visibility", 1)


def add_inputs(node, objs, sources="wire"):
    """Adds meshes (transforms or shapes) to a tagCombine. Returns the input indices used."""
    have = set(cmds.ls(list(combine_inputs(node).values()), l=True))
    used = cmds.getAttr(node + ".input", mi=True) or []
    nxt = (max(used) + 1) if used else 0
    added = []
    for shp in _mesh_shapes(objs):
        full = cmds.ls(shp, l=True)[0]
        if full in have or node in (cmds.listHistory(shp) or []):   # already in, or fed by this combine (a cycle)
            continue
        cmds.connectAttr(shp + ".outMesh", "%s.input[%d].inMesh" % (node, nxt))
        cmds.connectAttr(shp + ".worldMatrix[0]", "%s.input[%d].inMatrix" % (node, nxt))
        _show_source(shp, sources)
        have.add(full)
        added.append(nxt)
        nxt += 1
    return added


def remove_inputs(node, objs):
    """Takes meshes out of a tagCombine and shows them normally again."""
    targets = set(cmds.ls(_mesh_shapes(objs), l=True))
    for i, shp in combine_inputs(node).items():
        if cmds.ls(shp, l=True)[0] in targets:
            cmds.removeMultiInstance("%s.input[%d]" % (node, i), b=True)
            _show_source(shp, "restore")


# ---- materials on tags: per-face shading groups that follow the tags (renderers see a normal assignment)
def _shading_group(material):
    if cmds.nodeType(material) == "shadingEngine":
        return material
    sgs = cmds.listConnections(material + ".outColor", s=False, d=True, type="shadingEngine") or []
    if sgs:
        return sgs[0]
    sg = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=material + "SG")
    cmds.connectAttr(material + ".outColor", sg + ".surfaceShader", f=True)
    return sg


def _object_group(shape, sg):
    """A groupId node wired the way Maya wires a per-face assignment: shape object group <-> shading group."""
    gid = cmds.createNode("groupId", ss=True)
    cmds.setAttr(gid + ".groupId", max([cmds.getAttr(g + ".groupId") for g in cmds.ls(type="groupId")] + [0]) + 1)
    used = cmds.getAttr(shape + ".instObjGroups[0].objectGroups", mi=True) or []
    k = (max(used) + 1) if used else 0
    og = "%s.instObjGroups[0].objectGroups[%d]" % (shape, k)
    cmds.connectAttr(gid + ".groupId", og + ".objectGroupId")
    cmds.connectAttr(gid + ".message", sg + ".groupNodes", na=True)
    cmds.connectAttr(og, sg + ".dagSetMembers", na=True)
    return gid


def _move_group(gid, sg):
    """Points an existing groupId (and its shape object group) at another shading group."""
    for og in cmds.listConnections(gid + ".groupId", s=False, d=True, p=True) or []:
        if not og.endswith(".objectGroupId"):
            continue
        og = og.rsplit(".", 1)[0]
        for dst in cmds.listConnections(og, s=False, d=True, p=True) or []:
            if cmds.nodeType(dst.split(".")[0]) == "shadingEngine":
                cmds.disconnectAttr(og, dst)
        cmds.connectAttr(og, sg + ".dagSetMembers", na=True)
    for dst in cmds.listConnections(gid + ".message", s=False, d=True, p=True) or []:
        if cmds.nodeType(dst.split(".")[0]) == "shadingEngine":
            cmds.disconnectAttr(gid + ".message", dst)
    cmds.connectAttr(gid + ".message", sg + ".groupNodes", na=True)


def material_node(obj):
    """The tagMaterial at the end of obj's history. Made if there is none; the current whole-object material
    stays on the faces no tag claims."""
    _load()
    shape = _shape(obj)
    src = _ensure_history(shape)
    if cmds.nodeType(src.split(".")[0]) == "tagMaterial":
        return src.split(".")[0]
    node = cmds.createNode("tagMaterial")
    cmds.connectAttr(src, node + ".inMesh")
    cmds.connectAttr(node + ".outMesh", shape + ".inMesh", f=True)
    for dst in cmds.listConnections(shape + ".instObjGroups[0]", s=False, d=True, p=True) or []:
        sg = dst.split(".")[0]
        if cmds.nodeType(sg) == "shadingEngine":
            cmds.disconnectAttr(shape + ".instObjGroups[0]", dst)
            cmds.connectAttr(_object_group(shape, sg) + ".groupId", node + ".restGroupId")
            break
    return node


def assign_material(obj, tags, material):
    """Gives the faces in each face tag (or tag expression) `material` (a material or shading group), live: the
    faces follow the tags through every op. Returns the tagMaterial node. Assigning a tag again replaces it."""
    node = material_node(obj)
    shape = _shape(obj)
    sg = _shading_group(material)
    rows = cmds.getAttr(node + ".assign", mi=True) or []
    for expr in ([tags] if isinstance(tags, str) else tags):
        row = next((i for i in rows if cmds.getAttr("%s.assign[%d].tagExpression" % (node, i)) == expr), None)
        if row is not None:
            gid = (cmds.listConnections("%s.assign[%d].groupId" % (node, row), s=True, d=False) or [None])[0]
            if gid:
                _move_group(gid, sg)
                continue
        else:
            row = (max(rows) + 1) if rows else 0
            rows.append(row)
        base = "%s.assign[%d]" % (node, row)
        cmds.setAttr(base + ".tagExpression", expr, type="string")
        cmds.setAttr(base + ".enable", 1)
        cmds.connectAttr(_object_group(shape, sg) + ".groupId", base + ".groupId", f=True)
    return node


def material_assignments(obj):
    """{tag expression: shading group} on obj's tagMaterial ('*rest*': the untagged faces)."""
    shape = _shape(obj)
    src = cmds.listConnections(shape + ".inMesh", s=True, d=False) or []
    if not src or cmds.nodeType(src[0]) != "tagMaterial":
        return {}
    node, out = src[0], {}

    def sg_of(plug):
        gid = cmds.listConnections(plug, s=True, d=False) or []
        sgs = cmds.listConnections(gid[0] + ".message", s=False, d=True, type="shadingEngine") if gid else []
        return (sgs or [None])[0]
    for i in cmds.getAttr(node + ".assign", mi=True) or []:
        out[cmds.getAttr("%s.assign[%d].tagExpression" % (node, i))] = sg_of("%s.assign[%d].groupId" % (node, i))
    if cmds.listConnections(node + ".restGroupId", s=True, d=False):
        out["*rest*"] = sg_of(node + ".restGroupId")
    return out


# ---- op chains: copy an object's ops onto other objects, or swap the geometry they start from
def op_chain(obj):
    """The tagMeshOps nodes in obj's history, first (nearest the base geometry) to last, and the plug they
    start from: ([nodes], 'baseShape.outMesh'). A tagMaterial at the end is included."""
    shape = _shape(obj)
    nodes, dst = [], shape + ".inMesh"
    while True:
        src = cmds.listConnections(dst, s=True, d=False, p=True)
        if not src:
            return list(reversed(nodes)), None
        node = src[0].split(".")[0]
        if cmds.nodeType(node) not in _OP_TYPES | {"tagMaterial"} or node in nodes:
            return list(reversed(nodes)), src[0]
        nodes.append(node)
        dst = node + ".inMesh"


def _tag_expressions(node):
    """The tag expressions an op node reads."""
    kind = cmds.nodeType(node)
    if kind == "tagBridge":
        out = []
        for i in cmds.getAttr(node + ".bridgePair", mi=True) or []:
            out += [cmds.getAttr("%s.bridgePair[%d].%s" % (node, i, a)) or "" for a in ("tagA", "tagB")]
        return out
    if kind in _GROUP_ATTR:
        multi = _GROUP_ATTR[kind]
        return [cmds.getAttr("%s.%s[%d].tagExpression" % (node, multi, i)) or ""
                for i in cmds.getAttr(node + "." + multi, mi=True) or []]
    return []


def missing_tags(obj):
    """{op node: [tag names its expressions use that don't reach it]} along obj's chain. An empty dict means
    every op finds its tags."""
    import re
    out = {}
    for node in op_chain(obj)[0]:
        have = {t for kind in _plug_tags(node + ".inMesh").values() for t in kind}
        need = set()
        for expr in _tag_expressions(node):
            for word in re.findall(r"[A-Za-z_][\w:]*\*?", expr):
                if not word.endswith("*") and word not in have:
                    need.add(word)
        if need:
            out[node] = sorted(need)
    return out


def _resize_whole_tags(node, shape_plug):
    """allFaces/allEdges/allVerts rows (made by a button with a whole object selected) cover the mesh they
    were made on: point them at all of the mesh now feeding `node`."""
    data = om.MSelectionList().add(shape_plug).getPlug(0).asMObject()
    if data.isNull():
        return
    m = om.MFnMesh(data)
    counts = {"allFaces": ("f", m.numPolygons), "allEdges": ("e", m.numEdges), "allVerts": ("vtx", m.numVertices)}
    for i in cmds.getAttr(node + ".tag", mi=True) or []:
        name = cmds.getAttr("%s.tag[%d].tagName" % (node, i))
        if name in counts and counts[name][1]:
            code, n = counts[name]
            cmds.setAttr("%s.tag[%d].tagComponents" % (node, i), 1, "%s[0:%d]" % (code, n - 1), type="componentList")


def _whole_tags_only(node):
    """True when a tagCreate only holds allFaces/allEdges/allVerts rows (no hand-picked components)."""
    names = [cmds.getAttr("%s.tag[%d].tagName" % (node, i)) for i in cmds.getAttr(node + ".tag", mi=True) or []]
    return bool(names) and all(n in ("allFaces", "allEdges", "allVerts") for n in names)


def copy_ops(source, targets, picked_tags=False):
    """Copies source's ops onto each target, after the target's own history (before its materials). The copies
    run on the target's geometry with the same settings and side inputs (curves, collide meshes); each keeps
    the original's output tag names, so later ops still find them. Materials on tags are assigned again on the
    target. Tags picked by hand on the source (tagCreate nodes) are tied to its vertex numbering, so they are
    left out unless picked_tags=True: the target's own tags of the same names are used. Whole-object tags
    (allFaces...) are copied and fitted to the target. Returns {target: [new nodes]}; missing_tags(target) lists
    tags the target still needs."""
    _load()
    nodes, _ = op_chain(source)
    ops = [n for n in nodes if cmds.nodeType(n) != "tagMaterial" and
           (picked_tags or cmds.nodeType(n) != "tagCreate" or _whole_tags_only(n))]
    mats = material_assignments(source) if any(cmds.nodeType(n) == "tagMaterial" for n in nodes) else {}
    if not ops and not mats:
        raise RuntimeError("%s has no tagMeshOps history to copy" % source)
    result = {}
    for target in [targets] if isinstance(targets, str) else targets:
        shape = _shape(target)
        src = _ensure_history(shape)
        dst = shape + ".inMesh"
        feeding = src.split(".")[0]
        if cmds.nodeType(feeding) == "tagMaterial":   # ops go in before materials
            dst = feeding + ".inMesh"
            src = cmds.listConnections(dst, s=True, d=False, p=True)[0]
        made = []
        for op in ops:
            new = cmds.duplicate(op, inputConnections=True)[0]   # side inputs (curves, meshes) stay connected
            if cmds.attributeQuery("tagPrefix", node=op, exists=True) and not cmds.getAttr(op + ".tagPrefix"):
                # tags named after the node: keep the original's names so downstream expressions still match
                cmds.setAttr(new + ".tagPrefix", op.split(":")[-1] + "_", type="string")
            cmds.connectAttr(src, new + ".inMesh", f=True)
            if cmds.nodeType(new) == "tagCreate":
                _resize_whole_tags(new, src)
            src = new + ".outMesh"
            made.append(new)
        if made:
            cmds.connectAttr(src, dst, f=True)
        for expr, sg in mats.items():
            if expr != "*rest*" and sg:
                assign_material(target, expr, sg)
        result[target] = made
    return result


def swap_base(obj, geometry, sources="hide"):
    """Feeds obj's ops from `geometry` (a mesh) instead of what they start from now, live: edit the new mesh and
    the result follows. The ops find their tags by name, so the new mesh needs the same starting tags.
    sources: how `geometry` shows afterwards ("hide", "wire", "keep"). Returns the plug it replaced."""
    nodes, base = op_chain(obj)
    if not nodes:
        raise RuntimeError("%s has no tagMeshOps history" % obj)
    new_shape = _shape(geometry)
    if new_shape == _shape(obj):
        raise RuntimeError("Pick a different mesh to start from")
    cmds.connectAttr(new_shape + ".outMesh", nodes[0] + ".inMesh", f=True)
    for n in nodes:
        if cmds.nodeType(n) == "tagCreate":
            _resize_whole_tags(n, new_shape + ".outMesh")
    _show_source(new_shape, sources)
    return base


# ---- stent: pattern pieces tiled around a cylinder
def stent(patterns, around=8, up=1, offset=0.0, name="stent", sources="wire", **attrs):
    """Tiles flat pattern pieces into a stent standing on Y. Makes the first layout: `patterns` (meshes) in
    order going around, each once or its own times in a row ("meshA*3" or ("meshA", 3): A A A B B C is
    ["A*3", "B*2", "C"]), that unit repeated `around` times, that ring repeated `up` times, each row turned
    `offset` degrees further round (to the left, seen from outside) than the row below. Each piece takes its
    bounding-box width of the circumference, which sets the radius. Add more layouts on top with add_layout.
    attrs: node attributes, e.g. aroundAxis/upAxis (0 Auto, 1 X, 2 Y, 3 Z, 4 -X, 5 -Y, 6 -Z), weld.
    sources: how the pattern pieces show afterwards ("wire", "hide", "keep"). Returns (node, transform)."""
    _load()
    node = cmds.createNode("stentGen")
    xf = cmds.createNode("transform", n=name + "#")
    shape = cmds.createNode("mesh", p=xf, n=xf + "Shape")
    cmds.connectAttr(node + ".outMesh", shape + ".inMesh")
    cmds.sets(shape, e=True, forceElement="initialShadingGroup")
    for k, v in attrs.items():
        if isinstance(v, str):
            cmds.setAttr("%s.%s" % (node, k), v, type="string")
        else:
            cmds.setAttr("%s.%s" % (node, k), v)
    add_layout(node, patterns, around, up, offset, sources)
    cmds.select(xf)
    return node, xf


def stent_layouts(node, repeats=False):
    """[(layout index, [pattern shapes in order]), ...] bottom to top. repeats=True: [(shape, times), ...]."""
    out = []
    for i in cmds.getAttr(node + ".layout", mi=True) or []:
        shapes = []
        for j in cmds.getAttr("%s.layout[%d].pattern" % (node, i), mi=True) or []:
            e = "%s.layout[%d].pattern[%d]" % (node, i, j)
            src = cmds.listConnections(e + ".shape", s=True, d=False, sh=True)
            if src:
                shapes.append((src[0], cmds.getAttr(e + ".repeat")) if repeats else src[0])
        out.append((i, shapes))
    return out


def _pattern_counts(patterns):
    """[(mesh, times), ...] from meshes given as "mesh", "mesh*3" or ("mesh", 3)."""
    out = []
    for p in [patterns] if isinstance(patterns, str) else patterns or []:
        if isinstance(p, (tuple, list)):
            out.append((p[0], max(int(p[1]), 1)))
        elif "*" in p:
            name, n = p.rsplit("*", 1)
            out.append((name.strip(), max(int(n), 1)))
        else:
            out.append((p, 1))
    return out


def set_pattern_repeat(node, layout, pattern, times):
    """How many times in a row pattern `pattern` (its index in the layout) goes."""
    cmds.setAttr("%s.layout[%d].pattern[%d].repeat" % (node, layout, pattern), max(int(times), 1))


def add_layout(node, patterns, around=8, up=1, offset=0.0, sources="wire"):
    """Adds a layout on top of the others. Returns its index."""
    used = cmds.getAttr(node + ".layout", mi=True) or []
    i = (max(used) + 1) if used else 0
    base = "%s.layout[%d]" % (node, i)
    cmds.setAttr(base + ".timesAround", max(int(around), 1))
    cmds.setAttr(base + ".timesUp", max(int(up), 1))
    cmds.setAttr(base + ".upOffset", float(offset))
    set_layout_patterns(node, i, patterns, sources)
    return i


def set_layout_patterns(node, index, patterns, sources="wire", colors=True):
    """Replaces the pieces of layout `index` (in order, going around). Each is a mesh, "mesh*3" or ("mesh", 3)
    for that many in a row. colors: give patterns without a "stent" colour set one (see stent_colors)."""
    base = "%s.layout[%d]" % (node, index)
    for j in cmds.getAttr(base + ".pattern", mi=True) or []:
        cmds.removeMultiInstance("%s.pattern[%d]" % (base, j), b=True)
    pc = _pattern_counts(patterns)
    if colors:
        _stent_auto_colors(node, [m for m, _ in pc])
    for j, (mesh, times) in enumerate(pc):
        shp = _shape(mesh)
        cmds.connectAttr(shp + ".outMesh", "%s.pattern[%d].shape" % (base, j))
        cmds.setAttr("%s.pattern[%d].repeat" % (base, j), times)
        _show_source(shp, sources)


def add_patterns(node, layout, patterns, sources="wire", colors=True):
    """Adds patterns ("mesh", "mesh*3" or ("mesh", 3)) after layout `layout`'s others."""
    base = "%s.layout[%d]" % (node, layout)
    used = cmds.getAttr(base + ".pattern", mi=True) or []
    j = (max(used) + 1) if used else 0
    pc = _pattern_counts(patterns)
    if colors:
        _stent_auto_colors(node, [m for m, _ in pc])
    for mesh, times in pc:
        shp = _shape(mesh)
        cmds.connectAttr(shp + ".outMesh", "%s.pattern[%d].shape" % (base, j))
        cmds.setAttr("%s.pattern[%d].repeat" % (base, j), times)
        _show_source(shp, sources)
        j += 1


def remove_pattern(node, layout, pattern):
    """Removes pattern `pattern` (its index) from layout `layout`."""
    cmds.removeMultiInstance("%s.layout[%d].pattern[%d]" % (node, layout, pattern), b=True)


def remove_layout(node, index):
    cmds.removeMultiInstance("%s.layout[%d]" % (node, index), b=True)


# ---- stent control colours: a "stent" colour set on the pattern meshes
def _stent_axes(node, shapes):
    """(around, up) axis codes 1..6 (+X +Y +Z -X -Y -Z), picked the way stentGen picks them."""
    a = cmds.getAttr(node + ".aroundAxis") if node else 0
    u = cmds.getAttr(node + ".upAxis") if node else 0
    lo, hi = [1e30] * 3, [-1e30] * 3
    for shp in shapes:
        for p in om.MFnMesh(om.MSelectionList().add(shp).getDagPath(0)).getPoints(om.MSpace.kObject):
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
    ext = [hi[k] - lo[k] for k in range(3)]
    if a and u and (a - 1) % 3 == (u - 1) % 3:
        u = 0
    if not a and not u:
        depth = 2
        if ext[0] < ext[depth]:
            depth = 0
        if ext[1] < ext[depth]:
            depth = 1
        return {2: (1, 2), 1: (1, 6), 0: (6, 2)}[depth]
    if not a or not u:
        given = ((a or u) - 1) % 3
        o1, o2 = (given + 1) % 3, (given + 2) % 3
        other = (o1 if ext[o1] >= ext[o2] else o2) + 1
        return (a, other) if a else (other, u)
    return a, u


def stent_colors(target, tolerance=None, keep=False, show=True):
    """Adds (or resets) a "stent" colour set on pattern meshes, showing what stentGen does with them, ready to
    paint over (Mesh Display > Paint Vertex Color Tool):
      red   stiff (1) .. bends (0) when Close Gaps squeezes, worked out from how tall the material is through
            each vertex: connector bars bend, struts running up the piece don't. Used with Stiffness below 1.
      green 0.5 stays; 1 pushes out by the node's Push Distance, 0 in (while the stent is open).
      blue  1 on the piece's bounding-box edges: weld points. With the colour set only blue vertices weld.
    stentGen colours its patterns this way when they are added (keeping any that already have the set).
    target: a stentGen node (all its patterns) or meshes. keep: leave meshes that already have the set alone.
    show: shade the meshes so the colours show. Returns the shapes coloured."""
    node = None
    if isinstance(target, str) and cmds.objExists(target) and cmds.nodeType(target) == "stentGen":
        node = target
        shapes = sorted({_shape(shp) for _, l in stent_layouts(node) for shp in l})
        tol = tolerance if tolerance is not None else max(cmds.getAttr(node + ".weldDistance"), 1e-5)
    else:
        shapes = _mesh_shapes(target)
        tol = tolerance
    if not shapes:
        raise RuntimeError("No pattern meshes to colour")
    if keep:
        shapes = [shp for shp in shapes if "stent" not in (cmds.polyColorSet(shp, q=True, allColorSets=True) or [])]
        if not shapes:
            return []
    ax_code, up_code = _stent_axes(node, shapes)

    def comp(p, code):
        return p[(code - 1) % 3] * (1.0 if code <= 3 else -1.0)
    for shp in shapes:
        fn = om.MFnMesh(om.MSelectionList().add(shp).getDagPath(0))
        pts = [(comp(p, ax_code), comp(p, up_code)) for p in fn.getPoints(om.MSpace.kObject)]
        counts, conn = fn.getVertices()
        faces, o = [], 0
        for c in counts:
            faces.append([pts[v] for v in conn[o:o + c]])
            o += c
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        H = max(y1 - y0, 1e-9)
        eps = 1e-5 * max(H, x1 - x0)
        t = tol if tol is not None else 1e-3 * max(H, x1 - x0)
        runs = {}   # x -> merged [y0, y1] runs of material up the piece through it

        def runs_at(x):
            key = round(x / eps)
            if key not in runs:
                segs = []
                for f in faces:
                    lo_, hi_ = 1e30, -1e30
                    for k in range(len(f)):
                        p, q = f[k], f[(k + 1) % len(f)]
                        dp, dq = p[0] - x, q[0] - x
                        if abs(dp) <= eps:
                            lo_, hi_ = min(lo_, p[1]), max(hi_, p[1])
                        if (dp < -eps and dq > eps) or (dp > eps and dq < -eps):
                            y = p[1] + (q[1] - p[1]) * dp / (dp - dq)
                            lo_, hi_ = min(lo_, y), max(hi_, y)
                    if hi_ >= lo_:
                        segs.append([lo_, hi_])
                segs.sort()
                merged = []
                for sg in segs:
                    if merged and sg[0] <= merged[-1][1] + eps:
                        merged[-1][1] = max(merged[-1][1], sg[1])
                    else:
                        merged.append(sg)
                runs[key] = merged
            return runs[key]
        groups = {}
        for i, (x, y) in enumerate(pts):
            T = next((r[1] - r[0] for r in runs_at(x) if r[0] - eps <= y <= r[1] + eps), H)
            red = round(min(max(T / H, 0.0), 1.0) * 20) / 20.0
            blue = 1.0 if min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y1)) <= t else 0.0
            groups.setdefault((red, blue), []).append("%s.vtx[%d]" % (shp, i))
        if "stent" not in (cmds.polyColorSet(shp, q=True, allColorSets=True) or []):
            cmds.polyColorSet(shp, create=True, colorSet="stent", representation="RGB")
        cmds.polyColorSet(shp, currentColorSet=True, colorSet="stent")
        for (red, blue), vs in groups.items():
            cmds.polyColorPerVertex(vs, rgb=(red, 0.5, blue))
        cmds.setAttr(shp + ".displayColors", 1)
        if show:
            _show_source(shp, "restore")   # shaded, so the colours show
    return shapes


def _stent_auto_colors(node, meshes):
    """The control colours on newly added patterns that don't have them yet (best effort: never stops the add)."""
    try:
        stent_colors(sorted({_shape(m) for m in meshes}), max(cmds.getAttr(node + ".weldDistance"), 1e-5),
                     keep=True, show=False)
    except Exception as e:   # e.g. a mesh with no area
        cmds.warning("stent: couldn't add control colours: %s" % e)
