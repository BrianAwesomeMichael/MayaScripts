import maya.cmds as cmds

def deformerFixer():
    selectedObjects = cmds.ls(sl=True)
    if selectedObjects != None:
        FixRefBrokenDeformer(selectedObjects[0])
    else:
        cmds.error("Please select at least one deformer node.")
        return
     
def FixRefBrokenDeformer(checkDeformer):
    if cmds.objExists(checkDeformer):
        #lets check the output of geo Out's
        outGeoAttr = "outputGeometry"
        origGeoAttr = "originalGeometry"
        inputGeoAttr = "input" 
        try:
            outGeos = cmds.listAttr(checkDeformer, m=True, st=outGeoAttr)
            origGeos = cmds.listAttr(checkDeformer, m=True, st=origGeoAttr)
            inputGeos = cmds.listAttr(checkDeformer, m=True, st=inputGeoAttr)
            origLen = len(origGeos) 
        except:
            cmds.error("Please select at least one deformer node.")
            return

        curOutput=0
        for oGeo in outGeos:
            outputs = cmds.listConnections(checkDeformer+"."+oGeo, d=True,sh=True)
            if outputs != None :
                print (outputs)
                found = False
                #we gotta fix this one.
                #start out by moving all of the inputs if they match the output
                #out = 'pCubeShape1Deformed' 
                for out in outputs:
                    if (out.find("Deformed")!=-1 ):
                        found = True
                        #Refresh the outputs as it may have gone up.
                        origGeos = cmds.listAttr(checkDeformer, m=True, st=origGeoAttr)
                        origLen = len(origGeos)
                        
                        #Lets re-connect things
                        origGeoShape = cmds.listConnections(checkDeformer+".originalGeometry["+str(curOutput)+"]", d=True,sh=True)
                        inputTweak = cmds.listConnections(checkDeformer+".input["+str(curOutput)+"].inputGeometry", d=True,sh=True)
                        cmds.connectAttr(origGeoShape[0]+".outMesh", checkDeformer + ".originalGeometry["+str(origLen) + "]",f=True )
                        
                        #run connections
                        if inputTweak != None:
                            if inputTweak[0] == origGeoShape[0]:
                                cmds.connectAttr(inputTweak[0]+".worldMesh[0]", checkDeformer + ".input["+str(origLen) + "].inputGeometry",f=True )
                            else:
                                cmds.connectAttr(inputTweak[0]+".outputGeometry[0]", checkDeformer + ".input["+str(origLen) + "].inputGeometry",f=True )
                            
                        cmds.connectAttr( checkDeformer + ".outputGeometry["+str(origLen) + "]", out +".inMesh", f=True )
                            
                if found:
                    for out in outputs:
                        if out.find("Deformed") ==-1:
                            #We need an original shape
                            origShape = out + "Orig"
                            try:
                                cmds.connectAttr(origShape+".outMesh", checkDeformer + ".originalGeometry["+str(curOutput) + "]",f=True )
                            except:
                                #orig object probably does not exist.
                                break
                                
                            #find the input tweak for our object
                            newTweak = cmds.listConnections(out+".tweakLocation", s=True,sh=True)
                            if newTweak != None:
                                if newTweak[0] == origShape:
                                    cmds.connectAttr(newTweak[0]+".worldMesh[0]", checkDeformer + ".input["+str(curOutput) + "].inputGeometry",f=True )
                                else:
                                    cmds.connectAttr(newTweak[0]+".outputGeometry[0]", checkDeformer + ".input["+str(curOutput) + "].inputGeometry",f=True )
                            else:
                                cmds.connectAttr(origShape+".worldMesh[0]", checkDeformer + ".input["+str(curOutput) + "].inputGeometry",f=True )
                                
                        
                        
                        
            curOutput+=1

