"""
Alembic import with color sets (-recreateAllColorSets)

Browse to an .abc with the native Windows file dialog and import it into
the current scene with -rcs. Any mesh that comes in with a color set gets
display colors switched on so you can see it immediately.

Usage: run in the Script Editor (Python tab), or middle-drag onto a shelf.
"""

import maya.cmds as cmds


def _ensure_abc_plugin():
    if not cmds.pluginInfo("AbcImport", q=True, loaded=True):
        cmds.loadPlugin("AbcImport")


def _show_color_sets(meshes):
    found = []
    for mesh in meshes:
        if cmds.getAttr(mesh + ".intermediateObject"):
            continue
        sets = cmds.polyColorSet(mesh, q=True, allColorSets=True) or []
        if sets:
            cmds.setAttr(mesh + ".displayColors", 1)
            cmds.setAttr(mesh + ".displayColorChannel", "None", type="string")
            found.append((mesh, sets))
    return found


def abc_import_with_colorsets():
    _ensure_abc_plugin()

    # dialogStyle=1 = native OS (Windows) file browser
    result = cmds.fileDialog2(
        fileFilter="Alembic (*.abc)",
        dialogStyle=1,
        fileMode=1,
        caption="Import Alembic",
    )
    if not result:
        return
    path = result[0]

    before = set(cmds.ls(type="mesh", long=True))
    cmds.AbcImport(path, mode="import", recreateAllColorSets=True)

    new_meshes = [m for m in cmds.ls(type="mesh", long=True) if m not in before]
    found = _show_color_sets(new_meshes)

    if found:
        lines = ["{}: {}".format(m.split("|")[-1], ", ".join(s)) for m, s in found]
        print("Color sets imported:\n  " + "\n  ".join(lines))
        cmds.inViewMessage(
            amg="Imported <hl>{}</hl> mesh(es) with color sets".format(len(found)),
            pos="topCenter", fade=True,
        )
    else:
        cmds.warning(
            "Alembic imported, but no color sets were created. The color data in "
            "this file probably isn't face-varying C3f/C4f, so Maya can't read it."
        )


"""
Alembic import with color sets (-recreateAllColorSets)

Browse to an .abc with the native Windows file dialog and import it into
the current scene with -rcs. Any mesh that comes in with a color set gets
display colors switched on so you can see it immediately.

Usage: run in the Script Editor (Python tab), or middle-drag onto a shelf.
"""

import os
import maya.cmds as cmds


def _ensure_abc_plugin():
    if not cmds.pluginInfo("AbcImport", q=True, loaded=True):
        cmds.loadPlugin("AbcImport")


def _show_color_sets(meshes):
    found = []
    for mesh in meshes:
        if cmds.getAttr(mesh + ".intermediateObject"):
            continue
        sets = cmds.polyColorSet(mesh, q=True, allColorSets=True) or []
        if sets:
            cmds.setAttr(mesh + ".displayColors", 1)
            cmds.setAttr(mesh + ".displayColorChannel", "None", type="string")
            found.append((mesh, sets))
    return found


def _start_dir():
    """Project's alembic cache folder -> project/cache -> project root -> None."""
    root = cmds.workspace(q=True, rootDirectory=True)
    if not root or not os.path.isdir(root):
        return None

    candidates = []
    # Use the project's own alembic rule if set (default is cache/alembic)
    rule = cmds.workspace(fileRuleEntry="alembicCache")
    if rule:
        candidates.append(cmds.workspace(expandName=rule))
    candidates += [
        os.path.join(root, "cache", "alembic"),
        os.path.join(root, "cache"),
        root,
    ]

    for path in candidates:
        if path and os.path.isdir(path):
            return os.path.normpath(path)
    return None


def abc_import_with_colorsets():
    _ensure_abc_plugin()

    kwargs = dict(
        fileFilter="Alembic (*.abc)",
        dialogStyle=1,  # native OS (Windows) file browser
        fileMode=1,
        caption="Import Alembic",
    )
    start = _start_dir()
    if start:
        kwargs["startingDirectory"] = start

    result = cmds.fileDialog2(**kwargs)
    if not result:
        return
    path = result[0]

    before = set(cmds.ls(type="mesh", long=True))
    cmds.AbcImport(path, mode="import", recreateAllColorSets=True)

    new_meshes = [m for m in cmds.ls(type="mesh", long=True) if m not in before]
    found = _show_color_sets(new_meshes)

    if found:
        lines = ["{}: {}".format(m.split("|")[-1], ", ".join(s)) for m, s in found]
        print("Color sets imported:\n  " + "\n  ".join(lines))
        cmds.inViewMessage(
            amg="Imported <hl>{}</hl> mesh(es) with color sets".format(len(found)),
            pos="topCenter", fade=True,
        )
    else:
        cmds.warning(
            "Alembic imported, but no color sets were created. The color data in "
            "this file probably isn't face-varying C3f/C4f, so Maya can't read it."
        )


