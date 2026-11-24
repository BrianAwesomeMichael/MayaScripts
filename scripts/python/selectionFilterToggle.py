# Replaces the Maya icon in the bottom left toolbar with a selection filtering button

import maya.cmds as cmds
import maya.mel as mel

try:
    from PySide6 import QtWidgets, QtCore, QtGui
    import shiboken6 as shiboken
except ImportError:
    from PySide2 import QtWidgets, QtCore, QtGui
    import shiboken2 as shiboken

# ============================================================
# Selection Filter
# ============================================================



def toggleSelectionFilter(fType, force=False, all_types=False):
    global selection_filter_enabled

    if not force and selection_filter_enabled:
        mel.eval('setObjectPickMask "All" 1;')
        cmds.selectMode(object=True)
        selection_filter_enabled = False
        cmds.headsUpMessage("Object Mode", verticalOffset=100, time=2.0)
        return False

    if fType in specialtyFilters:
        if not all_types:
            return False

        selection_types = specialtyFilters[fType]
    elif any(fType in child_types for child_types in specialtyFilters.values()):
        selection_types = [fType]
    else:
        return False

    mel.eval('setObjectPickMask "All" 0;')
    cmds.selectMode(object=True)
    cmds.selectType(allObjects=False)

    for selection_type in selection_types:
        cmds.selectType(**{selection_type: True})

    selection_filter_enabled = True
    return True



# ============================================================
# Selection Filter Button
# ============================================================

parent = "ToolBox|MainToolboxLayout"
maya_icon = "mayaHomeToolboxButton"
selection_filter_frame_name = "selectionFilterButtonFrame"
selection_filter_inner_name = "selectionFilterButtonInner"
selection_filter_button_name = "selectionFilterButton"

# Default mode
specialtyFilters = {
    "Marker": ["handle", "ikHandle"],
    "Joint": ["joint"],
    "Curve": ["nurbsCurve", "cos", "stroke"],
    "Surface": ["nurbsSurface", "polymesh", "subdiv", "plane"],
    "Deformer": ["cluster", "lattice", "sculpt", "nonlinear"],
    "Dynamic": ["particleShape", "emitter", "field", "fluid", "hairSystem", "follicle", "nCloth", "nRigid", "dynamicConstraint", "spring", "collisionModel", "rigidBody", "rigidConstraint"],
    "Rendering": ["light", "camera", "texture"],
    "Other": ["ikEndEffector", "locator", "dimension"]
}
selection_filter_mode = "Deformer"
selection_filter_type = "cluster"
selection_filter_enabled = False
selection_filter_all_types = False

# Normal icon = off; Partial icon = on
selection_filter_icons = {
    "Marker": ("pickHandlesObj.png", "pickHandlesObj.png"),
    "Joint": ("pickJointObj.png", "pickJointObj.png"),
    "Curve": ("pickCurveObj.png", "pickCurveObj.png"),
    "Surface": ("pickGeometryObj.png", "pickGeometryObj.png"),
    "Deformer": ("pickDeformerObj.png", "pickDeformerObj.png"),
    "Dynamic": ("pickDynamicsObj.png", "pickDynamicsObj.png"),
    "Rendering": ("pickRenderingObj.png", "pickRenderingObj.png"),
    "Other": ("pickOtherObj.png", "pickOtherObj.png"),
}

def get_maya_window_bg():
    app = QtWidgets.QApplication.instance()
    color = app.palette().color(QtGui.QPalette.Window)
    return (color.redF(), color.greenF(), color.blueF())


def updateSelectionFilterButton():
    if not cmds.control(selection_filter_button_name, exists=True):
        return

    icon_index = 1 if selection_filter_enabled and selection_filter_all_types else 0

    if selection_filter_mode not in selection_filter_icons:
        return

    background_color = cmds.displayRGBColor("hilite", query=True)

    if selection_filter_enabled and not selection_filter_all_types:
        background_color = tuple(color * 0.5 for color in background_color)
    
    label = selection_filter_mode if selection_filter_all_types else selection_filter_type
    label = label[0].upper() + label[1:] if label else ""

    cmds.iconTextButton(
        selection_filter_button_name,
        edit=True,
        label=label[:7],
        annotation=label,
        image=selection_filter_icons[selection_filter_mode][icon_index],
        enableBackground=True if selection_filter_enabled else False,
        backgroundColor=background_color
    )


def onSelectionFilterButtonClicked(*args):
    global selection_filter_enabled

    selection_filter_enabled = toggleSelectionFilter(
        selection_filter_type,
        all_types=selection_filter_all_types
    )
    updateSelectionFilterButton()


def createSelectionFilterContextMenu():
    menu_name = "selectionFilterContextMenu"

    if cmds.popupMenu(menu_name, exists=True):
        cmds.deleteUI(menu_name)

    cmds.popupMenu(
        menu_name,
        parent=selection_filter_button_name,
        button=3
    )

    for fType, child_types in specialtyFilters.items():
        submenu = cmds.menuItem(
            label=fType,
            parent=menu_name,
            subMenu=True,
            tearOff=False
        )

        cmds.menuItem(
            label="All",
            parent=submenu,
            command=lambda *args, mode=fType: setSelectionFilterMode(mode, all_types=True)
        )

        for selection_type in child_types:
            cmds.menuItem(
                label=selection_type,
                parent=submenu,
                command=lambda *args, mode=fType, child=selection_type: setSelectionFilterMode(mode, selection_type=child)
            )
"""
    cmds.menuItem(
        divider=True,
        parent=menu_name
    )

    for fType in selectionFilters:
        cmds.menuItem(
            label=fType,
            parent=menu_name,
            command=lambda *args, mode=fType: setSelectionFilterMode(mode)
        )
"""


def setSelectionFilterMode(fType, selection_type=None, all_types=False, *args):
    global selection_filter_mode
    global selection_filter_type
    global selection_filter_enabled
    global selection_filter_all_types

    selection_filter_mode = fType
    selection_filter_type = selection_type if selection_type is not None else fType
    selection_filter_all_types = all_types

    selection_filter_enabled = toggleSelectionFilter(
        selection_filter_type,
        force=True,
        all_types=all_types
    )

    updateSelectionFilterButton()


if not cmds.layout(parent, exists=True):
    cmds.warning("Maya Toolbox layout was not found.")
else:
    # Remove the previous button or frame if the script is rerun.
    existing_frame = parent + "|" + selection_filter_frame_name
    existing_button = parent + "|" + selection_filter_button_name

    if cmds.control(existing_frame, exists=True):
        cmds.deleteUI(existing_frame)
    elif cmds.control(existing_button, exists=True):
        cmds.deleteUI(existing_button)

    cmds.setParent(parent)

    # Outer gray layer.
    selection_filter_frame = cmds.formLayout(
        selection_filter_frame_name,
        parent=parent,
        width=36,
        height=36,
        enableBackground=True,
        backgroundColor=cmds.displayRGBColor("templateDormant", query=True)
    )

    # Inner dark layer.
    selection_filter_inner = cmds.formLayout(
        selection_filter_inner_name,
        parent=selection_filter_frame,
        enableBackground=True,
        backgroundColor=get_maya_window_bg()
    )

    cmds.formLayout(
        selection_filter_frame,
        edit=True,
        attachForm=[
            (selection_filter_inner, "top", 1),
            (selection_filter_inner, "left", 1),
            (selection_filter_inner, "right", 1),
            (selection_filter_inner, "bottom", 1)
        ]
    )

    # Selection filter button on top.
    selection_filter_button = cmds.iconTextButton(
        selection_filter_button_name,
        parent=selection_filter_inner,
        style="iconAndTextVertical",
        label="",
        image=selection_filter_icons[selection_filter_mode][0],
        width=34,
        height=34,
        annotation="Toggle selection filter",
        command=onSelectionFilterButtonClicked
    )

    cmds.formLayout(
        selection_filter_inner,
        edit=True,
        attachForm=[
            (selection_filter_button, "top", 0),
            (selection_filter_button, "left", 0),
            (selection_filter_button, "right", 0),
            (selection_filter_button, "bottom", 0)
        ]
    )

    updateSelectionFilterButton()
    createSelectionFilterContextMenu()

    # Hide the Maya logo.
    if cmds.control(maya_icon, exists=True):
        cmds.control(maya_icon, edit=True, visible=False)

    # Position the frame at the bottom of the form.
    cmds.formLayout(
        parent,
        edit=True,
        attachForm=[
            (selection_filter_frame, "left", 1),
            (selection_filter_frame, "right", 1),
            (selection_filter_frame, "bottom", 2)
        ],
        attachNone=[
            (selection_filter_frame, "top")
        ]
    )

    updateSelectionFilterButton()
    
"""
# Retain a block of commented out code for reverting it while troubleshooting
# Cleanup existing selection filter controls
parent = "ToolBox|MainToolboxLayout"

for control_name in (
    selection_filter_frame_name,
    selection_filter_button_name
):
    control_path = parent + "|" + control_name

    if cmds.control(control_path, exists=True):
        cmds.deleteUI(control_path)

# Also remove the frame if it exists under the expected parent
if cmds.control(parent + "|" + selection_filter_frame_name, exists=True):
    cmds.deleteUI(parent + "|" + selection_filter_frame_name)
   
# Save this old list 
selection_filter_icons = {
    "Marker": ("pickHandlesObj.png", "pickHandlesObjPartial.png"),
    "Joint": ("pickJointObj.png", "pickJointObjPartial.png"),
    "Curve": ("pickCurveObj.png", "pickCurveObjPartial.png"),
    "Surface": ("pickGeometryObj.png", "pickGeometryObjPartial.png"),
    "Deformer": ("pickDeformerObj.png", "pickDeformerObjPartial.png"),
    "Dynamic": ("pickDynamicsObj.png", "pickDynamicsObjPartial.png"),
    "Rendering": ("pickRenderingObj.png", "pickRenderingObjPartial.png"),
    "Other": ("pickOtherObj.png", "pickOtherObjPartial.png"),
    "cluster": ("cluster.png", "pickDeformerObjPartial.png")
}
"""