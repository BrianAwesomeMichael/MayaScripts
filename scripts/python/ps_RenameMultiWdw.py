#this script is a UI that is meant to streamline the process of 
#giving a custom name to multiple objects in the scene

# usage:
# import ps_RenameMultiWdw
# reload (ps_RenameMultiWdw)
# ps_RenameMultiWdw.ps_RenameMultiWdw()


import maya.cmds as cmds
import maya.mel  as mel
import sys
cmds.progressWindow(endProgress=1)
def ps_buttonCmdRefresh():#this will refresh the window
    import ps_RenameMultiWdw
    if sys.version_info>(3,0):
        ps_RenameMultiWdw.reload (ps_RenameMultiWdw)
    else:
        reload (ps_RenameMultiWdw)
    ps_RenameMultiWdw.ps_RenameMultiWdw()
    #if cmds.window('ps_renameMulitOutlinerWdw', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('ps_renameMulitOutlinerWdw', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))

def ps_replaceSel(i):# this will replace selection down to one object
    fldI = cmds.nameField(("nameFld"+i), object=True, query=True)
    cmds.select(fldI, r=True)

def ps_deselect(i):
    fldI = cmds.nameField(("nameFld"+i), object=True, query=True)
    cmds.select(fldI, d=True)

def ps_createInfoWdw_ps():
    if cmds.window('ps_aboutWindow_RNM', exists=True):
        cmds.deleteUI('ps_aboutWindow_RNM', window=True)
    ps_aboutWindow_RNM = cmds.window('ps_aboutWindow_RNM', title="About: Custom Rename Helper GUI", iconName='About...', widthHeight=(400, 120) )
    cmds.columnLayout( adjustableColumn=True )
    cmds.text( label='\nThis script is meant to streamline the process of giving \n a custom name to multiple '+
                        'objects in the scene.\nIt can also handle selecting and deseleting \n by right-clicking '+
                        'on the input fields and choosing a menu option therein.\n', width=280, align='left')
    cmds.button( label='Close', command=('cmds.deleteUI(\"' + ps_aboutWindow_RNM + '\", window=True)') )
    cmds.setParent( '..' )
    cmds.showWindow( ps_aboutWindow_RNM )
    #ps_valTLC = cmds.window('ps_RenameWdw', query=True, topLeftCorner=True)
    #cmds.window(ps_aboutWindow_RNM, edit=True, width=450, height=150, topLeftCorner=((ps_valTLC[0]+50),(ps_valTLC[1]+50)))

def ps_selectAllChx(objNum):
    ps_selAmount = 0
    ps_indexer = int(objNum)/100
    if int(objNum) > 0:
        cmds.progressWindow(title='Thinking About Selecting Checkboxes', progress=ps_selAmount, status='  Selecting Boxes:', isInterruptable=True )
        for i in range(0,int(objNum)):
            # Check if the dialog has been cancelled
            if cmds.progressWindow( query=True, isCancelled=True ) :
                break
            # Check if end condition has been reached
            if cmds.progressWindow( query=True, progress=True ) >= int(objNum) :
                break  	
            if (i>0):
                if (ps_indexer>0):				
                    if (i%ps_indexer == 0):
                        ps_selAmount += 1
            cmds.checkBox( ('cbx'+str(i+1)), edit=True, value=True)
            cmds.progressWindow( edit=True, progress=ps_selAmount, status=('  Selecting Boxes: ') )     
        cmds.progressWindow(endProgress=1)
   
def ps_deselectAllChx(objNum):
    ps_deselAmount = 0
    ps_indexer = int(objNum)/100
    if int(objNum) > 0:
        cmds.progressWindow(title='Thinking About Deselecting Checkboxes', progress=ps_deselAmount, status='  Deselecting Boxes:', isInterruptable=True )
        for i in range(0,int(objNum)):
            # Check if the dialog has been cancelled
            if cmds.progressWindow( query=True, isCancelled=True ) :
                break
            # Check if end condition has been reached
            if cmds.progressWindow( query=True, progress=True ) >= int(objNum) :
                break  	
            if (i>0):
                if (ps_indexer>0):				
                    if (i%ps_indexer == 0):
                        ps_deselAmount += 1
            cmds.checkBox( ('cbx'+str(i+1)), edit=True, value=False)
            cmds.progressWindow( edit=True, progress=ps_deselAmount, status=('  Deselecting Boxes:') )     
        cmds.progressWindow(endProgress=1)

def ps_selOnlyChx(objNum):
    ps_deselList=[]
    ps_selChx = 0
    ps_indexer = int(objNum)/100
    if int(objNum) > 0:
        cmds.progressWindow(title='Thinking About Checkboxes', progress=ps_selChx, status='  Checking Boxs\' Values:', isInterruptable=True )
        for i in range(0,int(objNum)):
            # Check if the dialog has been cancelled
            if cmds.progressWindow( query=True, isCancelled=True ) :
                break
            # Check if end condition has been reached
            if cmds.progressWindow( query=True, progress=True ) >= int(objNum) :
                break  	
            if (i>0):
                if (ps_indexer>0):				
                    if (i%ps_indexer == 0):
                        ps_selChx += 1
            if (cmds.checkBox( ('cbx'+str(i+1)), query=True, value=True)==0):
                fldI = cmds.nameField(("nameFld"+str(i)), object=True, query=True)
                ps_deselList.append(fldI)
            cmds.progressWindow( edit=True, progress=ps_selChx, status=('  Checking Boxs\' Values:') )     
        cmds.progressWindow(endProgress=1)
        cmds.select(ps_deselList,d=True)

def ps_RenameMultiWdw():
    sel = cmds.ls( sl=True )
    cmds.headsUpMessage( ("User Selected "+str(len(sel))+" Objects"), verticalOffset=50, time=3.0 )
    cmds.refresh()
    if cmds.window('ps_RenameWdw', exists=True):
        cmds.deleteUI('ps_RenameWdw', window=True)
    ps_RenameWdw = cmds.window( 'ps_RenameWdw', title="Name Field List GUI", iconName='Short Name', menuBar=True)
    cmds.menu( label='Edit', tearOff=True )
    cmds.menuItem(label='Refresh Window', command='ps_RenameMultiWdw.ps_buttonCmdRefresh()')
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem( label='Deselect All', command=("cmds.select(cl=True )"))
    cmds.menuItem(label='Select Nth Objects', enable=False)
    cmds.menuItem(label='Deselect Nth Objects', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )
    cmds.menuItem( label='Close Window' , command=('cmds.deleteUI(\'ps_RenameWdw\', window=True)'))
    
    cmds.menu( label='Tool Box', tearOff=True )
    cmds.menuItem(label='Open Mass Rename GUI', command=('ps_selectMultiOutliners.ps_open_WP_Rename()'))
    cmds.menuItem(label='Open Multi-Outliner Select GUI', command=('ps_selectMultiOutliners.ps_buttonCmdRefresh()'))
    # wild card select  : mh_wildcardSel  mel.eval("parent -s -r")
    cmds.menuItem(label='Wildcard Select GUI', command=('mel.eval("mh_wildcardSel")'))
    cmds.menuItem( divider=True )
    cmds.menuItem(label=' ', enable=False)
    cmds.menuItem( divider=True )

    cmds.menu( label='Info', helpMenu=True )
    cmds.menuItem( 'Application..."', label='About...', command=('ps_RenameMultiWdw.ps_createInfoWdw_ps()') )
    
    cmds.scrollLayout('scrlLyt', horizontalScrollBarThickness=40, verticalScrollBarThickness=40)
    cmds.columnLayout('ps_colLyt1')
    cmds.text( label=('\n'+str(len(sel))+' Objects To Rename\n'), width=280, align='center')
    cmds.button('refreshBtn', label='REFRESH', command='ps_RenameMultiWdw.ps_buttonCmdRefresh()', width=279)
    if (len(sel)) > 0:
        ps_amount = 0
        selNum = len(sel)
        ps_indexer = selNum/100
        cmds.progressWindow(title='Progress Window', progress=ps_amount, status='  Building Name Field List GUI:', isInterruptable=True )
        for i in range(0,(len(sel))):
            # Check if the dialog has been cancelled
            if cmds.progressWindow( query=True, isCancelled=True ) :
                break
            # Check if end condition has been reached
            if cmds.progressWindow( query=True, progress=True ) >= selNum :
                break  	
            if (i>0):
                if (ps_indexer>0):				
                    if (i%ps_indexer == 0):
                        ps_amount += 1
            cmds.progressWindow( edit=True, progress=ps_amount, status=('  Building Name Field List GUI:'  ) )     
            # build the UI for the selection window  
            cmds.rowLayout(("ps_nameRowLyt"+str(i)), adj=1, nc=3, cw3=(45,300,250))
            cmds.text(('num'+str(i+1)) , label=(' '+str(i+1)+'. '),align='left')
            cmds.nameField(("nameFld"+str(i)), object=sel[i], width=300,ann="Right Click For More Options")
            cmds.popupMenu( parent=("nameFld"+str(i)))
            cmds.menuItem( label='Deselect', command=("ps_RenameMultiWdw.ps_deselect((\""+str(i)+"\"))"))
            cmds.menuItem( label='Select Just This One', command=("ps_RenameMultiWdw.ps_replaceSel((\""+str(i)+"\"))"))
            cmds.menuItem( label='Move To End', command=("cmds.select((\""+sel[i]+"\"), add=True )"))
            typeOfNode = cmds.nodeType(sel[i])
            cmds.text( label=(" :: "+typeOfNode))
            cmds.setParent( '..' )
        cmds.progressWindow(endProgress=1)
    else:
        cmds.headsUpMessage( 'Select Objects to Rename', time=1.0,verticalOffset=20 )
        cmds.text( label='Nothing is Selected', width=280)
        cmds.text( label='Select Objects to Rename', width=280)
    #this next line watches for selection changes and updates window accordingly.  Also kills job when window UI is deleted because it's parented.
    ps_selWdwJobNum = cmds.scriptJob( p="ps_RenameWdw", runOnce=True, event= ["SelectionChanged",("ps_RenameMultiWdw.ps_buttonCmdRefresh()")], protected=True)
    cmds.showWindow( 'ps_RenameWdw' )
    # reposition the nameField window, docking it
    #if cmds.window('ps_renameMulitOutlinerWdw', exists=True):
    #ps_valTLC = cmds.window('ps_renameMulitOutlinerWdw', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('ps_renameMulitOutlinerWdw', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))
    #only the window width is really important to me to be sized each time.  So I commented "Height" out
    #cmds.window('ps_RenameWdw', edit=True, widthHeight=(320, 500))
    cmds.window('ps_RenameWdw', edit=True, width=(550))
    #if cmds.window('Multi Outliner Rename GUI', exists=True):
    #ps_valTLC = cmds.window('Multi Outliner Rename GUI', query=True, topLeftCorner=True)
    #ps_valWidthOffset = cmds.window('Multi Outliner Rename GUI', query=True, width=True)
    #cmds.window('ps_RenameWdw', edit=True, topLeftCorner=(ps_valTLC[0],(ps_valTLC[1]+ps_valWidthOffset+15)))