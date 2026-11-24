import math as math
import random as random
import maya.cmds as cmds# load your python maya commands
import maya.mel  as mel# load your mels


def ps_deleteHistory():
    # this is ideal for deleting extra shape nodes and history under transforms
    #
    # 1) select any number of transforms
    # 3) run this script:
    #           import ps_deleteHistory            
    #           reload (ps_deleteHistory)          
    #           ps_deleteHistory.ps_deleteHistory()
    #        
    #        
    sel = cmds.ls( fl=True, sl=True, type='transform' )
    size_ = len(sel)   
    if(size_ != 0):    
        print ('History Deleted')
        cmds.headsUpMessage( 'History Deleted' )
        cmds.delete( constructionHistory=True )
        ios = cmds.ls(intermediateObjects=True, sl=True, dag=True)
        size_ios = len(ios)
        if(size_ios > 0): 
            cmds.delete(ios)            
    #else:
    #    cmds.confirmDialog( title='Nothing Selected', message='Select more than 0 transforms' )
    #    return   
    return