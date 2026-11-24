#   The point of this script GUI is to provide a suite of conversion scripts for animation purposes
#   [ ] convert keyframe selections to their corresponding transforms selection
#   [ ] convert transforms-selections' connected animations to their corresponding animCurve nodes selection
#   [ ] convert animCurves selections to their corresponding corresponding transforms selection

#   import ps_convertAnimationSelectionWdw
#   reload(ps_convertAnimationSelectionWdw)
#   ps_convertAnimationSelectionWdw.ps_convertAnimationSelectionWdw()







import maya.cmds as cmds

def ps_convertAnimationSelectionWdw():
    if cmds.window( "ConvertAnimationSelectionWdw", exists=True, q=True ):
        cmds.deleteUI( "ConvertAnimationSelectionWdw", window=True)
    window = cmds.window( "ConvertAnimationSelectionWdw", title = "Convert Animation Selection GUI")
    form = cmds.formLayout(numberOfDivisions=100)

    # Creating Element transformToAnimCurves
    object = cmds.button(label="AnimCurves  <--->  Animated Nodes",  w=307, h=34, c='ps_convertAnimationSelectionWdw.ps_convertAnimAnimCurvesToTransforms()')
    cmds.formLayout( form, edit=True, attachForm=[( object, 'top', 55), ( object, 'left', 43)] )
    #=========================================
    # Creating Element keyframeToAnimCurves
    object = cmds.button( label="Keyframes   ---->  AnimCurves", w=307, h=34, c='ps_convertAnimationSelectionWdw.ps_convertKeyframesToAnimCurves()')
    cmds.formLayout( form, edit=True, attachForm=[( object, 'top', 133), ( object, 'left', 43)] )
    #=========================================
    # Creating Element animCurveToTransforms
    #object = cmds.button(label="Transform  ->  AnimCurves", w=307, h=34, c='ps_convertAnimationSelectionWdw.ps_convertAnimTransformToAnimCurves()')
    #cmds.formLayout( form, edit=True, attachForm=[( object, 'top', 217), ( object, 'left', 43)] )
    #=========================================

    cmds.setParent( '..' )
    cmds.showWindow( window )
    cmds.window( "ConvertAnimationSelectionWdw", edit=True, widthHeight=(400, 250))





#def ps_convertAnimTransformToAnimCurves():
#   # from transforms -> animCurves                                
#   val = cmds.listConnections( d=True, type='animCurve')          
#   cmds.select(val, r=True)   
    

def ps_convertKeyframesToAnimCurves():                                                               
    # from keyframes -> animCurves                                 
    val = cmds.keyframe(q=True, sl=True, name=True)                
    cmds.select(val, r=True)                                       
    

def ps_convertAnimAnimCurvesToTransforms():                                                               
    # from animCurves -> transforms                                
    val = cmds.listConnections( d=True)                            
    cmds.select(val, r=True)                                       
