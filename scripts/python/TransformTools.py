import maya.cmds as cmds
import json
import tempfile


def copyTransform():
    objects = cmds.ls(sl=True,type='transform')
    tmpdir = tempfile.gettempdir() + "/copyTransforms.json"

    copyObjects = []
    for obj in objects:
        tObj={}
        tObj['name'] = obj 
        tObj['x'] = cmds.getAttr(obj+".tx")
        tObj['y'] = cmds.getAttr(obj+".ty")
        tObj['z'] = cmds.getAttr(obj+".tz")

        tObj['rx'] = cmds.getAttr(obj+".rx")
        tObj['ry'] = cmds.getAttr(obj+".ry")
        tObj['rz'] = cmds.getAttr(obj+".rz")

        tObj['sx'] = cmds.getAttr(obj+".sx")
        tObj['sy'] = cmds.getAttr(obj+".sy")
        tObj['sz'] = cmds.getAttr(obj+".sz")

        copyObjects.append(tObj)

    if len(copyObjects)!=0:
        #save out the .json file.
        with open( tmpdir , 'w') as json_file:
            json.dump(copyObjects, json_file)

        cmds.confirmDialog(title='Copy Transform Tools', message='All tranformations selected have been copied. Ready for pasting action!', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
    else:
        cmds.confirmDialog(title='Copy Transform Tools', message='No objects are selected to copy.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')


def applyTransform(obj,data,transforms=True,rotate=True,scale=True):
    if transforms:
        cmds.setAttr(obj+".tx", data['x'])
        cmds.setAttr(obj+".ty", data['y'])
        cmds.setAttr(obj+".tz", data['z'])

    if rotate:
        cmds.setAttr(obj+".tx", data['x'])
        cmds.setAttr(obj+".ty", data['y'])
        cmds.setAttr(obj+".tz", data['z'])

    if scale:
        cmds.setAttr(obj+".tx", data['x'])
        cmds.setAttr(obj+".ty", data['y'])
        cmds.setAttr(obj+".tz", data['z'])

def pasteTransform(useName=False,repeat=True):
    tmpdir = tempfile.gettempdir() + "/copyTransforms.json"
    objects = cmds.ls(sl=True,type='transform')

    with open(tmpdir) as f:
        copyObjects = json.load(f)

    if len(copyObjects)==0:
        cmds.confirmDialog(title='Copy Transform Tools', message='No data to paste from. Please try copy first.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    datacount = 0
    for x in range(0,len(objects)):
        if datacount >= len(copyObjects):
            if not repeat:
                break
            datacount = 0
        
        if useName:
            pass
        else:
            applyTransform(objects[x],copyObjects[datacount])

        datacount+=1

    

    pass

def offsetTransform ( attribute, amount, startingOffset= 0 ):
    objs = cmds.ls(sl=True)
    for x in range (len(objs)) :
        #do the math;
        newAmount = (x*amount)+startingOffset ;
        cmds.setAttr(objs[x]+"."+attribute, newAmount)

def createOffsetTransformWindow ():
    ### THIS IS NOT FINISHED!
    window = cmds.window(title="Offset Transform Tools" , widthHeight=(200,55))
    cmds.columnLayout(adjustableColumn=True)
    cmds.optionMenu( label='Attribute' )
    cmds.menuItem( label='translateX' )
    cmds.menuItem( label='translateY' )
    cmds.menuItem( label='translateZ' )
    cmds.menuItem( label='rotateX' )
    cmds.menuItem( label='rotateY' )
    cmds.menuItem( label='rotateZ' )
    cmds.menuItem( label='scaleX' )
    cmds.menuItem( label='scaleY' )
    cmds.menuItem( label='scaleZ' )
    cmds.floatField()
    cmds.button(label = "Apply Transform")
    cmds.setParent('..')
    cmds.showWindow(window)