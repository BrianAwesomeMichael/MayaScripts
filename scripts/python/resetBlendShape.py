import maya.cmds as cmds

def ResetBlendshapeTarget():
    selection = cmds.ls(sl=True)

    shapeNode = cmds.listRelatives(selection[0], p=True)
    transformNode = cmds.listRelatives(shapeNode, p=True)


    historyNodes = cmds.listHistory(shapeNode, f=True)

    blendShapeParent = None
    blendShapeMesh = None
    envelopes = []
    envelopesValue = [] 

    #grab info
    for history in historyNodes:
        nodeType = cmds.nodeType(history)
        if nodeType == "mesh":
            blendShapeParent = cmds.listRelatives(history,p=True)
            blendShapeMesh = history
        elif cmds.attributeQuery( 'envelope', n=history, ex=True ):
            envelopes.append(history )
            envelopesValue.append(cmds.getAttr(history+".envelope" ) )
            cmds.setAttr(history+".envelope", 0 )

    if blendShapeMesh != None:
        #Lets do it!
        for sel in selection:
            firstNumberSpot = sel.find("[")
            secondNumberSpot = sel[firstNumberSpot:].find(":")
            firstNumber = ""
            secondNumber = ""
                    
            if secondNumberSpot == -1:
                firstNumber = sel[firstNumberSpot+1:sel.find("]")]
                secondNumber = firstNumber
            else:
                firstNumber = sel[firstNumberSpot+1:firstNumberSpot+secondNumberSpot]
                secondNumber = sel[firstNumberSpot+secondNumberSpot+1:sel.find("]")]
            
            for x in range(int(firstNumber),int(secondNumber)+1,1):
                position = cmds.pointPosition(blendShapeMesh+".vtx["+str(x)+"]",l=True)
                cmds.xform(shapeNode[0]+".vtx["+str(x)+"]",os=True,t=position)


    #resetInfo
    for x in range(0,len(envelopes) ):
        cmds.setAttr(envelopes[x]+".envelope", envelopesValue[x] )


    blendParent = cmds.listRelatives(historyNodes[5], p=True)

