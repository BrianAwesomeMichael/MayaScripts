import maya.cmds as cmds
import random
import math

def randomize_animation(dummy_argument=None):
    # Get selected objects
    selected_objects = cmds.ls(selection=True)
    
    # Get offset range
    start_range = cmds.floatFieldGrp('startRange', q=True, v1=True)
    end_range = cmds.floatFieldGrp('endRange', q=True, v1=True)
    
    # Iterate through selected objects
    for obj in selected_objects:
        # Calculate offset amount for each object
        offset_amount = random.uniform(start_range, end_range)
        cmds.keyframe(obj,edit=True,relative=True,timeChange=offset_amount)

def createRandom_ui():
    if cmds.window("animationOffsetWindow", exists=True):
        cmds.deleteUI("animationOffsetWindow")
    
    cmds.window("animationOffsetWindow", title="Animation Offset Tool", widthHeight=(300, 100))
    cmds.columnLayout(adjustableColumn=True)
    cmds.floatFieldGrp('startRange', label='Start Range:', numberOfFields=1, value1=0.0)
    cmds.floatFieldGrp('endRange', label='End Range:', numberOfFields=1, value1=10.0)
    cmds.button(label="Randomize Selected", command=randomize_animation)
    cmds.showWindow("animationOffsetWindow")



def offset_animation(dummy_argument=None):
    # Get selected objects
    selected_objects = cmds.ls(selection=True)
    
    # Get offset amount
    offset_amount = cmds.floatFieldGrp('amount', q=True, v1=True)
    
    # Get easing method
    easing_index = cmds.radioButtonGrp('easingMethod', q=True, sl=True)
    
    # Get ease in and ease out checkbox states
    all_keys = cmds.checkBox('allKeysCheckbox', q=True, value=True)
    
    # Get start and end range values
    start_range = cmds.floatFieldGrp('startRange', q=True, v1=True)
    end_range = cmds.floatFieldGrp('endRange', q=True, v1=True)
    
    # Determine easing method
    easing_curve = None
    if easing_index == 1:
        easing_curve = 'easeIn'
    elif easing_index == 2:
        easing_curve = 'easeOut'
    
    
    # Iterate through selected objects
    factor=0
    curOffset=0
    curObjects=0
    for obj in selected_objects:
        curObjects += 1
        # Calculate interpolation factor based on easing method
        if easing_curve == 'easeIn':
            factor = (math.sin((curObjects / len(selected_objects)) * math.pi - (math.pi / 2)) + 1) / 2
        elif easing_curve == 'easeOut':
            factor = (math.sin((curObjects / len(selected_objects)) * math.pi + (math.pi / 2)) + 1) / 2
        else:
            factor = 1.0
        
        curOffset+=factor
        if all_keys:
            cmds.keyframe(obj,edit=True,relative=True,timeChange=offset_amount*curOffset)
        else:
            cmds.keyframe(obj,edit=True,relative=True,timeChange=offset_amount*curOffset,time=(start_range,end_range))
            
        


def toggle_key_range_on(*args):
    cmds.floatFieldGrp('startRange', edit=True, enable=True)
    cmds.floatFieldGrp('endRange', edit=True, enable=True)

def toggle_key_range_off(*args):
    cmds.floatFieldGrp('startRange', edit=True, enable=False)
    cmds.floatFieldGrp('endRange', edit=True, enable=False)

def createOffset_ui():
    if cmds.window("animationOffsetWindow", exists=True):
        cmds.deleteUI("animationOffsetWindow")
    
    cmds.window("animationOffsetWindow", title="Animation Offset Tool", widthHeight=(300, 200))
    cmds.columnLayout(adjustableColumn=True)
    
    # Offset Amount
    cmds.floatFieldGrp('amount', label='Offset Amount:', numberOfFields=1, value1=5.0)
    
    # Easing Method Radio Button Group
    cmds.radioButtonGrp('easingMethod', label='Easing Method:', labelArray3=['Ease In', 'Ease Out','None'], numberOfRadioButtons=3, select=1, width=200)
    
    # All Keys Checkbox
    cmds.checkBox('allKeysCheckbox', label='All Keys', value=True, onCommand=toggle_key_range_off, offCommand=toggle_key_range_on)
    
    # Start Range
    start_range = cmds.floatFieldGrp('startRange', label='Start Range:', numberOfFields=1, value1=0.0)
    cmds.floatFieldGrp(start_range, edit=True, enable=False)
    
    # End Range
    end_range = cmds.floatFieldGrp('endRange', label='End Range:', numberOfFields=1, value1=100.0)
    cmds.floatFieldGrp(end_range, edit=True, enable=False)
    
    # Offset Button
    cmds.button(label="Offset Selected", command=offset_animation)
    
    cmds.showWindow("animationOffsetWindow")