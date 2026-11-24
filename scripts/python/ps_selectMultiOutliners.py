""" 
##this script is a UI that is meant to streamline the process of 
#giving a custom name to multiple objects in the scene

# usage:
#
#import ps_selectMultiOutliners
#reload (ps_selectMultiOutliners)
#ps_selectMultiOutliners.ps_selectMultiOutliners()


[X] functionality for highlighting and unhighlighting 
[X] functionality for highlighting every nth object
[X] Mass Rename GUI and Name Field List GUI are docked to the left and right of the main Multi-Outlinter Select GUI window
[X] text readouts of how many are Selected and how many are Highlighted
[X] functionality for inverting highlights
[X] functionality for selecting by type of node
[X] functionality for selecting random percentages of objects
[X] functionality for search-and-replace renaming
[X] functionality for renaming shapes to match their transforms
[X] Info > About... window explains how to use Multi-Outliner Select GUI and explains what each column does.
[X] functionality for when renaming all shapes are renamed as well, at all times
[X] functionality for when renaming there are no errors when dealing with renaming hierarchies
[X] functionality for when renaming there are no errors when dealing with same-named objects
[ ] functionality when selecting Intermediate Objects, Hypergraph opens and highlights the selection or the outliner can somehow preview Intermediates.  (or perhaps hypershade)
[X] functionality for deselecting by type
[X] functionality for search replace needs to work again.

[X] "Last Character" proc has issues with unknown node connections
[X] "Last Character" also doesn't have removeInvalid attached
[X] "Last Character" needs shapeRenamer attached
[X] "Search and replace" proc doesn't use unknown node connections
[X] "Search and replace" also doesn't have removeInvalid attached
[X] "Search and replace" needs shapeRenamer attached

"""


"""
===============================================================================================
#
#     ######  ########    ###    ########  ########    ##     ## ########   ######  
#    ##    ##    ##      ## ##   ##     ##    ##       ##     ## ##     ## ##    ## 
#    ##          ##     ##   ##  ##     ##    ##       ##     ## ##     ## ##       
#     ######     ##    ##     ## ########     ##       ##     ## ########   ######  
#          ##    ##    ######### ##   ##      ##       ##     ## ##              ## 
#    ##    ##    ##    ##     ## ##    ##     ##       ##     ## ##        ##    ## 
#     ######     ##    ##     ## ##     ##    ##        #######  ##         ######  
#
===============================================================================================
"""

#ps_selectMultiOutliners = {'state': 1}


import math as math
import random as random
import maya.cmds as cmds # load your python maya commands
import maya.mel  as mel # load your mels
import sys



cmds.progressWindow(endProgress=1)#just in case there are any broken progress windows active





def ps_buttonCmdRefresh():#this will refresh the window
    import ps_selectMultiOutliners
    if sys.version_info>(3,0):
        ps_selectMultiOutliners.reload (ps_selectMultiOutliners)
    else:
        reload (ps_selectMultiOutliners)
    ps_selectMultiOutliners.ps_selectMultiOutliners()
"""
================================================================================================
#    
#     ######  ######## ##       ########  ######  ######## ####  #######  ##    ## 
#    ##    ## ##       ##       ##       ##    ##    ##     ##  ##     ## ###   ## 
#    ##       ##       ##       ##       ##          ##     ##  ##     ## ####  ## 
#     ######  ######   ##       ######   ##          ##     ##  ##     ## ## ## ## 
#          ## ##       ##       ##       ##          ##     ##  ##     ## ##  #### 
#    ##    ## ##       ##       ##       ##    ##    ##     ##  ##     ## ##   ### 
#     ######  ######## ######## ########  ######     ##    ####  #######  ##    ## 
#
#     ######     ###    ##       ##       ########     ###     ######  ##    ##  ######  
#    ##    ##   ## ##   ##       ##       ##     ##   ## ##   ##    ## ##   ##  ##    ## 
#    ##        ##   ##  ##       ##       ##     ##  ##   ##  ##       ##  ##   ##       
#    ##       ##     ## ##       ##       ########  ##     ## ##       #####     ######  
#    ##       ######### ##       ##       ##     ## ######### ##       ##  ##         ## 
#    ##    ## ##     ## ##       ##       ##     ## ##     ## ##    ## ##   ##  ##    ## 
#     ######  ##     ## ######## ######## ########  ##     ##  ######  ##    ##  ######  
#
================================================================================================
"""
def ps_selChangeScriptCallback(ps_fromSelectedEditor, ps_fromHighlightedEditor):
    #print 'selChange script engaged'
    ps_selConn = cmds.selectionConnection(ps_fromSelectedEditor, query=True, object=True)
    if (ps_selConn):
        #cmds.headsUpMessage(("User Selected "+str(len(ps_selConn))+" Objects"), verticalOffset=50, time=3.0)
        cmds.text('ps_readoutSelected', edit=True, label=("        // User Selected "+str(len(ps_selConn))+" Objects        "), backgroundColor=[0.404,0.553,0.698])
        ps_hiliConn = cmds.selectionConnection( ps_fromHighlightedEditor, query=True, object=True)
        if (ps_hiliConn):
            cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted "+str(len(ps_hiliConn))+" Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()
    else:
        #cmds.headsUpMessage( ("User Selected 0 Objects"), verticalOffset=50, time=3.0 )
        cmds.text('ps_readoutSelected', edit=True, label=("        // User Selected 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()





def ps_addScriptCallbackFromEditor( array ):
    #print 'add script engaged'
    if (array):
        ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True)
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted "+str(len(ps_hiliConn))+" Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()
    else:
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()
    # reposition the nameField window, docking it
    #if cmds.window('ps_RenameWdw', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('ps_renameMulitOutlinerWdw', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))





def ps_removeScriptCallbackFromEditor( array ):
    #print 'remove script engaged'
    cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
    if (array):
        ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True) 
        if(ps_hiliConn):        
            cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted "+str(len(ps_hiliConn))+" Objects        "), backgroundColor=[0.404,0.553,0.698])
            cmds.refresh()
    else:
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()
    # reposition the nameField window, docking it
    #if cmds.window('ps_RenameWdw', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('ps_renameMulitOutlinerWdw', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))

    #if cmds.window('wp_RenameWindow', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('wp_RenameWindow', query=True, width=True)
    #cmds.window('wp_RenameWindow', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]-ps_valWidthOffset-15)))
"""
=========================================================================================================================
#
#    ##     ## ####  ######   ##     ## ##       ####  ######   ##     ## ######## #### ##    ##  ######   
#    ##     ##  ##  ##    ##  ##     ## ##        ##  ##    ##  ##     ##    ##     ##  ###   ## ##    ##  
#    ##     ##  ##  ##        ##     ## ##        ##  ##        ##     ##    ##     ##  ####  ## ##        
#    #########  ##  ##   #### ######### ##        ##  ##   #### #########    ##     ##  ## ## ## ##   #### 
#    ##     ##  ##  ##    ##  ##     ## ##        ##  ##    ##  ##     ##    ##     ##  ##  #### ##    ##  
#    ##     ##  ##  ##    ##  ##     ## ##        ##  ##    ##  ##     ##    ##     ##  ##   ### ##    ##  
#    ##     ## ####  ######   ##     ## ######## ####  ######   ##     ##    ##    #### ##    ##  ######   
#
=========================================================================================================================
"""
def ps_unhiliteEveryNth():
    #
    ps_byNthVal = cmds.intField('ps_byeveryNthFld', query=True, value=True)
    ps_startAtVal = cmds.intField('ps_startingAtFld', query=True, value=True)
    #
    ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True)
    #print ps_hiliConn
    if(ps_hiliConn):
        ps_removers = []
        ps_filtered = []
        for i in range((ps_startAtVal-1),len(ps_hiliConn),ps_byNthVal):
            ps_removers.append(i)
        for each in ps_removers:
            ps_filtered.append(ps_hiliConn[each])
        #print ps_filtered
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_filtered, n='ps_tempSelFilter')
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, deselect='ps_filterHolder')
        cmds.delete('ps_tempSelFilter')
        cmds.deleteUI('ps_filterHolder')
    else:
        #cmds.headsUpMessage(("User Highlighted 0 Objects"), verticalOffset=50, time=3.0)
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])






def ps_highlightAll():
    ps_selConn = cmds.selectionConnection('ps_fromSelectedEditor', query=True, object=True)
    if(ps_selConn):
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_selConn, n='ps_tempSelFilter')
        #
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, select='ps_filterHolder')
        cmds.delete('ps_tempSelFilter')
        cmds.deleteUI('ps_filterHolder')
    else:
        #cmds.headsUpMessage( ("User Selected 0 Objects"), verticalOffset=50, time=3.0 )
        cmds.text('ps_readoutSelected', edit=True, label=("        // User Selected 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()






def ps_unhighlightAll():
    ps_selConn = cmds.selectionConnection('ps_fromSelectedEditor', query=True, object=True)
    if(ps_selConn):
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_selConn, n='ps_tempSelFilter')
        #
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, deselect='ps_filterHolder')
        cmds.delete('ps_tempSelFilter')
        cmds.deleteUI('ps_filterHolder')
    else:
        #cmds.headsUpMessage( ("User Selected 0 Objects"), verticalOffset=50, time=3.0 )
        cmds.text('ps_readoutSelected', edit=True, label=("        // User Selected 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.text('ps_readoutHighlight', edit=True, label=("        // User Highlighted 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()   






def ps_invertHighlighted():  
    ps_selConn = cmds.selectionConnection('ps_fromSelectedEditor', query=True, object=True)
    ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True)
    #
    if(ps_hiliConn):
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_selConn, n='ps_tempSelFilter')
        #
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, select='ps_filterHolder')
        #
        #
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_hiliConn, n='ps_tempSelFilter')
        #
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, deselect='ps_filterHolder')
        cmds.delete('ps_tempSelFilter')
        cmds.deleteUI('ps_filterHolder')
    else:
        if cmds.objExists('ps_tempSelFilter'):
            cmds.delete('ps_tempSelFilter')
        cmds.sets(ps_selConn, n='ps_tempSelFilter')
        #
        if cmds.selectionConnection('ps_filterHolder', exists=True):
            cmds.deleteUI('ps_filterHolder')
        cmds.selectionConnection( 'ps_filterHolder', object='ps_tempSelFilter' )
        cmds.selectionConnection('ps_fromHighlightedEditor', edit=True, select='ps_filterHolder')
        cmds.delete('ps_tempSelFilter')
        cmds.deleteUI('ps_filterHolder')
    if(ps_selConn):
        pass
    else:
        #cmds.headsUpMessage( ("User Selected 0 Objects"), verticalOffset=50, time=3.0 )
        cmds.text('ps_readoutSelected', edit=True, label=("        // User Selected 0 Objects        "), backgroundColor=[0.404,0.553,0.698])
        cmds.refresh()






def ps_selectHighlighted():    
    ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True)
    cmds.select(ps_hiliConn, replace=True)






def ps_deselectHighlighted():  
    ps_hiliConn = cmds.selectionConnection( 'ps_fromHighlightedEditor', query=True, object=True)
    cmds.select(ps_hiliConn, deselect=True)






def ps_ChxNthOff():
    cmds.intField('ps_byeveryNthFld', edit=True, enable=False)
    cmds.intField('ps_startingAtFld', edit=True, enable=False)






def ps_ChxNthOn():
    cmds.intField('ps_byeveryNthFld', edit=True, enable=True)
    cmds.intField('ps_startingAtFld', edit=True, enable=True)
"""
=================================================================================================================================================
#
#    ########  ######## ##    ##    ###    ##     ## #### ##    ##  ######      ########  #######   #######  ##        ######  
#    ##     ## ##       ###   ##   ## ##   ###   ###  ##  ###   ## ##    ##        ##    ##     ## ##     ## ##       ##    ## 
#    ##     ## ##       ####  ##  ##   ##  #### ####  ##  ####  ## ##              ##    ##     ## ##     ## ##       ##       
#    ########  ######   ## ## ## ##     ## ## ### ##  ##  ## ## ## ##   ####       ##    ##     ## ##     ## ##        ######  
#    ##   ##   ##       ##  #### ######### ##     ##  ##  ##  #### ##    ##        ##    ##     ## ##     ## ##             ## 
#    ##    ##  ##       ##   ### ##     ## ##     ##  ##  ##   ### ##    ##        ##    ##     ## ##     ## ##       ##    ## 
#    ##     ## ######## ##    ## ##     ## ##     ## #### ##    ##  ######         ##     #######   #######  ########  ######  
#
=================================================================================================================================================
"""
def ps_open_WP_Rename():
    mel.eval('source ps_wp_rename; ps_wp_rename;')

def ps_createInfoWdw():
    if cmds.window('ps_aboutWindowOutliner', exists=True):
        cmds.deleteUI('ps_aboutWindowOutliner', window=True)
    ps_aboutWindowOutliner = cmds.window('ps_aboutWindowOutliner', title="About: Multi-Outliner Select GUI", iconName='About...', widthHeight=(400, 120) )
    cmds.columnLayout( adjustableColumn=True )
    cmds.text(align='left', label='\nThis script is meant to streamline the process of selecting multiple objects '+
                                    'in the scene.\nThe left column is meant to operate like a reagular Outliner Window.\n'+
                                    'The middle column will be populated with your selected objects and nodes.\n'+
                                    'The middle column also allows you to highlight/un-highlight objects and nodes for custom selection-handling.\n'+
                                    'To do selection-handling, use the buttons on the right to highlight objects and nodes, then select them.\n', width=280)
    cmds.button( label='Close', command=('cmds.deleteUI(\"' + ps_aboutWindowOutliner + '\", window=True)') )
    cmds.setParent( '..' )
    cmds.showWindow( ps_aboutWindowOutliner )
    #ps_valTLC_outliner = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #cmds.window(ps_aboutWindowOutliner, edit=True, width=600, height=150, topLeftCorner=((ps_valTLC_outliner[0]+50),(ps_valTLC_outliner[1]+50)))
"""
======================================================================================================================================                                                                                                                                      
#
#     ######  ######## ##       ########  ######  ########    ########  ##    ##    ######## ##    ## ########  ######## 
#    ##    ## ##       ##       ##       ##    ##    ##       ##     ##  ##  ##        ##     ##  ##  ##     ## ##       
#    ##       ##       ##       ##       ##          ##       ##     ##   ####         ##      ####   ##     ## ##       
#     ######  ######   ##       ######   ##          ##       ########     ##          ##       ##    ########  ######   
#          ## ##       ##       ##       ##          ##       ##     ##    ##          ##       ##    ##        ##       
#    ##    ## ##       ##       ##       ##    ##    ##       ##     ##    ##          ##       ##    ##        ##       
#     ######  ######## ######## ########  ######     ##       ########     ##          ##       ##    ##        ######## 
#
======================================================================================================================================
"""
def ps_selByType(mode):
    ps_filterType = []
    ps_areAllUnchecked = []
    sel = cmds.ls(selection=True)
    if(sel):
        cmds.select(cl=True)
        ps_chxShape = cmds.radioButtonGrp('ps_shapeOrParent', query=True, sl=True)
        ps_typeBtnArray = ['ps_chxMesh','ps_chxNurbsSurface','ps_chxNurbsCurve','ps_chxCamera','ps_chxClusterHandle','ps_chxIkHandle','ps_chxJoint','ps_chxLight','ps_chxLocator','ps_chxSmoothMeshPreview','ps_chxIntermediateObjects','ps_chxTransforms']
        ps_types =        ['mesh',      'nurbsSurface',      'nurbsCurve',      'camera',      'clusterHandle',      'ikHandle',      'joint',      'light',      'locator',      'smoothMeshPreview',      'intermediateObjectShapes', 'transform']
        t=0
        for ps_eachType in ps_typeBtnArray:  
            ps_typeCheck = cmds.checkBox(ps_eachType, query=True, value=True)

            
            
            
            
            if(ps_eachType == 'ps_chxJoint'):                
                if (ps_typeCheck == 1): # if user activated a type 
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, fl=False, shapes=False, type=ps_types[t], dag=True, lf=False, long=True)
                    if(ps_selByType):
                        for ps_each in(ps_selByType):
                            ps_filterType.append(ps_each)

            
            
            
            
            elif(ps_eachType == 'ps_chxIkHandle'):                
                if (ps_typeCheck == 1): # if user activated a type 
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, fl=False, shapes=False, type=ps_types[t], dag=True, lf=False, long=True)
                    if(ps_selByType):
                        for ps_each in(ps_selByType):
                            ps_filterType.append(ps_each)

            
            
            
            
            elif(ps_eachType == 'ps_chxSmoothMeshPreview'):
                if (ps_typeCheck == 1): # if user activated a type 
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, type='mesh', dag=True, lf=True)
                    if(ps_chxShape==1 and ps_selByType): ############################# select parent transforms
                        for ps_each in(ps_selByType):
                            ps_one_or_zero = cmds.displaySmoothness(ps_each, q=True, polygonObject=True)
                            if(ps_one_or_zero):
                                if ((ps_one_or_zero[0] == 2) | (ps_one_or_zero[0] == 3) ):                       
                                    ps_parents = cmds.listRelatives(ps_each, parent=True, path=True)
                                    if(ps_parents): 
                                        for ps_each in(ps_parents):
                                            ps_filterType.append(ps_each)
                    else:################################################################ actual shapes
                        for ps_each in(ps_selByType):
                            ps_one_or_zero = cmds.displaySmoothness(ps_each, q=True, polygonObject=True)
                            if(ps_one_or_zero):
                                if ((ps_one_or_zero[0] == 2) | (ps_one_or_zero[0] == 3) ):
                                    ps_filterType.append(ps_each) 

            
            
            
            
            elif(ps_eachType == 'ps_chxIntermediateObjects'):
                if (ps_typeCheck == 1): # if user activated a type 
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, type='mesh', dag=True, lf=True)
                    if(ps_chxShape==1 and ps_selByType): ############################# select parent transforms
                        for ps_each in(ps_selByType):
                            ps_one_or_zero = cmds.getAttr(ps_each + '.intermediateObject')
                            if (ps_one_or_zero == 1):                       
                                ps_parents = cmds.listRelatives(ps_each, parent=True, path=True)
                                if(ps_parents): 
                                    for ps_each in(ps_parents):
                                        ps_filterType.append(ps_each)
                    else:################################################################ actual shapes
                        for ps_each in(ps_selByType):
                            ps_one_or_zero = cmds.getAttr(ps_each + '.intermediateObject')
                            if (ps_one_or_zero == 1):
                                ps_filterType.append(ps_each) 

            
            
            
            
            elif(ps_eachType == 'ps_chxTransforms'):
                if (ps_typeCheck == 1): # if user activated a type 
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, dag=True, lf=False, transforms=True, long=True)
                    if(ps_selByType): 
                        for ps_each in(ps_selByType):
                            ps_filterType.append(ps_each)

            
            
            
            
            else:
                if (ps_typeCheck == 1): # if user activated a type  
                    ps_areAllUnchecked.append(ps_types[t]+' is checked')
                    #print ps_types[t]
                    ps_selByType = cmds.ls(sel, type=ps_types[t], dag=True, lf=True, long=True)
                    if(ps_chxShape==1 and ps_selByType): ############################# select parent transforms
                        ps_parents = cmds.listRelatives(ps_selByType, parent=True, path=True)                        
                        if(ps_parents):
                            for ps_each in(ps_parents):
                                ps_filterType.append(ps_each)
                    else:################################################################ actual shapes
                        if(ps_selByType):                            
                            for ps_each in(ps_selByType):
                                ps_filterType.append(ps_each)                               

            
            
            
            
            t += 1
        if(ps_areAllUnchecked):  
            pass
        else:
            print ('User settings produces no selections')
            cmds.text('ps_typeFilterFeedback', edit=True, label='    // User settings produces no selections    ', backgroundColor=[0.404,0.553,0.698])
        
    else:
        print ('Select some objects first')
        cmds.headsUpMessage( ('Select some objects first'), verticalOffset=50, time=3.0 )
        cmds.text('ps_typeFilterFeedback', edit=True, label='    // Select some objects first    ', backgroundColor=[0.404,0.553,0.698])
        #
    
    # When all is finally filtered and sorted, select the items that are specified by user
    if((ps_filterType) and (mode =='select')):
        cmds.select(ps_filterType, r=True)           
    if((ps_filterType) and (mode =='deselect')):
        cmds.select(sel, r=True)
        cmds.select(ps_filterType, d=True) 
"""
============================================================================================
#
#    ########     ###    ##    ## ########   #######  ##     ##    
#    ##     ##   ## ##   ###   ## ##     ## ##     ## ###   ###    
#    ##     ##  ##   ##  ####  ## ##     ## ##     ## #### ####    
#    ########  ##     ## ## ## ## ##     ## ##     ## ## ### ##    
#    ##   ##   ######### ##  #### ##     ## ##     ## ##     ##    
#    ##    ##  ##     ## ##   ### ##     ## ##     ## ##     ##    
#    ##     ## ##     ## ##    ## ########   #######  ##     ##    
#
#     ######  ######## ##       ########  ######  ######## ####  #######  ##    ## 
#    ##    ## ##       ##       ##       ##    ##    ##     ##  ##     ## ###   ## 
#    ##       ##       ##       ##       ##          ##     ##  ##     ## ####  ## 
#     ######  ######   ##       ######   ##          ##     ##  ##     ## ## ## ## 
#          ## ##       ##       ##       ##          ##     ##  ##     ## ##  #### 
#    ##    ## ##       ##       ##       ##    ##    ##     ##  ##     ## ##   ### 
#     ######  ######## ######## ########  ######     ##    ####  #######  ##    ## 
#
============================================================================================
"""
def ps_selRandomNum(): # THIS DEF IS BEING DEPRICATED
    # this is the start for the code to select random % within selections
    fltVal = cmds.floatField('ps_percFloatFld', query=True, value=True)
    ps_sel = cmds.ls(selection=True)
    ps_percentOf = fltVal/100.0
    percOut = (ps_percentOf)*(len(ps_sel))
    ps_howManyRemain = math.ceil(percOut)
    #cmds.headsUpMessage( ('//  Remaining selected # '+str(ps_howManyRemain)+'  //'), verticalOffset=50, time=3.0 )
    print ('\n//  Remaining selected # '+str(ps_howManyRemain)+'  //\n')
    ps_intRange = []
    i = 0
    ps_amount = 0
    ps_selNum = (len(ps_sel))
    ps_indexer = ps_selNum/100
    cmds.progressWindow(title='Thinking', progress=ps_amount, status='  Selecting Resuts:', isInterruptable=True )  
    for i in range(0,(len(ps_sel)),1):
        ps_intRange.append(i)
    while((len(ps_sel))>ps_howManyRemain):
        if cmds.progressWindow( query=True, isCancelled=True):
            print ('\n//  Progress is Cancelled\n')
            break 
        if cmds.progressWindow( query=True, progress=True ) >= 100:
            print ('\n//  is >= 100')
            break 
        ps_randomChoice = random.choice(ps_intRange)
        if(ps_randomChoice < (len(ps_sel))):
            ps_chosen = ps_sel[ps_randomChoice]
            ps_sel.remove(ps_chosen)   
            if (i>0):
                if (ps_indexer>0):		
                    if (i%ps_indexer == 0):
                        ps_amount += 1    
        cmds.progressWindow(edit=True, progress=ps_amount)  
        i += 1           
    cmds.progressWindow(edit=True, progress=99, status=('  Selecting Resuts:'))    
    cmds.select(ps_sel, r=True)    
    cmds.progressWindow(endProgress=True)







def ps_randomComponentsFraction():
    # this is ideal for selecting a random percentage of components
    #
    # 1) select any number of components
    # 2) edit the value of fractionVal 
    # 3) run this script:
    #        import ps_randomComponentsFraction
    #        reload (ps_randomComponentsFraction)
    #        ps_randomComponentsFraction.ps_randomComponentsFraction(.5)
    fractionVal = cmds.floatField('ps_percFloatFld', query=True, value=True)
    fraction = fractionVal * .01;
    #
    sel = cmds.ls( fl=True, sl=True )

    size_ = len(sel)

    numOfComponents  = size_ * fraction
    takeAway = size_ - numOfComponents
    if( takeAway > 8000):
        res = cmds.confirmDialog( title='Confirm', message='Large numbers of components go slowly. Continue?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No' )
        if( res == 'No'): 
            print ('// Result: Perhaps select fewer and try again. /')
            cmds.headsUpMessage( '// Result: Perhaps select fewer and try again. /' , time=5.0 , verticalOffset=20 )
            return  
    # before for loop
    ps_progTaskNum = takeAway
    ps_increment = 0.0
    if(ps_progTaskNum != 0):
        ps_incy = 100.0/ps_progTaskNum
    else:
        cmds.confirmDialog( title='Nothing Selected', message='Select more than 0 components' )
        return
    cmds.progressWindow(	title='Processing Object(s)\t\t\t',
                                        progress=ps_increment,
                                        status='Processing Object(s)\t\t\t',
                                        isInterruptable=True )
    for i in range(0,int(takeAway)): 
        # just inside (at the beginning) of for loop            
        if cmds.progressWindow( query=True, isCancelled=True ) :
            print ('Finishing...')
            cmds.headsUpMessage( 'Finishing...' , time=5.0 , verticalOffset=20 )
            break                                       
        if cmds.progressWindow( query=True, progress=True ) >= 100 :
            print ('Finishing...')
            cmds.headsUpMessage( 'Finishing...' , time=5.0 , verticalOffset=20 )
            break    
        randInt = random.randint(0, len(sel) - 1)
        sel.pop(randInt)

        # inside for loop at the end
        ps_increment += ps_incy
        ps_progTaskNum = ps_progTaskNum + 1           
        cmds.progressWindow( edit=True, progress=math.floor(ps_increment)) 
        #print ('ps_increment =' + str(math.floor(ps_increment)))
        #print ('len(sel) = '+ str(len(sel)))   
    cmds.progressWindow( edit=True, progress=100 , status='Selecting new components...this may take a while') 
    cmds.refresh(force=True)
    cmds.select( sel, r=True )   
    cmds.progressWindow(endProgress=1)
    cmds.headsUpMessage( ('ComponentsNumber: BEGIN='+ str(size_) + ' END='  + str(len(sel))) , time=5.0 , verticalOffset=20 )
    print ('ComponentsNumber: BEGIN='+ str(size_) + ' END='  + str(len(sel)) + '\n');
    return
   






def ps_randomChxOff():
    cmds.floatField('ps_percFloatFld', edit=True, enable=False)






def ps_randomChxOn():
    cmds.floatField('ps_percFloatFld', edit=True, enable=True)



def ps_randomizeCurrentSelection():
    sel = cmds.ls(sl=True)
    random.shuffle(sel)
    cmds.select(sel, r=True)


"""
============================================================================================
#
#                ##      ## #### ##    ## ########   #######  ##      ## 
#                ##  ##  ##  ##  ###   ## ##     ## ##     ## ##  ##  ## 
#                ##  ##  ##  ##  ####  ## ##     ## ##     ## ##  ##  ## 
#                ##  ##  ##  ##  ## ## ## ##     ## ##     ## ##  ##  ## 
#                ##  ##  ##  ##  ##  #### ##     ## ##     ## ##  ##  ## 
#                ##  ##  ##  ##  ##   ### ##     ## ##     ## ##  ##  ## 
#                 ###  ###  #### ##    ## ########   #######   ###  ###  
#
============================================================================================
"""
def ps_selectMultiOutliners():
    sel = cmds.ls( sl=True )
    #cmds.headsUpMessage( ("User Selected "+str(len(sel))+" Objects"), verticalOffset=50, time=3.0 )
    cmds.refresh()





    if cmds.window('ps_renameMulitOutlinerWdw', exists=True):
        cmds.deleteUI('ps_renameMulitOutlinerWdw', window=True)
    if cmds.selectionConnection('ps_fromSelectedEditor', exists=True):
        cmds.deleteUI('ps_fromSelectedEditor')
    if cmds.selectionConnection('ps_fromHighlightedEditor', exists=True):
        cmds.deleteUI('ps_fromHighlightedEditor')





    ps_renameMulitOutlinerWdw = cmds.window('ps_renameMulitOutlinerWdw', title= 'Multi-Outliner Select GUI', wh=(400, 300), menuBar=True)
    





    cmds.menu( label='Edit', tearOff=True )
    cmds.menuItem(label='Refresh Window', command='ps_selectMultiOutliners.ps_buttonCmdRefresh()')
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem( label='Deselect All', command=("cmds.select(cl=True )"))
    cmds.menuItem(label='Select Nth Objects', enable=False)
    cmds.menuItem(label='Deselect Nth Objects', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem( label='Close Window' , command=('cmds.deleteUI(\'ps_renameMulitOutlinerWdw\', window=True)'))
    cmds.menu( label='Tool Box', tearOff=True )
    cmds.menuItem(label='Open Mass Rename GUI', command=('ps_selectMultiOutliners.ps_open_WP_Rename()'))
    cmds.menuItem(label='Open Name Field List GUI', command=('import ps_RenameMultiWdw;reload (ps_RenameMultiWdw);ps_RenameMultiWdw.ps_RenameMultiWdw()'))
    # wild card select  : mh_wildcardSel  mel.eval("parent -s -r")
    cmds.menuItem(label='Wildcard Select GUI', command=('mel.eval("mh_wildcardSel")'))
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )
    cmds.menu( label='Info', helpMenu=True )
    cmds.menuItem( 'Application..."', label='About...', command=("ps_selectMultiOutliners.ps_createInfoWdw()") )





    cmds.paneLayout( configuration='vertical4')
    rowLayout_colWidth = 130
    generalBtnW = rowLayout_colWidth-10
    ps_selectedEditor = cmds.outlinerEditor( mainListConnection='worldList', selectionConnection='modelList', showShapes=False, showAttributes=False, showConnected=False, showAnimCurvesOnly=False, autoExpand=False, showDagOnly=True, ignoreDagHierarchy=False, expandConnections=False, showNamespace=True, showCompounds=True, showNumericAttrsOnly=False, highlightActive=True, autoSelectNewObjects=False, doNotSelectNewObjects=False, transmitFilters=False, showSetMembers=True, setFilter='defaultSetFilter' )
    ps_highlightedEditor = cmds.outlinerEditor('ps_highlightedEditor',ignoreDagHierarchy=True, showShapes=True,showDagOnly=False,showNamespace=True,autoSelectNewObjects=False)
    
    
    
    
    frameLayW = 260
    cmds.scrollLayout('scrlLyt1', horizontalScrollBarThickness=40, verticalScrollBarThickness=40)
    cmds.columnLayout('ps_colLyt1')
    cmds.frameLayout( label='Tool Box',width=frameLayW , height=20,enableBackground=True,backgroundColor=[0.1, 0.1, 0.1])
    cmds.setParent('..')
    cmds.button(label='Open Mass Rename GUI', width=generalBtnW+40, command=('ps_selectMultiOutliners.ps_open_WP_Rename()'))
    cmds.button(label='Open Name Field List GUI', width=generalBtnW+40, command=('import ps_RenameMultiWdw;reload (ps_RenameMultiWdw);ps_RenameMultiWdw.ps_RenameMultiWdw()'))
    cmds.button(label='Open Wildcard Select GUI', width=generalBtnW+40, command=('mel.eval("mh_wildcardSel")'))    




    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text('ps_readoutSelected', label=("        // User Selected "+str(len(sel))+" Objects        "), backgroundColor=[0.404,0.553,0.698])
    cmds.text('ps_readoutHighlight', label='')





    cmds.frameLayout( label='Highlight Handling',width=frameLayW , height=20,enableBackground=True,backgroundColor=[0.1, 0.1, 0.1])
    cmds.setParent('..')
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth, rowLayout_colWidth) )
    cmds.button(label='Highlight All', width=generalBtnW, command=('ps_selectMultiOutliners.ps_highlightAll()'))
    cmds.button(label='Un-Highlight All', width=generalBtnW, command=('ps_selectMultiOutliners.ps_unhighlightAll()'))
    cmds.setParent('..')
    #
    cmds.rowLayout(numberOfColumns=2, columnWidth2=((rowLayout_colWidth/2),rowLayout_colWidth))
    cmds.text(label=' ')
    cmds.button(label='Invert Highlight', width=generalBtnW, command=('ps_selectMultiOutliners.ps_invertHighlighted()'))
    cmds.setParent('..')
    #
    #
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(rowLayout_colWidth, rowLayout_colWidth))
    cmds.button(label='Select Highlighted', width=generalBtnW, command=('ps_selectMultiOutliners.ps_selectHighlighted()'))
    cmds.button(label='Deselect Highlighted', width=generalBtnW, command=('ps_selectMultiOutliners.ps_deselectHighlighted()'))
    cmds.setParent('..')

    #
    cmds.text(label=' ')
    cmds.text(label=' ')





    cmds.frameLayout( label='Highlighting by Nth',width=frameLayW , height=20,enableBackground=True,backgroundColor=[0.1, 0.1, 0.1])
    cmds.setParent('..')
    cmds.button(label='Un-Highlight Every Nth', command=('ps_selectMultiOutliners.ps_unhiliteEveryNth()'))
    cmds.text(label='  Un-Highlight Every Nth:')
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth, rowLayout_colWidth) )
    ps_byeveryNthFld = cmds.intField('ps_byeveryNthFld', minValue=2, value=2, enable=False )
    ps_ChxNth = cmds.checkBox('ps_ChxNth', label='<-- Edit Values', value=False, align='left', offCommand='ps_selectMultiOutliners.ps_ChxNthOff()', onCommand='ps_selectMultiOutliners.ps_ChxNthOn()')
    cmds.setParent('..')
    #
    cmds.text(label='  Starting With X:')
    ps_startingAtFld = cmds.intField('ps_startingAtFld', minValue=1, value=1, enable=False, width=60 )

    #
    cmds.text(label=' ')
    ps_typeFilterFeedback = cmds.text('ps_typeFilterFeedback', label=' ')
    ps_typeButtonOffset = 25
    #




    cmds.frameLayout( label='Filter Selection by Type',width=frameLayW , height=20,enableBackground=True,backgroundColor=[0.1, 0.1, 0.1])
    cmds.setParent('..')
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth, rowLayout_colWidth) )
    ps_selBTBtn = cmds.button('ps_selBTBtn', label='Select By Type:', width=generalBtnW)
    ps_deselBTBtn = cmds.button('ps_deselBTBtn', label='Deselect By Type:', width=generalBtnW)
    cmds.setParent('..')
    #
    # radio buttons 
    cmds.text(label='    Do you want actual shape or its parent?:')
    cmds.radioButtonGrp('ps_shapeOrParent', numberOfRadioButtons=2, sl=1, labelArray2=("Parent Transform", "Actual Shapes"), columnWidth2=(110,75), changeCommand1=('cmds.headsUpMessage( (\'Parent transform will be selected instead of the actual shape\'), verticalOffset=50, time=3.0 )'),changeCommand2=('cmds.headsUpMessage( (\'The actual specified shapes will be selected\'), verticalOffset=50, time=3.0 )') )
    cmds.text(label=' ')
    # 
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxMesh = cmds.checkBox('ps_chxMesh', label='Polygons', value=False, align='left', offCommand='print(\'Polygons will not be selected\');cmds.headsUpMessage( (\'Polygons will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Polygons will be selected\');cmds.headsUpMessage( (\'Polygons will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxNurbsSurface = cmds.checkBox('ps_chxNurbsSurface', label='Nurbs Surfaces', value=False, align='left', offCommand='print(\'Nurbs Surfaces will not be selected\');cmds.headsUpMessage( (\'Nurbs Surfaces will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Nurbs Surfaces will selected\');cmds.headsUpMessage( (\'Nurbs Surfaces will be selected\'), verticalOffset=50, time=3.0 )')
    cmds.setParent('..')
    #
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxNurbsCurve = cmds.checkBox('ps_chxNurbsCurve', label='Nurbs Curves', value=False, align='left', offCommand='print(\'Nurbs Curves will not be selected\');cmds.headsUpMessage( (\'Nurbs Curves will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Nurbs Curves will be selected\');cmds.headsUpMessage( (\'Nurbs Curves will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxCamera = cmds.checkBox('ps_chxCamera', label='Cameras', value=False, align='left', offCommand='print(\'Cameras will not be selected\');cmds.headsUpMessage( (\'Cameras will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Cameras will be selected\');cmds.headsUpMessage( (\'Cameras will be selected\'), verticalOffset=50, time=3.0 )')
    cmds.setParent('..')
    #
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxClusterHandle = cmds.checkBox('ps_chxClusterHandle', label='Cluster Handles', value=False, align='left', offCommand='print(\'Cluster Handles will not be selected\');cmds.headsUpMessage( (\'Cluster Handles will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Cluster Handles will be selected\');cmds.headsUpMessage( (\'Cluster Handles will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxIkHandle = cmds.checkBox('ps_chxIkHandle', label='Ik Handles', value=False, align='left', offCommand='print(\'Ik Handles will not be selected\');cmds.headsUpMessage( (\'Ik Handles will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Ik Handles will be selected\');cmds.headsUpMessage( (\'Ik Handles will be selected\'), verticalOffset=50, time=3.0 )')
    cmds.setParent('..')
    #
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxJoint = cmds.checkBox('ps_chxJoint', label='Joints', value=False, align='left', offCommand='print(\'Joints will not be selected\');cmds.headsUpMessage( (\'Joints will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Joints will be selected\');cmds.headsUpMessage( (\'Joints will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxLight = cmds.checkBox('ps_chxLight', label='Lights', value=False, align='left', offCommand='print(\'Lights will not be selected\');cmds.headsUpMessage( (\'Lights will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Lights will be selected\');cmds.headsUpMessage( (\'Lights will be selected\'), verticalOffset=50, time=3.0 )')
    cmds.setParent('..')
    #
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxLocator = cmds.checkBox('ps_chxLocator', label='Locators', value=False, align='left', offCommand='print(\'Locators will not be selected\');cmds.headsUpMessage( (\'Locators will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Locators will be selected\');cmds.headsUpMessage( (\'Locators will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxSmoothMeshPreview = cmds.checkBox('ps_chxSmoothMeshPreview', label='Smooth Previews', value=False, align='left', offCommand='print(\'Smooth Mesh Previews will not be selected\');cmds.headsUpMessage( (\'Smooth Mesh Previews will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Smooth Mesh Previews will be selected\');cmds.headsUpMessage( (\'Smooth Mesh Previews will be selected\'), verticalOffset=50, time=3.0 )')
    cmds.setParent('..')
    #
    cmds.rowLayout( numberOfColumns=2, columnWidth2=(rowLayout_colWidth-ps_typeButtonOffset, rowLayout_colWidth-ps_typeButtonOffset) )
    ps_chxIntermediateObjects = cmds.checkBox('ps_chxIntermediateObjects', label='Intermediates', value=False, align='left', offCommand='print(\'Intermediate Objects will not be selected\');cmds.headsUpMessage( (\'Intermediate Objects will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Intermediate Objects will be selected\');cmds.headsUpMessage( (\'Intermediate Objects will be selected\'), verticalOffset=50, time=3.0 )')
    ps_chxTransforms = cmds.checkBox('ps_chxTransforms', label='Transforms', value=False, align='left', offCommand='print(\'Transforms will not be selected\');cmds.headsUpMessage( (\'Transforms will not be selected\'), verticalOffset=50, time=3.0 )', onCommand='print(\'Transforms will be selected\');cmds.headsUpMessage( (\'Transforms will be selected\'), verticalOffset=50, time=3.0 )')   
    cmds.setParent('..')
    #
    #ps_deselBTBtn = cmds.button('ps_deselBTBtn', label='Deselect By Type:', width=generalBtnW)
    #
    cmds.button(ps_selBTBtn, edit=True, command=('ps_selectMultiOutliners.ps_selByType(\'select\')'))
    cmds.button(ps_deselBTBtn, edit=True, command=('ps_selectMultiOutliners.ps_selByType(\'deselect\')'))
    cmds.text(label=' ')
    cmds.button(label='Open Select By Type GUI', width=generalBtnW+40, command=('mel.eval("source ps_selectByType; ps_selectByType;")')) 
    cmds.text(label=' ')






    cmds.frameLayout( label='Select % Objects From Selection',width=frameLayW , height=20,enableBackground=True,backgroundColor=[0.1, 0.1, 0.1])
    cmds.setParent('..')
    ps_randomPercBtn = cmds.button('ps_randomPercBtn', label='Select Random #', width=generalBtnW, command='ps_selectMultiOutliners.ps_randomComponentsFraction()')
    cmds.text(label='Select random % of objects from selected')
    cmds.rowLayout( numberOfColumns=3, columnWidth3=(60, 20, 200) )
    ps_percFloatFld = cmds.floatField('ps_percFloatFld', minValue=0.0001, value=50.0, enable=False, maxValue=99.9999, precision=4, step=1.0 )
    cmds.text(label='%')    
    ps_randomChx = cmds.checkBox('ps_randomChx', label='<-- Edit Values', value=False, align='left', offCommand='ps_selectMultiOutliners.ps_randomChxOff()', onCommand='ps_selectMultiOutliners.ps_randomChxOn()')
    cmds.setParent('..')
    ps_randomizeCurrentSelectionBtn = cmds.button('ps_randomizeCurrentSelectionBtn', label = 'Randomize Current Selection', command='ps_selectMultiOutliners.ps_randomizeCurrentSelection()')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')
    cmds.text(label=' ')



    
    
    
    
    ps_fromSelectedEditor = cmds.selectionConnection('ps_fromSelectedEditor', activeList=True )
    ps_fromHighlightedEditor = cmds.selectionConnection('ps_fromHighlightedEditor')
    cmds.editor( ps_highlightedEditor, edit=True, mainListConnection=ps_fromSelectedEditor )
    cmds.editor( ps_highlightedEditor, edit=True, selectionConnection=ps_fromHighlightedEditor )
    # window is done!
    cmds.showWindow( ps_renameMulitOutlinerWdw )
    # reposition the nameField window, docking it
    #if cmds.window('ps_RenameWdw', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('ps_renameMulitOutlinerWdw', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))
    
    
    
    
    
    # script jobs
    ps_selWdwJobNum = cmds.scriptJob( p=ps_renameMulitOutlinerWdw, runOnce=False, event= ["SelectionChanged",("ps_selectMultiOutliners.ps_selChangeScriptCallback(\""+ps_fromSelectedEditor+"\", \""+ps_fromHighlightedEditor+"\")")], protected=True)
    cmds.selectionConnection( ps_fromHighlightedEditor, e=True, addScript=ps_addScriptCallbackFromEditor )
    cmds.selectionConnection( ps_fromHighlightedEditor, e=True, removeScript=ps_removeScriptCallbackFromEditor )




