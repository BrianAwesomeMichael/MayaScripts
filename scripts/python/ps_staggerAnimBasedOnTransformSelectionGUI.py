#script for staggering the animation by a certain number of given frames
#Intructions:
#    1. select the transforms (NOT KEYFRAMES) that you want (their animation) staggered (spaced out) in time
#    2. run this script:
#        import ps_staggerAnimBasedOnTransformSelectionGUI
#        reload(ps_staggerAnimBasedOnTransformSelectionGUI)
#        ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimBasedOnTransformSelectionGUI()
#        
#        
#   alternative usage for the offsetting of animation:
#       import ps_staggerAnimBasedOnTransformSelectionGUI                                         
#       reload(ps_staggerAnimBasedOnTransformSelectionGUI)                                        
#       ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnOutputConnectionNode(8)
#
#
#
#
#   Things that need to be done still:
#   [ ] function that places all of the animation back to starting at the same time (removing the offsets)
#   [ ] function that isolates certain channels only (.tx or .ry etc.)
#   [ ] input field that represents the channel that should be offsetted; ignoring all other channels
#   [ ] function that correlates multiples of animCurves to their respective parent Node (which is usually a transform, but sometimes isn't)
#       [ ] this function would therefore only work on the selected anim curves
#       [ ] another aspect of this function is that the all animCurves associatoe with their 1 parentNode would be offset identially.

import maya.cmds as cmds 
import random
import sys

def ps_buttonCmdRefresh():
    import ps_staggerAnimBasedOnTransformSelectionGUI
    if sys.version_info>(3,0):
        ps_staggerAnimBasedOnTransformSelectionGUI.reload (ps_staggerAnimBasedOnTransformSelectionGUI)
    else:
        reload (ps_staggerAnimBasedOnTransformSelectionGUI)
    ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimBasedOnTransformSelectionGUI()

def ps_staggerAnimBasedOnTransformSelectionGUI():
    if cmds.window('ps_animStaggerWdw', exists=True):
        cmds.deleteUI('ps_animStaggerWdw', window=True)
    cmds.window( 'ps_animStaggerWdw', title="Time Anim Stagger GUI", mb=True, iconName='Short Name', widthHeight=(200, 55) )
    cmds.menu( label='Selection Handling' )
    cmds.menuItem( label='Randomize Current Selection', c='ps_staggerAnimBasedOnTransformSelectionGUI.ps_randomizeCurrentSelection()')
    sel = cmds.ls( sl=True )
    cmds.scrollLayout('scrlLyt', horizontalScrollBarThickness=40, verticalScrollBarThickness=40, width=280)
    cmds.columnLayout('ps_colLyt', adjustableColumn=True, width=280)
    cmds.text( label='1. Select Transforms\n2. Choose Offset Value', width=280)
    cmds.button('refreshBtn', label='REFRESH', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_buttonCmdRefresh()' )
    cmds.text( label='\nOffset Values Positive', width=280)
    cmds.button('highestBtn', label='+30', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(30)' )
    cmds.button('higherBtn', label='+10', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(10)' )
    cmds.button('highBtn', label='+01', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(1)' )
    cmds.text( label='Offset Values Negative', width=280)
    cmds.button('lowBtn', label='-01', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(-1)' )
    cmds.button('lowerBtn', label='-10', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(-10)' )
    cmds.button('lowestBtn', label='-30', command='ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnTransformSelection(-30)' )
    if (len(sel)) > 0:
        print ("//\n// Ready to Stagger Animation\n//")
    else:
        print ('Nothing Selected')
        cmds.headsUpMessage( 'Select Transforms to Stagger', time=5.0,verticalOffset=20 )
        cmds.text( label='Nothing is Selected', width=280)
        cmds.text( label='Select Transforms to Stagger', width=280)
    cmds.showWindow( 'ps_animStaggerWdw' )
    #only the window width is really important to me to be sized each time.  So I commented "Height" out
    cmds.window('ps_animStaggerWdw', edit=True, widthHeight=(320, 400))
    #cmds.window('ps_animStaggerWdw', edit=True, width=(320))

def ps_staggerAnimationBasedOnTransformSelection(offsetIntValue):
    sel = cmds.ls(sl=1)#list the tranforms you have selected
    cmds.selectKey(clear=1);#deselect all keyframes
    #for each in sel:
    #for i in range(1, len(sel)):
    #(<INIT>,<LIMIT>,<STEP>)
    for i in range((len(sel)-1),0,-1):
        animCrvs = cmds.listConnections( sel[i], type="animCurveTL" )#find the animCurve nodes
        if (cmds.listConnections( sel[i], type="animCurveTA" )) != None:
            animCrvs += cmds.listConnections( sel[i], type="animCurveTA" )#find the animCurve nodes
        if (cmds.listConnections( sel[i], type="animCurveTU" )) != None:
            animCrvs += cmds.listConnections( sel[i], type="animCurveTU" )#find the animCurve nodes
        if (cmds.listConnections( sel[i], type="animCurveTT" )) != None:
            animCrvs += cmds.listConnections( sel[i], type="animCurveTT" )#find the animCurve nodes
        for eachCrv in animCrvs:
            timeChg = cmds.keyframe(eachCrv, query=True, timeChange=True )#get their time-values 
            for eachTC in timeChg:  
                cmds.selectKey( eachCrv, add=1,  k=1, t=(eachTC,eachTC));#select them all based on their keyframe times  
        selectedKeys = cmds.keyframe(query=1, selected=1)#pump the keyframes into an array 
        #sortedKeys = sorted(selectedKeys)#sort the keyframes time values (shortest-longest)
        selectedKeys.sort()#sort the keyframes time values (shortest-longest)
        firstKey = selectedKeys[0]#get the smallest time value in the array
        offset = offsetIntValue#grab the offset value defined by the user, see above in the def
        selCurves = cmds.keyframe(query=1, name=1, sl=1)#pump the curves themselves into an array
        newOffset = offsetIntValue
        for curve in selCurves: 
            keyTimes = cmds.keyframe(curve, sl=1, q=1, tc=1)#get each curves timeChange value
            for time in keyTimes:
                cmds.keyframe(curve, e=1, iub=1, r=1, option="over", tc=newOffset, t=(time,time) )#offset their values by the amount of offsetIntValue   
    
       

def ps_randomizeCurrentSelection():
    sel = cmds.ls(sl=True)
    random.shuffle(sel)
    cmds.select(sel, r=True)


def ps_staggerAnimationBasedOnOutputConnectionNode(offsetIntValue):      
    print (offsetIntValue)


"""
There is an Evernote dedicated to helping with this:
    Evernote > 
                Maya > 
                        Maya :: pyMel > 
                                        convert selection :: graph-editor-keyframes -> animCurve-nodes

import ps_staggerAnimBasedOnTransformSelectionGUI                                         
reload(ps_staggerAnimBasedOnTransformSelectionGUI)                                        
ps_staggerAnimBasedOnTransformSelectionGUI.ps_staggerAnimationBasedOnOutputConnectionNode(8)


val = cmds.listConnections( d=True, type='animCurve')
cmds.select(val, r=True)



val = cmds.listConnections( d=True)
cmds.select(val, r=True)



animCrvs = cmds.listConnections( sel[i], type="animCurveTL" )#find the animCurve nodes
if (cmds.listConnections( sel[i], type="animCurveTA" )) != None:
    animCrvs += cmds.listConnections( sel[i], type="animCurveTA" )#find the animCurve nodes
if (cmds.listConnections( sel[i], type="animCurveTU" )) != None:
    animCrvs += cmds.listConnections( sel[i], type="animCurveTU" )#find the animCurve nodes
if (cmds.listConnections( sel[i], type="animCurveTT" )) != None:
    animCrvs += cmds.listConnections( sel[i], type="animCurveTT" )#find the animCurve nodes
for eachCrv in animCrvs:

sel = cmds.ls(sl=1)
cmds.select(sel, adn=True )


"""