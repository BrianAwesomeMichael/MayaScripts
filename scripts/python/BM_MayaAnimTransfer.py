import maya.cmds as cmds
import json
import tempfile
import os

# --------------------------------------------
# Utility Functions
# --------------------------------------------
def is_user_attribute(attr, obj):
    default_attrs = cmds.listAttr(obj, default=True)
    return attr not in default_attrs

def safe_get_attr(attr_full):
    if not cmds.objExists(attr_full):
        return None
    try:
        return cmds.getAttr(attr_full)
    except:
        return None

def get_anim_curve_data(attr_full):
    connections = cmds.listConnections(attr_full, source=True, destination=False)
    if connections:
        for conn in connections:
            if cmds.nodeType(conn) in ['animCurveTL', 'animCurveTA', 'animCurveTU']:
                keys = []
                times = cmds.keyframe(conn, query=True, timeChange=True) or []
                values = cmds.keyframe(conn, query=True, valueChange=True) or []
                in_types = cmds.keyTangent(conn, query=True, inTangentType=True) or []
                out_types = cmds.keyTangent(conn, query=True, outTangentType=True) or []
                in_angles = cmds.keyTangent(conn, query=True, inAngle=True) or []
                out_angles = cmds.keyTangent(conn, query=True, outAngle=True) or []
                in_weights = cmds.keyTangent(conn, query=True, inWeight=True) or []
                out_weights = cmds.keyTangent(conn, query=True, outWeight=True) or []
                locks = cmds.keyTangent(conn, query=True, lock=True) or []

                for i in range(len(times)):
                    keys.append({
                        'time': times[i],
                        'value': values[i],
                        'inTangentType': in_types[i],
                        'outTangentType': out_types[i],
                        'inAngle': in_angles[i],
                        'outAngle': out_angles[i],
                        'inWeight': in_weights[i],
                        'outWeight': out_weights[i],
                        'lock': locks[i]
                    })

                is_weighted = cmds.getAttr(f"{conn}.weightedTangents")
                return {
                    'type': cmds.nodeType(conn),
                    'keys': keys,
                    'weightedTangents': is_weighted
                }
    return None

def create_anim_curve(target_attr, anim_data):
    if not anim_data:
        return

    anim_type = anim_data.get('type', 'animCurveTL')
    keys = anim_data.get('keys', [])
    is_weighted = anim_data.get('weightedTangents', False)

    anim_curve = cmds.createNode(anim_type)

    if not keys:
        return

    # Add first keyframe
    first_key = keys[0]
    cmds.setKeyframe(anim_curve, time=first_key['time'], value=first_key['value'])
    cmds.keyTangent(anim_curve, edit=True, weightedTangents=is_weighted)
    cmds.keyTangent(anim_curve, edit=True, time=(first_key['time'], first_key['time']),
                    inTangentType=first_key['inTangentType'],
                    outTangentType=first_key['outTangentType'],
                    inAngle=first_key['inAngle'], outAngle=first_key['outAngle'],
                    inWeight=first_key['inWeight'], outWeight=first_key['outWeight'],
                    lock=first_key['lock'])

    # Add remaining keyframes
    for key in keys[1:]:
        time = key['time']
        value = key['value']
        cmds.setKeyframe(anim_curve, time=time, value=value)
        cmds.keyTangent(anim_curve, edit=True, time=(time, time),
                        inTangentType=key['inTangentType'],
                        outTangentType=key['outTangentType'],
                        inAngle=key['inAngle'], outAngle=key['outAngle'],
                        inWeight=key['inWeight'], outWeight=key['outWeight'],
                        lock=key['lock'])

    try:
        cmds.connectAttr(f"{anim_curve}.output", target_attr, force=True)
    except:
        cmds.warning(f"Could not connect {anim_curve} to {target_attr}")

# --------------------------------------------
# Data Collection
# --------------------------------------------
def get_attribute_data(obj):
    data = {}
    for attr in ['translateX', 'translateY', 'translateZ',
                 'rotateX', 'rotateY', 'rotateZ',
                 'scaleX', 'scaleY', 'scaleZ',
                 'visibility']:
        full_attr = f"{obj}.{attr}"
        if not cmds.objExists(full_attr) or cmds.getAttr(full_attr, lock=True):
            continue

        value = safe_get_attr(full_attr)
        anim = get_anim_curve_data(full_attr)
        data[attr] = {'value': value, 'animation': anim}

    user_attrs = cmds.listAttr(obj, userDefined=True) or []
    custom_data = {}
    for attr in user_attrs:
        full_attr = f"{obj}.{attr}"
        if not cmds.objExists(full_attr) or cmds.getAttr(full_attr, lock=True):
            continue

        value = safe_get_attr(full_attr)
        anim = get_anim_curve_data(full_attr)
        custom_data[attr] = {'value': value, 'animation': anim}

    if custom_data:
        data['customAttributes'] = custom_data

    return data

def collect_hierarchy_data(root_obj):
    all_objects = cmds.listRelatives(root_obj, allDescendents=True, fullPath=True) or []
    all_objects.append(root_obj)
    all_objects = list(reversed(all_objects))
    result = {}
    for obj in all_objects:
        if cmds.objectType(obj, isType='transform'):
            result[obj] = get_attribute_data(obj)
    return result

def save_to_json(data):
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, "maya_object_data.json")
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"\n✅ Data saved to: {file_path}\n")
    return file_path

# --------------------------------------------
# Save and Restore Public Interfaces
# --------------------------------------------
def Save_Animations_Json():
    selection = cmds.ls(selection=True, long=True)
    if not selection:
        cmds.warning("Please select an object.")
        return
    data = collect_hierarchy_data(selection[0])
    save_to_json(data)

def restore_in_order():
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, "maya_object_data.json")

    if not os.path.exists(file_path):
        cmds.confirmDialog(
            title="Missing File",
            message="No saved JSON data found.\nPlease run the export function first.",
            button=["OK"]
        )
        return

    selection = cmds.ls(selection=True, long=True, type='transform')
    if not selection or len(selection) != 1:
        cmds.warning("Please select the **root of the new hierarchy**.")
        return

    new_root = selection[0]
    new_hierarchy = cmds.listRelatives(new_root, allDescendents=True, fullPath=True, type='transform') or []
    new_hierarchy.append(new_root)
    new_hierarchy = list(reversed(new_hierarchy))

    with open(file_path, 'r') as f:
        data = json.load(f)

    old_paths = list(data.keys())

    if len(old_paths) != len(new_hierarchy):
        cmds.warning(f"⚠️ Object count mismatch: saved ({len(old_paths)}) vs current ({len(new_hierarchy)}). Will apply up to shortest list length.")

    total = min(len(old_paths), len(new_hierarchy))

    for i in range(total):
        old_obj = old_paths[i]
        new_obj = new_hierarchy[i]
        attr_data = data[old_obj]

        print(f"# Applied: {old_obj} → {new_obj}")

        for attr in ['translateX', 'translateY', 'translateZ',
                     'rotateX', 'rotateY', 'rotateZ',
                     'scaleX', 'scaleY', 'scaleZ',
                     'visibility']:
            if attr in attr_data:
                value = attr_data[attr].get('value')
                anim_node = attr_data[attr].get('animation')
                full_attr = f"{new_obj}.{attr}"

                if value is not None and cmds.objExists(full_attr):
                    try:
                        cmds.setAttr(full_attr, value)
                    except:
                        cmds.warning(f"Could not set {full_attr}")

                if isinstance(anim_node, dict):
                    create_anim_curve(full_attr, anim_node)
                elif isinstance(anim_node, str) and cmds.objExists(anim_node):
                    try:
                        cmds.connectAttr(f"{anim_node}.output", full_attr, force=True)
                    except:
                        cmds.warning(f"Could not connect {anim_node} to {full_attr}")

        custom_attrs = attr_data.get("customAttributes", {})
        for attr, info in custom_attrs.items():
            full_attr = f"{new_obj}.{attr}"
            value = info.get('value')
            anim_node = info.get('animation')

            if not cmds.objExists(full_attr):
                try:
                    if isinstance(value, float):
                        cmds.addAttr(new_obj, longName=attr, attributeType='double', keyable=True)
                    elif isinstance(value, int):
                        cmds.addAttr(new_obj, longName=attr, attributeType='long', keyable=True)
                    elif isinstance(value, str):
                        cmds.addAttr(new_obj, longName=attr, dataType='string')
                        cmds.setAttr(full_attr, value, type='string')
                except:
                    cmds.warning(f"Could not add attribute: {full_attr}")
                    continue

            try:
                if isinstance(value, str):
                    cmds.setAttr(full_attr, value, type='string')
                else:
                    cmds.setAttr(full_attr, value)
            except:
                cmds.warning(f"Could not set value for {full_attr}")

            if isinstance(anim_node, dict):
                create_anim_curve(full_attr, anim_node)
            elif isinstance(anim_node, str) and cmds.objExists(anim_node):
                try:
                    cmds.connectAttr(f"{anim_node}.output", full_attr, force=True)
                except:
                    cmds.warning(f"Could not connect {anim_node} to {full_attr}")

    print(f"\n✅ Applied data to {total} objects in order.")
