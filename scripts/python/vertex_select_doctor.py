"""
Vertex Select Doctor  -  Maya
-----------------------------
Checks (and optionally fixes) everything that commonly stops a marquee/drag
select from grabbing ALL vertices on a mesh, including the ones facing away
from the camera.

Usage: select your mesh(es) (object or components), then run:
    import vertex_select_doctor; vertex_select_doctor.show()
or paste the whole file into a Python tab of the Script Editor and run it.
"""

import maya.cmds as cmds
import maya.mel as mel

WIN = "vertexSelectDoctorWin"


# ----------------------------------------------------------------- helpers
def _target_meshes():
    """Mesh shapes from the selection, falling back to hilited objects."""
    nodes = cmds.ls(sl=True, o=True, long=True) or []
    nodes += cmds.ls(hilite=True, long=True) or []
    shapes = []
    for n in set(nodes):
        if cmds.nodeType(n) == "mesh":
            cand = [n]
        else:
            cand = cmds.listRelatives(n, shapes=True, type="mesh", fullPath=True) or []
        for s in cand:
            if not cmds.getAttr(s + ".intermediateObject") and s not in shapes:
                shapes.append(s)
    return shapes


def _transform(shape):
    return cmds.listRelatives(shape, parent=True, fullPath=True)[0]


def _hierarchy(shape):
    """Shape plus every parent up to the world."""
    out, node = [shape], shape
    while True:
        p = cmds.listRelatives(node, parent=True, fullPath=True)
        if not p:
            return out
        node = p[0]
        out.append(node)


def _model_panels():
    return [p for p in (cmds.getPanel(type="modelPanel") or [])
            if cmds.modelPanel(p, q=True, exists=True)]


# ----------------------------------------------------------------- checks
# Each check returns a list of (problem_text, fix_callable) tuples.

def check_camera_based_selection():
    issues = []
    if cmds.selectPref(q=True, useDepth=True):
        issues.append(("Camera-based selection is ON (only front-facing/visible verts get picked)",
                       lambda: cmds.selectPref(useDepth=False)))
    if cmds.selectPref(q=True, paintSelectWithDepth=True):
        issues.append(("Camera-based PAINT selection is ON",
                       lambda: cmds.selectPref(paintSelectWithDepth=False)))
    return issues


def check_viewport_backface_culling():
    issues = []
    for p in _model_panels():
        try:
            if cmds.modelEditor(p, q=True, backfaceCulling=True):
                issues.append(("Viewport backface culling ON in %s" % p,
                               lambda p=p: cmds.modelEditor(p, e=True, backfaceCulling=False)))
        except RuntimeError:
            pass
    return issues


def check_isolate_select():
    issues = []
    for p in _model_panels():
        if cmds.isolateSelect(p, q=True, state=True):
            issues.append(("Isolate Select is ON in %s (non-isolated components can't be picked)" % p,
                           lambda p=p: cmds.isolateSelect(p, state=False)))
    return issues


def check_select_constraints():
    issues = []
    if cmds.polySelectConstraint(q=True, mode=True) != 0:
        issues.append(("A Poly Selection Constraint is active",
                       lambda: mel.eval("resetPolySelectConstraint;")))
    return issues


def check_select_mask():
    issues = []
    if not cmds.selectType(q=True, polymeshVertex=True):
        issues.append(("Vertex selection mask is OFF",
                       lambda: cmds.selectType(polymeshVertex=True)))
    if not cmds.selectType(q=True, polymesh=True):
        issues.append(("Polygon object selection mask is OFF",
                       lambda: cmds.selectType(polymesh=True)))
    return issues


def check_soft_select():
    issues = []
    if cmds.softSelect(q=True, softSelectEnabled=True):
        issues.append(("Soft Select is ON (not a blocker, but can be confusing)",
                       lambda: cmds.softSelect(softSelectEnabled=False)))
    return issues


def check_mesh(shape):
    issues = []
    short = shape.split("|")[-1]

    # per-mesh backface culling (Attribute Editor > Mesh Component Display)
    if cmds.getAttr(shape + ".backfaceCulling") != 0:
        issues.append(("%s: mesh Backface Culling is ON" % short,
                       lambda s=shape: cmds.setAttr(s + ".backfaceCulling", 0)))

    for node in _hierarchy(shape):
        n = node.split("|")[-1]

        # hidden
        if cmds.attributeQuery("visibility", node=node, exists=True) and not cmds.getAttr(node + ".visibility"):
            if not cmds.getAttr(node + ".visibility", lock=True) and not cmds.listConnections(node + ".visibility", s=True, d=False):
                issues.append(("%s: hidden" % n,
                               lambda x=node: cmds.setAttr(x + ".visibility", 1)))
            else:
                issues.append(("%s: hidden (visibility locked/connected - fix manually)" % n, None))

        # template
        if cmds.attributeQuery("template", node=node, exists=True) and cmds.getAttr(node + ".template"):
            issues.append(("%s: is templated" % n,
                           lambda x=node: cmds.setAttr(x + ".template", 0)))

        # drawing overrides (reference / template / off)
        if cmds.attributeQuery("overrideEnabled", node=node, exists=True) and cmds.getAttr(node + ".overrideEnabled"):
            if cmds.getAttr(node + ".overrideDisplayType") != 0:
                issues.append(("%s: Drawing Override set to Template/Reference" % n,
                               lambda x=node: cmds.setAttr(x + ".overrideDisplayType", 0)))
            if not cmds.getAttr(node + ".overrideVisibility"):
                issues.append(("%s: Drawing Override visibility OFF" % n,
                               lambda x=node: cmds.setAttr(x + ".overrideVisibility", 1)))

        # display layers
        for lyr in set(cmds.listConnections(node, type="displayLayer") or []):
            if lyr == "defaultLayer":
                continue
            if cmds.getAttr(lyr + ".displayType") != 0:
                issues.append(("%s: display layer '%s' is Template/Reference" % (n, lyr),
                               lambda l=lyr: cmds.setAttr(l + ".displayType", 0)))
            if not cmds.getAttr(lyr + ".visibility"):
                issues.append(("%s: display layer '%s' is hidden" % (n, lyr),
                               lambda l=lyr: cmds.setAttr(l + ".visibility", 1)))
    return issues


def run_checks():
    shapes = _target_meshes()
    issues = []
    issues += check_camera_based_selection()
    issues += check_viewport_backface_culling()
    issues += check_isolate_select()
    issues += check_select_constraints()
    issues += check_select_mask()
    issues += check_soft_select()
    for s in shapes:
        issues += check_mesh(s)
    return shapes, issues


# ----------------------------------------------------------------- refresh
def refresh_meshes(shapes):
    """Re-hilite the meshes in vertex mode so the viewport picks up changes."""
    if not shapes:
        return
    xforms = list({_transform(s) for s in shapes})
    cmds.select(xforms, r=True)
    cmds.hilite(xforms, unHilite=True)
    for s in shapes:
        cmds.dgdirty(s)
    cmds.hilite(xforms)
    cmds.selectMode(component=True)
    cmds.selectType(vertex=True)
    cmds.select(clear=True)
    cmds.refresh(force=True)


def select_all_verts(*_):
    """Fallback: select every vertex directly, no camera involved."""
    shapes = _target_meshes()
    if not shapes:
        cmds.warning("Select a mesh first.")
        return
    cmds.select([s + ".vtx[*]" for s in shapes], r=True)


# ----------------------------------------------------------------- UI
def _report(*_):
    shapes, issues = run_checks()
    lines = ["Meshes checked: %s" % (", ".join(s.split("|")[-1] for s in shapes) or "NONE - select a mesh"), ""]
    if not issues:
        lines.append("All clear - nothing found blocking full vertex selection.")
    for txt, fix in issues:
        lines.append(("[fixable]  " if fix else "[manual]   ") + txt)
    cmds.scrollField("vsdReport", e=True, text="\n".join(lines))
    return shapes, issues


def _fix_all(*_):
    shapes, issues = run_checks()
    fixed = 0
    for txt, fix in issues:
        if fix:
            try:
                fix()
                fixed += 1
            except Exception as e:
                cmds.warning("Couldn't fix '%s': %s" % (txt, e))
    refresh_meshes(shapes)
    _report()
    print("Vertex Select Doctor: fixed %d issue(s), meshes refreshed." % fixed)


def show():
    if cmds.window(WIN, exists=True):
        cmds.deleteUI(WIN)
    cmds.window(WIN, title="Vertex Select Doctor", widthHeight=(520, 360))
    cmds.columnLayout(adjustableColumn=True, rowSpacing=4)
    cmds.text(label="Select mesh(es), then Check. Fix All also refreshes the meshes.", align="left")
    cmds.scrollField("vsdReport", editable=False, wordWrap=True, height=260)
    cmds.rowLayout(numberOfColumns=3, adjustableColumn=3)
    cmds.button(label="Check", width=120, command=_report)
    cmds.button(label="Fix All + Refresh", width=140, command=_fix_all)
    cmds.button(label="Just Select All Verts", command=select_all_verts)
    cmds.setParent("..")
    cmds.showWindow(WIN)
    _report()

