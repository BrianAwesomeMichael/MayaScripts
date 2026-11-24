""" 10/26/26 v 1.0
OBJ SEQUENCE EXPORT TOOL  
Exported meshes are added to Maya transform object set to allow for repeated exportation.
You may export every X frames by using the Export Every field.
Sets are named: <SET_PREFIX_OBJ>_<name>
"""

import maya.cmds as cmds
import os
import time

WINDOW_NAME = "objSequenceExportToolWindow"
SET_PREFIX_OBJ = "ExportOBJ_"


# Remember export settings during the current Maya session.
# Does not reset these values if the script is executed again.

DEFAULT_EXPORT_SETTINGS = {
    "groups": True,
    "point_groups": True,
    "materials": True,
    "smoothing": True,
    "normals": True,
    "combine": False,
    "increment": 1,
    "export_order": 1,
    "destination": os.path.join(
        os.path.expanduser("~"),
        "Desktop"
    )
}

if "export_settings" not in globals():
    export_settings = DEFAULT_EXPORT_SETTINGS.copy()

if "UI" not in globals():
    UI = {}

# ===
# EXPORT SET FUNCTIONS
# ===

def OBJ_VerifyAndCreateSetAttrs(set_name):
    """Verify that an Export Set has all required custom attributes."""

    attributes = {
        "OBJ_groups": ("bool", DEFAULT_EXPORT_SETTINGS["groups"]),
        "OBJ_pointGroups": ("bool", DEFAULT_EXPORT_SETTINGS["point_groups"]),
        "OBJ_materials": ("bool", DEFAULT_EXPORT_SETTINGS["materials"]),
        "OBJ_smoothing": ("bool", DEFAULT_EXPORT_SETTINGS["smoothing"]),
        "OBJ_normals": ("bool", DEFAULT_EXPORT_SETTINGS["normals"]),
        "OBJ_combine": ("bool", DEFAULT_EXPORT_SETTINGS["combine"]),
        "OBJ_increment": ("long", DEFAULT_EXPORT_SETTINGS["increment"]),
        "OBJ_exportOrder": ("long", DEFAULT_EXPORT_SETTINGS["export_order"]),
        "OBJ_destination": ("string", DEFAULT_EXPORT_SETTINGS["destination"]),
    }
    for attr_name, (attr_type, default_value) in attributes.items():

        if cmds.attributeQuery(attr_name, node=set_name, exists=True):
            continue

        if attr_type == "string":
            cmds.addAttr(
                set_name,
                longName=attr_name,
                dataType="string"
            )

            cmds.setAttr(
                "{}.{}".format(set_name, attr_name),
                default_value,
                type="string"
            )

        else:
            cmds.addAttr(
                set_name,
                longName=attr_name,
                attributeType=attr_type,
                defaultValue=default_value
            )


def OBJ_LoadSetAttrs(set_name):
    """Load an Export Set's saved settings into the dictionary and UI."""

    OBJ_VerifyAndCreateSetAttrs(set_name)

    attributes = {
        "groups": "OBJ_groups",
        "point_groups": "OBJ_pointGroups",
        "materials": "OBJ_materials",
        "smoothing": "OBJ_smoothing",
        "normals": "OBJ_normals",
        "combine": "OBJ_combine",
        "increment": "OBJ_increment",
        "export_order": "OBJ_exportOrder",
        "destination": "OBJ_destination",
    }

    for setting, attr_name in attributes.items():
        export_settings[setting] = cmds.getAttr(
            "{}.{}".format(set_name, attr_name)
        )

    cmds.checkBox(
        UI["groupsExportOption"], e=True,
        value=export_settings["groups"]
    )
    cmds.checkBox(
        UI["pointGroupsExportOption"], e=True,
        value=export_settings["point_groups"]
    )
    cmds.checkBox(
        UI["materialsExportOption"], e=True,
        value=export_settings["materials"]
    )
    cmds.checkBox(
        UI["smoothingExportOption"], e=True,
        value=export_settings["smoothing"]
    )
    cmds.checkBox(
        UI["normalsExportOption"], e=True,
        value=export_settings["normals"]
    )
    cmds.checkBox(
        UI["combineExportOption"], e=True,
        value=export_settings["combine"]
    )
    cmds.intFieldGrp(
        UI["incField"], e=True,
        value1=export_settings["increment"]
    )
    cmds.optionMenu(
        UI["exportOrderOptionMenu"], e=True,
        select=export_settings["export_order"]
    )
    cmds.textField(
        UI["exportDestinationField"], e=True,
        text=export_settings["destination"]
    )


def get_export_sets():
    """Return all Maya objectSets beginning with SET_PREFIX_OBJ + _"""

    all_sets = cmds.ls(type="objectSet") or []

    return sorted(
        [s for s in all_sets if s.startswith(SET_PREFIX_OBJ)],
        key=str.lower
    )


def get_current_export_set():
    """Return the full Maya name of the currently selected Export Set."""

    if not UI.get("exportSetOptionMenu"):
        return None

    if not cmds.optionMenu(
        UI["exportSetOptionMenu"],
        exists=True
    ):
        return None

    items = cmds.optionMenu(
        UI["exportSetOptionMenu"],
        q=True,
        itemListLong=True
    ) or []

    if not items:
        return None

    display_name = cmds.optionMenu(
        UI["exportSetOptionMenu"],
        q=True,
        value=True
    )

    if not display_name or display_name == "-- No Export Sets --":
        return None

    set_name = SET_PREFIX_OBJ + display_name

    if not cmds.objExists(set_name):
        return None

    if cmds.nodeType(set_name) != "objectSet":
        return None

    return set_name


# ===
# REFRESH EXPORT SET MENU
# ===

def refresh_export_set_menu(*args):
    """Refresh the Export Set dropdown from the current scene."""

    current_set = get_current_export_set()
    current_display_name = None

    if current_set:
        current_display_name = current_set[len(SET_PREFIX_OBJ):]

    cmds.optionMenu(
        UI["exportSetOptionMenu"],
        e=True,
        deleteAllItems=True
    )

    export_sets = get_export_sets()

    if not export_sets:
        cmds.menuItem(
            label="-- No Export Sets --",
            parent=UI["exportSetOptionMenu"]
        )

        refresh_object_list()
        update_button_states()
        return

    for set_name in export_sets:
        display_name = set_name[len(SET_PREFIX_OBJ):]

        cmds.menuItem(
            label=display_name,
            parent=UI["exportSetOptionMenu"]
        )

    export_set_names = [
        s[len(SET_PREFIX_OBJ):]
        for s in export_sets
    ]

    if current_display_name in export_set_names:
        cmds.optionMenu(
            UI["exportSetOptionMenu"],
            e=True,
            value=current_display_name
        )

    set_name = get_current_export_set()

    if set_name:
        OBJ_LoadSetAttrs(set_name)

    refresh_object_list()
    update_button_states()


def export_set_changed(*args):
    """Update the object list and settings when the active Export Set changes."""

    set_name = get_current_export_set()

    if set_name:
        OBJ_LoadSetAttrs(set_name)

    refresh_object_list()
    update_button_states()


# ===
# OBJECT LIST
# ===


def sort_export_members(members, export_order=None):
    """Sort Export Set members according to the selected Export Order."""

    if export_order is None:
        export_order = export_settings["export_order"]

    if export_order == 3:
        # Alphabetical - Long Names
        return sorted(
            members,
            key=lambda obj: (cmds.ls(obj, long=True) or [obj])[0].lower()
        )

    elif export_order == 2:
        # Alphabetical - Short Names
        return sorted(
            members,
            key=lambda obj: obj.split("|")[-1].lower()
        )

    # Default Set Order: preserve Maya's returned order.
    return members


def highlight_all_objects(*args):
    """Highlight every item in the Export Set list."""

    items = cmds.textScrollList(
        UI["exportSetObjectList"],
        query=True,
        allItems=True
    ) or []

    for item in items:
        cmds.textScrollList(
            UI["exportSetObjectList"],
            edit=True,
            selectItem=item
        )


def clear_hilighting(*args):
    """Clear all highlighted items in the Export Set list."""

    cmds.textScrollList(
        UI["exportSetObjectList"],
        edit=True,
        deselectAll=True
    )

def refresh_object_list(*args):
    """Refresh the visible objects belonging to the active Export Set."""

    object_list = UI.get("exportSetObjectList")

    if not object_list:
        return

    cmds.textScrollList(
        object_list,
        e=True,
        removeAll=True
    )

    set_name = get_current_export_set()

    if not set_name:
        return

    members = cmds.sets(set_name, q=True) or []
    members = sort_export_members(members)

    for member in members:
        display_name = member

        if export_settings["export_order"] == 3:
            display_name = (cmds.ls(member, long=True) or [member])[0]

        cmds.textScrollList(
            object_list,
            edit=True,
            append=display_name
        )


# ===
# CREATE SET
# ===


def create_new_export_set(*args):
    """Create a new empty Export Set."""

    import re

    prefix = SET_PREFIX_OBJ


    # Find the first available numbered export set name.
    existing_names = cmds.ls(type="objectSet") or []
    existing_numbers = []

    for name in existing_names:
        match = re.fullmatch(
            re.escape(prefix) + r"Export(\d+)",
            name
        )

        if match:
            existing_numbers.append(int(match.group(1)))

    next_number = 1

    while next_number in existing_numbers:
        next_number += 1

    default_name = "Export{}".format(next_number)

    # Create the custom native Maya dialog.
    create_set_window_name = "newExportSetDialog"

    if cmds.window(create_set_window_name, exists=True):
        cmds.deleteUI(create_set_window_name)
    
    if cmds.windowPref(create_set_window_name, exists=True):
        cmds.windowPref(create_set_window_name, remove=True)

    window = cmds.window(
        create_set_window_name,
        title="New Export Set",
        sizeable=False,
        width=250,
    )

    cmds.columnLayout(
        adjustableColumn=True,
        rowSpacing=10,
        columnAttach=("both", 6)
    )

    cmds.text(
        label="Enter a name for the new export set:",
    )

    cmds.rowLayout(
        numberOfColumns=2,
        adjustableColumn=2,
        columnWidth2=(60, 150),
        columnAttach=[(1, "right", 0), (2, "both", 0)]
    )
    
    cmds.text(
        label=prefix,
        align="right",
        width=80
    )
    
    name_field = cmds.textField(
        text=default_name
    )
    
    cmds.setParent("..")


    def create_set(*unused):
        display_name = cmds.textField(
            name_field,
            query=True,
            text=True
        ).strip()

        if not display_name:
            cmds.warning("Export Set name cannot be empty.")
            return

        full_name = prefix + display_name

        if cmds.objExists(full_name):
            cmds.warning(
                'An object named "{}" already exists.'.format(
                    full_name
                )
            )
            return

        cmds.sets(
            empty=True,
            name=full_name
        )
        OBJ_VerifyAndCreateSetAttrs(full_name)

        cmds.deleteUI(window)

        refresh_export_set_menu()

        cmds.optionMenu(
            UI["exportSetOptionMenu"],
            e=True,
            value=display_name
        )

        export_set_changed()


    button_form = cmds.formLayout()

    create_button = cmds.button(
        label="Create",
        width=82,
        command=create_set
    )

    cancel_button = cmds.button(
        label="Cancel",
        width=82,
        command=lambda *unused: cmds.deleteUI(window)
    )

    cmds.formLayout(
        button_form,
        edit=True,
        attachForm=[
            (create_button, "left", 8),
            (cancel_button, "right", 8),
            (cancel_button, "bottom", 8),
            (create_button, "bottom", 8),
        ],
        attachPosition=[
            (create_button, "right", 2, 50),
            (cancel_button, "left", 2, 50),
        ]
    )

    cmds.setParent("..")

    cmds.showWindow(window)



# ===
# DELETE SET
# ===

def delete_current_export_set(*args):
    """Delete the currently selected Export Set."""

    set_name = get_current_export_set()

    if not set_name:
        cmds.warning("No Export Set is currently selected.")
        return

    display_name = set_name[len(SET_PREFIX_OBJ):]

    result = cmds.confirmDialog(
        title="Delete Export Set",
        message='Delete "{}"?'.format(display_name),
        button=["Delete", "Cancel"],
        defaultButton="Cancel",
        cancelButton="Cancel",
        dismissString="Cancel"
    )

    if result != "Delete":
        return

    cmds.delete(set_name)

    refresh_export_set_menu()


# ===
# RENAME SET
# ===

def rename_current_export_set(*args):
    """Rename the currently selected Export Set."""

    old_name = get_current_export_set()

    if not old_name:
        cmds.warning("No Export Set is currently selected.")
        return

    old_display_name = old_name[len(SET_PREFIX_OBJ):]

    result = cmds.promptDialog(
        title="Rename Export Set",
        message="Enter a new name:",
        text=old_display_name,
        button=["Rename", "Cancel"],
        defaultButton="Rename",
        cancelButton="Cancel",
        dismissString="Cancel"
    )

    if result != "Rename":
        return

    new_display_name = cmds.promptDialog(
        q=True,
        text=True
    ).strip()

    if not new_display_name:
        cmds.warning("Export Set name cannot be empty.")
        return

    new_name = SET_PREFIX_OBJ + new_display_name

    if new_name == old_name:
        return

    if cmds.objExists(new_name):
        cmds.warning(
            'An object named "{}" already exists.'.format(new_name)
        )
        return

    cmds.rename(
        old_name,
        new_name
    )

    refresh_export_set_menu()

    cmds.optionMenu(
        UI["exportSetOptionMenu"],
        e=True,
        value=new_display_name
    )

    export_set_changed()


# ===
# ADD SELECTED
# ===

def add_selected_to_export_set(*args):
    """Add selected transform nodes to the active Export Set."""

    set_name = get_current_export_set()

    if not set_name:
        cmds.warning("No Export Set is currently selected.")
        return

    selection = cmds.ls(
        selection=True,
        long=True,
        type="transform"
    ) or []

    if not selection:
        cmds.warning("No transforms are selected.")
        return
    valid_selection = []

    for obj in selection:
        shapes = cmds.listRelatives(
            obj,
            shapes=True,
            noIntermediate=True,
            fullPath=True,
            type="mesh"
        ) or []

        if shapes:
            valid_selection.append(obj)

    selection = valid_selection

    if not selection:
        cmds.warning("No selected transforms contain valid mesh shapes.")
        return
    cmds.sets(
        selection,
        add=set_name
    )

    refresh_object_list()


# ===
# REMOVE SELECTED
# ===

def remove_selected_from_export_set(*args):
    """Remove selected transform nodes from the active Export Set."""

    set_name = get_current_export_set()

    if not set_name:
        cmds.warning("No Export Set is currently selected.")
        return

    selection = cmds.ls(
        selection=True,
        long=True,
        type="transform"
    ) or []

    if not selection:
        cmds.warning("No transforms are selected.")
        return

    cmds.sets(
        selection,
        remove=set_name
    )

    refresh_object_list()


# ===
# REMOVE HIGHLIGHTED
# ===

def remove_highlighted_from_export_set(*args):
    """Remove highlighted objects from the active Export Set."""

    set_name = get_current_export_set()

    if not set_name:
        cmds.warning("No Export Set is currently selected.")
        return

    highlighted = cmds.textScrollList(
        UI["exportSetObjectList"],
        q=True,
        selectItem=True
    ) or []

    if not highlighted:
        cmds.warning("No objects are highlighted in the list.")
        return

    cmds.sets(
        highlighted,
        remove=set_name
    )

    refresh_object_list()


# ===
# SELECT HIGHLIGHTED
# ===

def select_highlighted_objects(*args):
    """Select the objects currently highlighted in the Export Set list."""

    highlighted = cmds.textScrollList(
        UI["exportSetObjectList"],
        q=True,
        selectItem=True
    ) or []

    if not highlighted:
        cmds.warning("No objects are highlighted in the list.")
        return

    valid_objects = [
        obj for obj in highlighted
        if cmds.objExists(obj)
    ]

    if not valid_objects:
        cmds.warning(
            "None of the highlighted objects exist in the scene."
        )
        return

    cmds.select(
        valid_objects,
        replace=True
    )



# ===
# EXPORT ORDER
# ===

def export_order_changed(*args):
    """Update the active Export Order mode."""

    export_settings["export_order"] = cmds.optionMenu(
        UI["exportOrderOptionMenu"],
        q=True,
        select=True
    )

    mode_names = {
        1: "Default Set Order",
        2: "Alphabetical - Short Names",
        3: "Alphabetical - Long Names",
    }

    print(
        "Export Order: {}".format(
            mode_names.get(
                export_settings["export_order"],
                "Unknown Mode"
            )
        )
    )
    save_export_settings()
    refresh_object_list()


# ===
# EXPORT DESTINATION
# ===

def browse_export_directory(*args):
    """Choose and remember the directory used for OBJ exports."""

    result = cmds.fileDialog2(
        fileMode=3,
        dialogStyle=2,
        caption="Choose OBJ Export Destination",
        startingDirectory=export_settings["destination"]
    )

    if not result:
        return

    export_settings["destination"] = result[0]

    cmds.textField(
        UI["exportDestinationField"],
        e=True,
        text=export_settings["destination"]
    )
    save_export_settings()


def get_export_directory():
    """Return the currently selected export destination."""

    return export_settings["destination"]


# ===
# OBJ EXPORT
# ===

def export_obj_sequence(*args, frame_padding=3):
    """Export the current Export Set over the current playback range."""

    export_directory = get_export_directory()
    set_name = get_current_export_set()

    if not set_name:
        cmds.warning("No Export Set is currently selected.")
        return

    if not export_directory:
        cmds.warning("No export destination has been selected.")
        return

    if not os.path.isdir(export_directory):
        cmds.warning(
            'Export destination does not exist: "{}"'.format(
                export_directory
            )
        )
        return

    # --------------------------------------------------------
    # Get the Export Set contents.
    #
    # This is deliberately based on the Export Set itself,
    # NOT on the user's current Maya selection or the
    # highlighted items in the UI list.
    # --------------------------------------------------------


    members = cmds.sets(set_name, q=True) or []

    members = [
        obj for obj in members
        if cmds.objExists(obj)
        and cmds.nodeType(obj) == "transform"
    ]

    # Apply the selected Export Order.
    members = sort_export_members(members)

    if not members:
        cmds.warning(
            "The current Export Set contains no valid transforms."
        )
        return
    

    # --------------------------------------------------------
    # Frame padding
    # --------------------------------------------------------

    try:
        frame_padding = int(frame_padding)
    except (TypeError, ValueError):
        frame_padding = 3

    if frame_padding < 1:
        frame_padding = 1

    # --------------------------------------------------------
    # Current playback range
    # --------------------------------------------------------

    start_frame = int(
        cmds.playbackOptions(
            q=True,
            min=True
        )
    )

    end_frame = int(
        cmds.playbackOptions(
            q=True,
            max=True
        )
    )

    if end_frame < start_frame:
        cmds.warning(
            "The current playback range is invalid."
        )
        return
    
    expIncrement = cmds.intFieldGrp(
        UI["incField"],
        q=True,
        value1=True
    )
    expIncrement = max(1, min(1000, expIncrement))
    
    #total_frames = end_frame - start_frame + 1
    total_frames = ((end_frame - start_frame) // expIncrement) + 1
    
    # --------------------------------------------------------
    # Confirm export
    # --------------------------------------------------------

    result = cmds.confirmDialog(
        title="Confirm OBJ Sequence Export",
        message=(
            "Export Location:\n{}\n\n"
            "Frame Range:\n"
            "Every {} frame(s) between frame {} and {} ({} total).\n\n"
            "Proceed with export?"
        ).format(
            export_directory,
            expIncrement,
            start_frame,
            end_frame,
            total_frames
        ),
        button=["Export", "Cancel"],
        defaultButton="Export",
        cancelButton="Cancel",
        dismissString="Cancel"
    )

    if result != "Export":
        return

    # --------------------------------------------------------
    # OBJ export options
    # --------------------------------------------------------

    groups_enabled = cmds.checkBox(
        UI["groupsExportOption"],
        q=True,
        value=True
    )

    point_groups_enabled = cmds.checkBox(
        UI["pointGroupsExportOption"],
        q=True,
        value=True
    )

    mtl_enabled = cmds.checkBox(
        UI["materialsExportOption"],
        q=True,
        value=True
    )

    smoothing_enabled = cmds.checkBox(
        UI["smoothingExportOption"],
        q=True,
        value=True
    )

    normals_enabled = cmds.checkBox(
        UI["normalsExportOption"],
        q=True,
        value=True
    )

    # Combine is intentionally read but not used yet.
    combine_enabled = cmds.checkBox(
        UI["combineExportOption"],
        q=True,
        value=True,
    )
    
    disRefresh_enabled = cmds.checkBox(
        UI["disableRefreshDuringExportOption"],
        q=True,
        value=True
    )



    export_options = (
        "groups={};"
        "ptgroups={};"
        "materials={};"
        "smoothing={};"
        "normals={}"
    ).format(
        1 if groups_enabled else 0,
        1 if point_groups_enabled else 0,
        1 if mtl_enabled else 0,
        1 if smoothing_enabled else 0,
        1 if normals_enabled else 0
    )

    # --------------------------------------------------------
    # Remember Maya's current state
    # --------------------------------------------------------

    set_display_name = set_name[len(SET_PREFIX_OBJ):]

    original_frame = cmds.currentTime(
        q=True
    )

    original_selection = cmds.ls(
        selection=True,
        long=True
    ) or []

    cancelled = False

    # --------------------------------------------------------
    # Export
    # --------------------------------------------------------

    try:
        start_time = time.time()

        cmds.progressWindow(
            title="Exporting OBJ Sequence",
            progress=0,
            maxValue=total_frames,
            status="Starting export...",
            isInterruptable=True
        )
                
        if disRefresh_enabled: 
            cmds.refresh(suspend=True)
            print("Disabling viewport refresh.")

        for frame_index, frame in enumerate(
            range(start_frame, end_frame + 1, expIncrement),
            start=1
        ):

            if cmds.progressWindow(
                q=True,
                isCancelled=True
            ):
                cancelled = True
                break

            cmds.currentTime(
                frame,
                edit=True
            )

            frame_string = str(frame).zfill(
                frame_padding
            )

            file_name = "{}_{}.obj".format(
                set_display_name,
                frame_string
            )

            file_path = os.path.join(
                export_directory,
                file_name
            )

            cmds.progressWindow(
                e=True,
                progress=frame_index - 1,
                status="Exporting frame {} of {}...".format(
                    frame,
                    end_frame
                )
            )

            # Select the complete contents of the Export Set.
            # This selection is created internally for export
            # and does not depend on the user's highlighted items.
            cmds.select(
                members,
                replace=True
            )

            cmds.file(
                file_path,
                force=True,
                options=export_options,
                type="OBJexport",
                exportSelected=True
            )

            cmds.progressWindow(
                e=True,
                progress=frame_index,
                status="Exported frame {} of {}.".format(
                    frame,
                    end_frame
                )
            )

        if cancelled:
            elapsed_time = time.time() - start_time
            cmds.warning(
                ("OBJ sequence export cancelled after {:.2f} seconds.".format(elapsed_time))
            )
        else:
            elapsed_time = time.time() - start_time
            print("OBJ export completed in {:.2f} seconds.".format(elapsed_time))
            cmds.progressWindow(
                e=True,
                progress=total_frames,
                status=("Export complete in {:.2f} seconds.".format(elapsed_time))
            )

    except Exception as exc:
        cmds.warning(
            "OBJ sequence export failed: {}".format(exc)
        )

    finally:

        try:
            cmds.progressWindow(
                endProgress=True
            )
        except Exception:
            pass

        cmds.currentTime(
            original_frame,
            edit=True
        )

        valid_selection = [
            obj
            for obj in original_selection
            if cmds.objExists(obj)
        ]

        if valid_selection:
            cmds.select(
                valid_selection,
                replace=True
            )
        else:
            cmds.select(
                clear=True
            )

        cmds.refresh(suspend=False)
        cmds.refresh(force=True)


# ===
# BUTTON STATES
# ===

def update_button_states(*args):
    """Enable or disable controls based on the current Export Set."""

    has_set = bool(
        get_current_export_set()
    )
    
    cmds.iconTextButton(
        UI["renameExportSetButton"],
        e=True,
        enable=has_set
    )

    cmds.iconTextButton(
        UI["deleteExportSetButton"],
        e=True,
        enable=has_set
    )

    # Enable or disable the main Export Set controls.
    for layout_key in (
        "exportSetBottomRow",
        "exportOptionsRow",
        "incRow",
        "exportOrderRow",
        "exportDestinationRow",
    ):
        cmds.layout(
            UI[layout_key],
            e=True,
            enable=has_set
        )

    cmds.textScrollList(
        UI["exportSetObjectList"],
        e=True,
        enable=has_set
    )



def save_export_settings(*args):
    """Save the current export settings to the persistent dictionary."""

    export_settings["groups"] = cmds.checkBox(
        UI["groupsExportOption"], q=True, value=True
    )
    export_settings["point_groups"] = cmds.checkBox(
        UI["pointGroupsExportOption"], q=True, value=True
    )
    export_settings["materials"] = cmds.checkBox(
        UI["materialsExportOption"], q=True, value=True
    )
    export_settings["smoothing"] = cmds.checkBox(
        UI["smoothingExportOption"], q=True, value=True
    )
    export_settings["normals"] = cmds.checkBox(
        UI["normalsExportOption"], q=True, value=True
    )
    export_settings["combine"] = cmds.checkBox(
        UI["combineExportOption"], q=True, value=True
    )
    export_settings["increment"] = cmds.intFieldGrp(
        UI["incField"], q=True, value1=True
    )
    export_settings["export_order"] = cmds.optionMenu(
        UI["exportOrderOptionMenu"], q=True, select=True
    )
    set_name = get_current_export_set()

    if not set_name:
        return

    OBJ_VerifyAndCreateSetAttrs(set_name)

    attributes = {
        "groups": "OBJ_groups",
        "point_groups": "OBJ_pointGroups",
        "materials": "OBJ_materials",
        "smoothing": "OBJ_smoothing",
        "normals": "OBJ_normals",
        "combine": "OBJ_combine",
        "increment": "OBJ_increment",
        "export_order": "OBJ_exportOrder",
        "destination": "OBJ_destination",
    }

    for setting, attr_name in attributes.items():
        attr_path = "{}.{}".format(set_name, attr_name)
        value = export_settings[setting]

        if setting == "destination":
            cmds.setAttr(attr_path, value, type="string")
        else:
            cmds.setAttr(attr_path, value)


# ===
# BUILD WINDOW
# ===

def show_obj_sequence_export_tool():
    """Create and display the OBJ Sequence Export window."""

    if cmds.window(
        WINDOW_NAME,
        exists=True
    ):
        cmds.deleteUI(
            WINDOW_NAME,
            window=True
        )
    
    # Close the Create New Export Set dialog if it is open.
    create_set_window_name = "newExportSetDialog"

    if cmds.window(create_set_window_name, exists=True):
        cmds.deleteUI(create_set_window_name)

    # Close the existing main window if it is open.
    if cmds.window(WINDOW_NAME, exists=True):
        cmds.deleteUI(WINDOW_NAME, window=True)

    exportWindow = cmds.window(
        WINDOW_NAME,
        title="OBJ Sequence Export",
        sizeable=True,
        widthHeight=(520, 500)
    )

    exportMainFormLayout = cmds.formLayout(
        "exportMainFormLayout",
        parent=exportWindow
    )

    # ====
    # TOP ROW
    # ====

    exportSetTopRow = cmds.formLayout(
        "exportSetTopRow",
        parent=exportMainFormLayout,
        height=24
    )
    
    exportSetLabel = cmds.text(
        "exportSetLabel",
        parent=exportSetTopRow,
        label = (SET_PREFIX_OBJ),
        height=20,
    )
    
    exportSetOptionMenu = cmds.optionMenu(
        "exportSetOptionMenu",
        parent=exportSetTopRow,
        annotation="Select the Export Set to manage.",
        changeCommand=export_set_changed
    )

    newExportSetButton = cmds.iconTextButton(
        "newExportSetButton",
        parent=exportSetTopRow,
        #style="iconOnly",
        image="addClip.png",
        annotation="Create a new Export Set.",
        command=create_new_export_set
    )

    deleteExportSetButton = cmds.iconTextButton(
        "deleteExportSetButton",
        parent=exportSetTopRow,
        #style="iconOnly",
        image="delete.png",
        annotation="Delete the currently selected Export Set.",
        command=delete_current_export_set
    )

    refreshExportSetButton = cmds.iconTextButton(
        "refreshExportSetButton",
        parent=exportSetTopRow,
        #style="iconOnly",
        image="refresh.png",
        annotation="Refresh the Export Set list from the current scene.",
        command=lambda *args: (print("Export refreshed."), refresh_export_set_menu())
    )

    renameExportSetButton = cmds.iconTextButton(
        "renameExportSetButton",
        parent=exportSetTopRow,
        image="pencilCursor.png",
        height=24,
        width=24,
        annotation="Rename the currently selected Export Set.",
        command=rename_current_export_set
    )

    # ====
    # OBJECT LIST
    # ====

    exportSetObjectList = cmds.textScrollList(
        "exportSetObjectList",
        parent=exportMainFormLayout,
        allowMultiSelection=True,
        doubleClickCommand=select_highlighted_objects,
        annotation="Objects currently contained in the active Export Set."
    )
    
    # ====
    # OBJECT LIST CONTEXT MENU
    # ====

    objectListPopupMenu = cmds.popupMenu(
        parent=exportSetObjectList,
        button=3
    )

    cmds.menuItem(
        label="Add Selected Meshes",
        parent=objectListPopupMenu,
        command=add_selected_to_export_set
    )

    cmds.menuItem(
        label="Remove Selected Meshes",
        parent=objectListPopupMenu,
        command=remove_selected_from_export_set
    )

    cmds.menuItem(
        label="Select Highlighted Meshes",
        parent=objectListPopupMenu,
        command=select_highlighted_objects
    )

    cmds.menuItem(
        divider=True,
        parent=objectListPopupMenu
    )

    cmds.menuItem(
        label="Remove Highlighted Meshes",
        parent=objectListPopupMenu,
        command=remove_highlighted_from_export_set
    )

    cmds.menuItem(
        label="Highlight All",
        parent=objectListPopupMenu,
        command=highlight_all_objects
    )

    cmds.menuItem(
        label="Clear Hilighting",
        parent=objectListPopupMenu,
        command=clear_hilighting
    )


    # ====
    # OBJECT LIST BUTTON ROW
    # ====

    exportSetBottomRow = cmds.formLayout(
        "exportSetBottomRow",
        parent=exportMainFormLayout,
        height=24,
        vis=0,
    )

    addSelectedButton = cmds.button(
        "addSelectedButton",
        parent=exportSetBottomRow,
        label="+ Selected",
        annotation="Add selected transform nodes to the Export Set.",
        command=add_selected_to_export_set,
        width=55
    )

    removeSelectedButton = cmds.button(
        "removeSelectedButton",
        parent=exportSetBottomRow,
        label="- Selected",
        annotation="Remove selected transform nodes from the Export Set.",
        command=remove_selected_from_export_set,
        width=55
    )

    removeHighlightedButton = cmds.button(
        "removeHighlightedButton",
        parent=exportSetBottomRow,
        label="- Highlighted",
        annotation="Remove highlighted objects from the Export Set.",
        command=remove_highlighted_from_export_set
    )

    selectHighlightedButton = cmds.button(
        "selectHighlightedButton",
        parent=exportSetBottomRow,
        label="Select Highlighted",
        annotation="Select highlighted objects in the Maya scene.",
        command=select_highlighted_objects
    )

    # ====
    # EXPORT OPTIONS
    # ====

    exportOptionsRow = cmds.formLayout(
        "exportOptionsRow",
        parent=exportMainFormLayout,
        height=32
    )

    exportOptionsLabel = cmds.text(
        "exportOptionsLabel",
        parent=exportOptionsRow,
        label="",
        align="left"
    )

    exportOptionsColumn = cmds.columnLayout(
        parent=exportOptionsRow,
        adjustableColumn=True
    )

    objExportOptions = cmds.rowColumnLayout(
        "objExportOptions",
        parent=exportOptionsColumn,
        numberOfColumns=3,
        columnWidth=[(1, 105), (2, 105), (3, 105)]
    )

    groupsExportOption = cmds.checkBox(
        "groupsExportOption",
        label="Groups",
        annotation="Exports intividual transforms, attempting to group them. If off, all meshes will be combined.",
        value=export_settings["groups"],
        changeCommand=save_export_settings
    )

    pointGroupsExportOption = cmds.checkBox(
        "pointGroupsExportOption",
        label="Point Groups",
        value=export_settings["point_groups"],
        changeCommand=save_export_settings
    )

    materialsExportOption = cmds.checkBox(
        "materialsExportOption",
        label="Materials",
        value=export_settings["materials"],
        changeCommand=save_export_settings
    )

    smoothingExportOption = cmds.checkBox(
        "smoothingExportOption",
        label="Smoothing",
        value=export_settings["smoothing"],
        changeCommand=save_export_settings
    )

    normalsExportOption = cmds.checkBox(
        "normalsExportOption",
        label="Normals",
        value=export_settings["normals"],
        changeCommand=save_export_settings
    )

    combineExportOption = cmds.checkBox(
        "combineExportOption",
        label="Combine",
        value=export_settings["combine"],
        enable=False,
        vis=False,
        annotation="Not implemented yet.",
        changeCommand=save_export_settings,
    )

    cmds.setParent(
        exportOptionsRow
    )
    
    
    # ====
    # INCREMENT OPTIONS
    # ====

    incRow = cmds.rowLayout(
        "incRow",
        numberOfColumns=2,
        columnAlign1='left',
        columnAlign2=['left','left'],
        parent=exportMainFormLayout,
        height=24
    )

    def verifyIncField(value):
        value = max(1, min(1000, value))
        cmds.intFieldGrp("incField", edit=True, value1=value)
        save_export_settings()


    incField = cmds.intFieldGrp(
        "incField",
        parent=incRow,
        label="Export Every",
        extraLabel='frame(s).',
        numberOfFields=1,
        columnWidth2=[60, 180],
        columnWidth3=[60, 28, 40],
        columnAlign2=['right', 'left'],
        annotation="Export every X frames",
        value1=export_settings["increment"],
        changeCommand=verifyIncField
    )


    disableRefreshDuringExportOption = cmds.checkBox(
        "hideDuringExportOption",
        parent=incRow,
        label="Disable Refresh During Export",
        annotation="Display viewport refresh during export",
        value=True
    )

    
    # ====
    # EXPORT ORDER
    # ====

    exportOrderRow = cmds.formLayout(
        "exportOrderRow",
        parent=exportMainFormLayout,
    )

    exportOrderLabel = cmds.text(
        "exportOrderLabel",
        parent=exportOrderRow,
        label="Export Order",
        #height=20,
        align="left"
    )

    exportOrderOptionMenu = cmds.optionMenu(
        "exportOrderOptionMenu",
        parent=exportOrderRow,
        annotation="Choose the order in which objects are selected for export.",
        changeCommand=export_order_changed
    )

    cmds.menuItem(
        label="Default Set Order",
        parent=exportOrderOptionMenu
    )

    cmds.menuItem(
        label="Alphabetical - Short Names",
        parent=exportOrderOptionMenu
    )
    
    cmds.menuItem(
        label="Alphabetical - Long Names",
        parent=exportOrderOptionMenu
    )
    
    cmds.optionMenu(
        exportOrderOptionMenu,
        e=True,
        select=export_settings["export_order"]
    )



    # ====
    # EXPORT DESTINATION ROW
    # ====

    exportDestinationRow = cmds.formLayout(
        "exportDestinationRow",
        parent=exportMainFormLayout,
        height=38
    )

    exportDestinationField = cmds.textField(
        "exportDestinationField",
        parent=exportDestinationRow,
        editable=False,
        text=export_settings["destination"],
        height=24,
        annotation="The folder where the OBJ sequence will be exported."
    )

    browseExportDirectoryButton = cmds.iconTextButton(
        "browseExportDirectoryButton",
        parent=exportDestinationRow,
        image="folder-open.png",
        annotation="Choose the OBJ export destination folder.",
        command=browse_export_directory
    )

    exportButton = cmds.button(
        "exportButton",
        parent=exportDestinationRow,
        label="Export",
        width=70,
        height=24,
        annotation="Export the selected Export Set as an OBJ sequence.",
        command=export_obj_sequence
    )

    # ====
    # STORE ACTUAL MAYA UI NAMES
    # ====

    UI["exportWindow"] = exportWindow
    UI["exportMainFormLayout"] = exportMainFormLayout
    UI["exportSetTopRow"] = exportSetTopRow
    UI["exportSetBottomRow"] = exportSetBottomRow
    UI["exportOptionsRow"] = exportOptionsRow
    UI["exportDestinationRow"] = exportDestinationRow

    UI["exportSetLabel"] = exportSetLabel
    UI["exportSetOptionMenu"] = exportSetOptionMenu
    UI["newExportSetButton"] = newExportSetButton
    UI["deleteExportSetButton"] = deleteExportSetButton
    UI["refreshExportSetButton"] = refreshExportSetButton
    UI["renameExportSetButton"] = renameExportSetButton

    UI["incRow"] = incRow

    UI["exportSetObjectList"] = exportSetObjectList

    UI["addSelectedButton"] = addSelectedButton
    UI["removeSelectedButton"] = removeSelectedButton
    UI["removeHighlightedButton"] = removeHighlightedButton
    UI["selectHighlightedButton"] = selectHighlightedButton

    UI["exportOrderRow"] = exportOrderRow
    UI["exportOrderLabel"] = exportOrderLabel
    UI["exportOrderOptionMenu"] = exportOrderOptionMenu

    UI["exportOptionsLabel"] = exportOptionsLabel
    UI["objExportOptions"] = objExportOptions
    UI["groupsExportOption"] = groupsExportOption
    UI["pointGroupsExportOption"] = pointGroupsExportOption
    UI["materialsExportOption"] = materialsExportOption
    UI["smoothingExportOption"] = smoothingExportOption
    UI["normalsExportOption"] = normalsExportOption
    UI["combineExportOption"] = combineExportOption

    UI["incField"] = incField
    UI["disableRefreshDuringExportOption"] = disableRefreshDuringExportOption

    UI["exportDestinationField"] = exportDestinationField
    UI["browseExportDirectoryButton"] = browseExportDirectoryButton
    UI["exportButton"] = exportButton

    # ====
    # TOP ROW LAYOUT
    #
    # The Export Set dropdown is the expanding element.
    # All buttons have fixed widths.
    # ====

    cmds.formLayout(
        exportSetTopRow,
        e=True,
        attachForm=[
            (exportSetLabel, "left", 8),
            (exportSetOptionMenu, "left", 8),
            
            (exportSetLabel, "top", 2),    
            (exportSetOptionMenu, "top", 2),
            (newExportSetButton, "top", 0),
            (deleteExportSetButton, "top", 0),
            (refreshExportSetButton, "top", 0),
            (renameExportSetButton, "top", -1),
            
            (renameExportSetButton, "right", 8)
        ],
        attachControl=[
            (exportSetOptionMenu, "left", 2, exportSetLabel),
            (exportSetOptionMenu, "right", 0, newExportSetButton),
            (newExportSetButton, "right", 0, deleteExportSetButton),
            (deleteExportSetButton, "right", 0, refreshExportSetButton),
            (refreshExportSetButton, "right", 0, renameExportSetButton),
        ]
    )

    # ====
    # OBJECT LIST BUTTON ROW
    #
    # Small gaps are deliberately left between buttons.
    # ====

    cmds.formLayout(
        exportSetBottomRow,
        e=True,
        attachForm=[
            (addSelectedButton, "top", 0),
            (addSelectedButton, "bottom", 0),

            (removeSelectedButton, "top", 0),
            (removeSelectedButton, "bottom", 0),

            (removeHighlightedButton, "top", 0),
            (removeHighlightedButton, "bottom", 0),

            (selectHighlightedButton, "top", 0),
            (selectHighlightedButton, "bottom", 0)
        ],
        attachPosition=[
            (addSelectedButton, "left", 0, 0),
            (addSelectedButton, "right", 2, 20),

            (removeSelectedButton, "left", 2, 20),
            (removeSelectedButton, "right", 4, 40),

            (removeHighlightedButton, "left", 4, 40),
            (removeHighlightedButton, "right", 2, 66),

            (selectHighlightedButton, "left", 2, 66),
            (selectHighlightedButton, "right", 0, 100)
        ]
    )

    # ====
    # EXPORT OPTIONS ROW
    #
    # The checkbox group expands to use the available width.
    # ====

    cmds.formLayout(
        exportOptionsRow,
        e=True,
        attachForm=[
            (exportOptionsLabel, "left", 0),
            (exportOptionsLabel, "top", 4),
            (exportOptionsColumn, "top", 0),
            (exportOptionsColumn, "right", 0)
        ],
        attachControl=[
            (exportOptionsColumn, "left", 8, exportOptionsLabel)
        ]
    )

    # ====
    # DESTINATION ROW
    #
    # The destination field is the expanding element.
    # ====

    cmds.formLayout(
        exportDestinationRow,
        e=True,
        attachForm=[
            (exportDestinationField, "left", 0),
            (exportDestinationField, "top", 4),

            (browseExportDirectoryButton, "top", 4),

            (exportButton, "top", 4),
            (exportButton, "right", 0)
        ],
        attachControl=[
            (exportDestinationField, "right", 4, browseExportDirectoryButton),
            (browseExportDirectoryButton, "right", 4, exportButton)
        ]
    )

    # ====
    # EXPORT ORDER ROW
    # ====

    cmds.formLayout(
        exportOrderRow,
        e=True,
        attachForm=[
            (exportOrderLabel, "left", 0),
            (exportOrderLabel, "top", 5),
            (exportOrderOptionMenu, "top", 2),
            (exportOrderOptionMenu, "right", 0)
        ],
        attachControl=[
            (exportOrderOptionMenu, "left", 8, exportOrderLabel)
        ]
    )

    # ====
    # MAIN FORM
    #
    # Top row stays at top.
    # Destination row stays at bottom.
    # Object-list controls sit immediately above destination.
    # Export options sit between object-list controls and
    # destination.
    # Object list expands between the top and bottom sections.
    # ====

    cmds.formLayout(
        exportMainFormLayout,
        e=True,
        attachForm=[
            (exportSetTopRow, "top", 5),
            (exportSetTopRow, "left", 5),
            (exportSetTopRow, "right", 5),

            (exportSetObjectList, "left", 8),
            (exportSetObjectList, "right", 8),

            (exportSetBottomRow, "left", 8),
            (exportSetBottomRow, "right", 8),

            (exportOptionsRow, "left", 8),
            (exportOptionsRow, "right", 8),
            
            (incRow, "left", 8),
            (incRow, "right", 8),
            
            (exportOrderRow, "left", 8),
            (exportOrderRow, "right", 8),
            
            (exportDestinationRow, "left", 8),
            (exportDestinationRow, "right", 8),
            (exportDestinationRow, "bottom", 8)
        ],
        attachControl=[
            (exportSetObjectList, "top", 5, exportSetTopRow),
            (exportSetObjectList, "bottom", 5, exportSetBottomRow),

            (exportSetBottomRow, "bottom", 5, exportOptionsRow),

            (exportOptionsRow, "bottom", 5, incRow),
            
            (incRow, "bottom", 5, exportOrderRow),

            (exportOrderRow, "bottom", 5, exportDestinationRow)

        ]
    )

    refresh_export_set_menu()
    update_button_states()

    cmds.showWindow(exportWindow)



# ===
# LAUNCH
# ===

# show_obj_sequence_export_tool()

