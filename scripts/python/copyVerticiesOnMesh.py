import maya.cmds as cmds

def copy_vertex_positions(source_mesh, target_mesh):
    # Get the vertex positions from the source mesh
    source_vertices = cmds.ls(source_mesh + ".vtx[*]", fl=True)
    vertex_positions = [cmds.pointPosition(vtx, w=True) for vtx in source_vertices]

    # Apply the vertex positions to the target mesh
    target_vertices = cmds.ls(target_mesh + ".vtx[*]", fl=True)
    for vtx, position in zip(target_vertices, vertex_positions):
        cmds.xform(vtx, t=position, ws=True)

def copy_mesh_positions():
    # Check if exactly two objects are selected
    selected_objects = cmds.ls(selection=True)
    if len(selected_objects) == 2:
        source_transform = selected_objects[0]
        target_transform = selected_objects[1]

        # Check if the selected objects are transforms or meshes
        if cmds.objectType(source_transform) in ["transform", "mesh"] and cmds.objectType(target_transform) in ["transform", "mesh"]:
            # Get the shape nodes of the source and target transforms
            source_mesh = cmds.listRelatives(source_transform, shapes=True, type="mesh")
            if not source_mesh:
                source_mesh = [source_transform]

            target_mesh = cmds.listRelatives(target_transform, shapes=True, type="mesh")
            if not target_mesh:
                target_mesh = [target_transform]

            copy_vertex_positions(source_mesh[0], target_mesh[0])  # Assuming one shape per transform
            print("Vertex positions copied successfully.")
        else:
            print("Please select two mesh or transform objects.")
    else:
        print("Please select exactly two objects.")
        


def copy_selected_vertex_positions(source_mesh, target_mesh):
    # Get selected vertices from the source mesh
    selected_vertices = cmds.ls(selection=True, flatten=True)[:-1]
    if not selected_vertices:
        print("Please select vertices on the source mesh.")
        return

    # Get the vertex positions from the selected vertices on the source mesh
    vertex_positions = [cmds.pointPosition(vtx, w=True) for vtx in selected_vertices]
    
    selected_indices = [int(vtx.split("[")[1].split("]")[0]) for vtx in selected_vertices]
    target_vertices = [target_mesh + ".vtx[{}]".format(idx) for idx in selected_indices]

    for vtx, position in zip(target_vertices, vertex_positions):
        cmds.xform(vtx, t=position, ws=True)

    print("Vertex positions copied successfully.")


def copy_mesh_vertex_positions():
    # Check if exactly two objects are selected
    selected_objects = cmds.ls(selection=True)
    source_mesh = selected_objects[0]
    target_mesh = selected_objects[len(selected_objects) - 1]

    copy_selected_vertex_positions(source_mesh, target_mesh)
    
    

def move_shape_node(source_transform, target_transform):
    # Check if the objects exist
    if not cmds.objExists(source_transform):
        print(f"Source transform '{source_transform}' not found.")
        return
    if not cmds.objExists(target_transform):
        print(f"Target transform '{target_transform}' not found.")
        return

    # Get the shape node of the source transform
    source_shape = cmds.listRelatives(source_transform, shapes=True)
    if not source_shape:
        print(f"No shape node found for the source transform '{source_transform}'.")
        return

    # Reparent the shape node to the target transform
    cmds.parent(source_shape, target_transform, shape=True, add=True, s=True)

    print(f"Shape node moved from '{source_transform}' to '{target_transform}' successfully.")

def change_shape_parent():
    # Check if exactly two objects are selected
    selected_objects = cmds.ls(selection=True)
    if len(selected_objects) == 2:
        source_transform = selected_objects[0]
        target_transform = selected_objects[1]

        move_shape_node(source_transform, target_transform)
    else:
        print("Please select exactly two transform nodes.")

def is_skipped_attribute(attribute_name):
    words_to_exclude = ["initialShadingGroup", "instGroupObj"]  
    # Check if any of the specified words are present in the attribute name
    return any(word in attribute_name for word in words_to_exclude)

def replace_shape_node_with_empty(node_name):
    # Check if the object exists
    if not cmds.objExists(node_name):
        print(f"Object '{node_name}' not found.")
        return

    # Get the shape node of the object
    original_shape=""
    if cmds.nodeType(node_name) == "transform":
        original_shape = cmds.listRelatives(node_name, shapes=True)[0]
    elif cmds.nodeType(node_name) == "mesh":
        original_shape=node_name
    
    if not original_shape:
        print(f"No shape node found for the object '{node_name}'.")
        return

    # Create a new empty mesh shape node with the same name as the original shape node
    empty_shape = cmds.createNode("mesh", name="temp_shape_node")
    parent_transform = cmds.listRelatives(empty_shape, parent=True)[0]

    # Parent the empty shape node under the original object's transform
    original_transform = cmds.listRelatives(original_shape, parent=True)[0]
    cmds.parent(empty_shape, original_transform, shape=True, add=True)

    # Get all input connections of the source node
    input_connections = cmds.listConnections(original_shape, source=True, destination=False, plugs=True) or []

    # Get all output connections of the source node
    output_connections = cmds.listConnections(original_shape, source=False, destination=True, plugs=True) or []
    
    print (input_connections, output_connections)
    # Connect input attributes to the target node
    for input_connection in input_connections:
        connected_node = cmds.listConnections(input_connection, source=False, destination=True, plugs=True)
        print(input_connection, connected_node)
        if connected_node:
            target_connection = empty_shape + '.' + connected_node[0].split('.')[-1]
            try:
                cmds.connectAttr(input_connection, target_connection,force=True)
                cmds.disconnectAttr( input_connection,connected_node )
                print("Connected: {} -> {}".format(input_connection, target_connection))
            except:
                print("Unable to connect: {} -> {}".format(input_connection, target_connection))

    # Connect output attributes to the target node
    for output_connection in output_connections:
        if is_skipped_attribute(output_connection):
            continue
        connected_node = cmds.listConnections(output_connection, source=True, destination=False, plugs=True)
        print(input_connection, connected_node)
        target_connection = empty_shape + '.' + connected_node[0].split('.')[-1]
        try:
            cmds.connectAttr(target_connection,output_connection,force=True)
            cmds.disconnectAttr( connected_node, output_connection )
            print("Connected: {} -> {}".format(output_connection, target_connection))
        except:
            print("Unable to connect: {} -> {}".format(output_connection, target_connection))


    # Delete the original shape node
    cmds.delete(original_shape)
    cmds.rename(empty_shape, original_shape)
    cmds.delete(parent_transform)
    print(f"Shape node of '{node_name}' replaced with an empty mesh shape node successfully.")


def cleanUpShapeNode():
    # Example usage: Replace the shape node of the selected object with an empty mesh shape node
    selected_objects = cmds.ls(selection=True)
    if len(selected_objects) == 1:
        replace_shape_node_with_empty(selected_objects[0])
    else:
        print("Please select exactly one object.")

def clean_up_selected_objects():
    # Get selected objects
    selected_objects = cmds.ls(selection=True, type="transform")
    
    for transform in selected_objects:
        # Check if the transform has more than one shape node
        shape_nodes = cmds.listRelatives(transform, shapes=True) or []
        if len(shape_nodes) > 1:
            # Keep track of shape nodes with connections
            connected_shapes = set()
            
            # Check if any shape node has incoming or outgoing connections
            for shape in shape_nodes:
                incoming_connections = cmds.listConnections(shape, source=True, destination=False, plugs=True) or []
                outgoing_connections = cmds.listConnections(shape, source=False, destination=True, plugs=True) or []
                
                if incoming_connections or outgoing_connections:
                    # If connected, add it to the set of connected shapes
                    connected_shapes.add(shape)

            # Delete unconnected shape nodes, leaving only the connected ones
            unconnected_shapes = [s for s in shape_nodes if s not in connected_shapes]
            for unconnected_shape in unconnected_shapes:
                cmds.delete(unconnected_shape)
                print(f"Removed unconnected shape node '{unconnected_shape}' from transform '{transform}'.")

