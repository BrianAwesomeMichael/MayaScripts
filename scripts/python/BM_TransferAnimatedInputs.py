"""
BM_TransferAnimatedInputs.py

Move incoming ANIMATION / DRIVEN-KEY connections from one node onto another.

Usage:
    Select the SOURCE node first (the one that currently HAS the animation),
    then shift-select the TARGET node (where the animation should end up).
    Then run:

        import BM_TransferAnimatedInputs as bmt
        bmt.transfer_animated_inputs()

Behaviour (per the agreed design):
  * Source = first selected, Target = second selected.
  * Any incoming connection whose upstream node is an animCurve / driven key
    (directly, or through a unitConversion / blendWeighted / pairBlend /
    animBlendNode passthrough) is DISCONNECTED from the source and RECONNECTED
    to the matching plug on the target.
  * Matching plug = the SAME attribute path, including the same array index.
    e.g.  source.colorEntryList[3].position  ->  target.colorEntryList[3].position
    The indexed element is created on the target automatically when connected.
  * "Whole entry": for every array-compound element that had at least one
    animated input (e.g. a ramp's colorEntryList[i]), the static sibling values
    (colour, position, interpolation, ...) are also copied across so the moved
    ramp point is reproduced completely on the target.

Notes:
  * Moving the connection uses the exact plug Maya reports, so it is reliable at
    any nesting depth.  The static-value copy is best-effort and is wrapped per
    leaf, so an unusual attribute just gets skipped (and reported) rather than
    aborting the whole operation.
  * The operation is wrapped in a single undo chunk.
"""

import maya.cmds as cmds


# Upstream utility nodes we will "see through" when deciding whether an incoming
# connection ultimately originates from animation / a driven key.
_PASSTHROUGH = ('unitConversion', 'blendWeighted', 'pairBlend')

# Numeric compound attribute types treated as a single value (e.g. colour),
# rather than recursing into their .R/.G/.B (or .X/.Y/.Z) components.
_COMPOUND_NUMERIC = ('double3', 'float3', 'double2', 'float2',
                     'long3', 'short3', 'double4', 'float4')


def _is_anim_driven(node, depth=0, seen=None):
    """True if 'node' is an animCurve, or feeds from one through a passthrough."""
    node_type = cmds.nodeType(node)
    if node_type.startswith('animCurve'):
        return True
    if depth >= 4:
        return False
    if seen is None:
        seen = set()
    if node in seen:
        return False
    seen.add(node)
    if node_type in _PASSTHROUGH or node_type.startswith('animBlendNode'):
        for up in (cmds.listConnections(node, s=True, d=False) or []):
            if _is_anim_driven(up, depth + 1, seen):
                return True
    return False


def _seg_name(plug):
    """Bare attribute name of a plug's last segment, e.g.
    'node.colorEntryList[3]' -> 'colorEntryList'."""
    seg = plug.rsplit('.', 1)[-1]
    if '[' in seg:
        seg = seg[:seg.find('[')]
    return seg


def _entry_of(plug):
    """The array-element ancestor of a plug (up to & including the first ']'),
    or the plug itself if it is not inside an array.
        'r.colorEntryList[3].position' -> 'r.colorEntryList[3]'
        'r.translateX'                 -> 'r.translateX'
    """
    node, attr = plug.split('.', 1)
    close = attr.find(']')
    if close != -1:
        attr = attr[:close + 1]
    return node + '.' + attr


def _leaves(node, plug):
    """Yield the leaf plugs under 'plug'. Numeric compounds (colour etc.) are
    yielded whole unless one of their components is individually connected."""
    try:
        attr_type = cmds.getAttr(plug, type=True)
    except Exception:
        attr_type = None

    children = cmds.attributeQuery(_seg_name(plug), node=node,
                                   listChildren=True) or []

    if attr_type in _COMPOUND_NUMERIC:
        # Whole compound connected -> move as one.
        if cmds.connectionInfo(plug, isDestination=True):
            yield plug
            return
        # A component connected on its own -> recurse so we move just that one.
        if any(cmds.connectionInfo(plug + '.' + c, isDestination=True)
               for c in children):
            for c in children:
                for leaf in _leaves(node, plug + '.' + c):
                    yield leaf
            return
        yield plug
        return

    if not children:
        yield plug
        return

    for c in children:
        for leaf in _leaves(node, plug + '.' + c):
            yield leaf


def _copy_static_value(src_plug, dst_plug):
    """Copy a static value from src_plug to dst_plug. Returns True on success."""
    if cmds.connectionInfo(dst_plug, isDestination=True):
        return False                       # don't clobber a target connection
    if cmds.connectionInfo(src_plug, isDestination=True):
        return False                       # animated; handled as a connection
    if not cmds.getAttr(dst_plug, settable=True):
        return False

    attr_type = cmds.getAttr(src_plug, type=True)
    value = cmds.getAttr(src_plug)

    if isinstance(value, list) and len(value) == 1 and \
            isinstance(value[0], (list, tuple)):
        comps = list(value[0])
        cmds.setAttr(dst_plug, *comps, type=attr_type)
    elif isinstance(value, (str,)):
        cmds.setAttr(dst_plug, value, type='string')
    else:
        cmds.setAttr(dst_plug, value)
    return True


def transfer_animated_inputs():
    """Move animated / driven incoming connections from the first selected node
    (source) onto the second selected node (target)."""
    sel = cmds.ls(sl=True, long=True)
    if len(sel) < 2:
        cmds.warning("Select the SOURCE node first, then the TARGET node.")
        return
    source, target = sel[0], sel[1]
    if source == target:
        cmds.warning("Source and target are the same node.")
        return

    # Find incoming connections; keep only those originating from animation.
    conns = cmds.listConnections(source, s=True, d=False,
                                 connections=True, plugs=True) or []
    entries = []
    seen_entries = set()
    for i in range(0, len(conns), 2):
        dest_plug = conns[i]                       # plug ON the source node
        up_plug = conns[i + 1]                      # upstream output plug
        if not _is_anim_driven(up_plug.split('.')[0]):
            continue
        entry = _entry_of(dest_plug)
        if entry not in seen_entries:
            seen_entries.add(entry)
            entries.append(entry)

    if not entries:
        cmds.warning("No incoming animation / driven-key connections found on "
                     "'%s'." % source.split('|')[-1])
        return

    moved = 0
    copied = 0
    skipped = []

    cmds.undoInfo(openChunk=True)
    try:
        for entry_plug in entries:
            for src_leaf in _leaves(source, entry_plug):
                attr_path = src_leaf.split('.', 1)[1]
                dst_leaf = target + '.' + attr_path

                upstream = [u for u in (cmds.listConnections(
                                src_leaf, s=True, d=False, plugs=True) or [])
                            if _is_anim_driven(u.split('.')[0])]

                if upstream:
                    try:
                        cmds.disconnectAttr(upstream[0], src_leaf)
                        cmds.connectAttr(upstream[0], dst_leaf, force=True)
                        moved += 1
                    except Exception as exc:
                        skipped.append("%s  (%s)" % (attr_path, exc))
                else:
                    try:
                        if _copy_static_value(src_leaf, dst_leaf):
                            copied += 1
                    except Exception as exc:
                        skipped.append("%s  (%s)" % (attr_path, exc))
    finally:
        cmds.undoInfo(closeChunk=True)

    cmds.select(target, replace=True)
    msg = "Moved %d animated connection(s), copied %d static value(s) " \
          "from '%s' to '%s'." % (moved, copied,
                                  source.split('|')[-1], target.split('|')[-1])
    print("// " + msg)
    if skipped:
        print("// Skipped %d plug(s):" % len(skipped))
        for s in skipped:
            print("//   " + s)
    cmds.headsUpMessage(msg, verticalOffset=100, time=3.0)
