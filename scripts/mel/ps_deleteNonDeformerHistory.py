import math as math
import random as random
import maya.cmds as cmds# load your python maya commands
import maya.mel  as mel# load your mels

def ps_deleteNonDeformerHistory():
    # this is ideal for deleting extra shape nodes under transforms
    #
    # 1) select any number of transforms
    # 3) run this script:
    #           import ps_deleteNonDeformerHistory            
    #           reload (ps_deleteNonDeformerHistory)          
    #           ps_deleteNonDeformerHistory.ps_deleteNonDeformerHistory()
    #        
    #    
    ignore = ['renderLayer', 'renderLayerManager']
    sel = cmds.ls( fl=True, sl=True, type='transform' )
    size_ = len(sel)   
    if(size_ != 0):        
        #cmds.delete( constructionHistory=True )        
        mel.eval("doBakeNonDefHistory( 1, {\"prePost\" })")
        ios = cmds.ls(intermediateObjects=True, sl=True, dag=True)
        size_ios = len(ios)
        if(size_ios > 0):
            for i in range(0, len(ios)):
                future = cmds.listHistory( ios[i], f=1, af=1 ) # future: downstream
                past = cmds.listHistory( ios[i]) #past: upstream
                #print "future is: "
                #print len(future)
                futLen = len(future)
                #print "past is: "
                #print len(past)
                #print past
                pastLen = len(past)
                for j in range(0,pastLen):
                    for k in range (0, (len(ignore))):
                         if ((cmds.nodeType( past[j] )) == ignore[k]):
                            #print 'hit'
                            #print ignore[k]
                            pastLen -= 1
                if( futLen == 1 and pastLen == 1 ):
                    cmds.delete(ios[i])
                    #print "this will delete: " + ios[i]
    #else:
    #    cmds.confirmDialog( title='Nothing Selected', message='Select more than 0 transforms' )
    #    return   
    return