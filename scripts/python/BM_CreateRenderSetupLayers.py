#RENDER SETUP IMPORTS
import maya.app.renderSetup.model.override as override
import maya.app.renderSetup.model.selector as selector
import maya.app.renderSetup.model.collection as collection
import maya.app.renderSetup.model.renderLayer as renderLayer
import maya.app.renderSetup.model.renderSetup as renderSetup
import maya.app.renderSetup.views.viewCmds as viewCmds
import maya.app.renderSetup.views.overrideUtils as utils

##MAYA IMPORTS
import maya.cmds as cmds
import maya.mel as mel

##Utility Imports
import json
import string
import os

def findCollectionNode( nodeName , currentNode , pattern = None, filter = None):
    children = currentNode.getChildren()
    node = None
    for child in children:
        if child.name()[:len(nodeName)] == nodeName:
            node = child
        
    if node == None:
        node = currentNode.createCollection(nodeName)
        ss = node.getSelector()
        if pattern != None:
            ss.setPattern(pattern)
        if filter != None:    
            ss.setFilterType(2)

    return node

def createShapeOverrides(collectionName, attrName, val ):
    rs = renderSetup.instance()
    rls = viewCmds.getSelection(renderLayers=True)
    cls = viewCmds.getSelection(collections=True)

    if len(rls)==0 and len(cls) == 0:
        rls.append( rs.getVisibleRenderLayer().name() )
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    for l in rls:
        rl = rs.getRenderLayer(l)
        ##stop if we are on default render layer
        if  rl.name() == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        #Find if we have our Override Nodes
        tc = findCollectionNode( collectionName , rl )

        #Find if we have our shape collection
        sn = findCollectionNode( "ConvertToShapes" , tc , "*", 2)
        try:
            pv = sn.createOverride(attrName,"absOverride")
            pv.setAttributeName(attrName)
            pv.finalize(attrName)
            pv.setAttrValue(val)
        except:
            cmds.confirmDialog(title='Cant create shape override', message='Maya is lame, and even though shape is relative it wont let me create a shape override without 1 shape in the scene.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    for c in cls:
        allLayers = rs.getRenderLayers()

        curlayer = None
        for al in allLayers:
            if al.hasCollection(c):
                tc = al.getCollectionByName(c)
                
                #Find if we have our shape collection
                sn = findCollectionNode( "ConvertToShapes" , tc , "*", 2)
                try:
                    pv = sn.createOverride(attrName,"absOverride")
                    pv.setAttributeName(attrName)
                    pv.finalize(attrName)
                    pv.setAttrValue(val)
                except:
                    cmds.confirmDialog(title='Cant create shape override', message='Maya is lame, and even though shape is relative it wont let me create a shape override without 1 shape in the scene.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                    return


def createTransformOverrides(collectionName, attrName, val ):
    rs = renderSetup.instance()
    rls = viewCmds.getSelection(renderLayers=True)
    
    if len(rls)==0:
        rls.append( rs.getVisibleRenderLayer().name() )
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    for l in rls:
        rl = rs.getRenderLayer(l)
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        #Find if we have our Override Nodes
        tc = findCollectionNode( collectionName , rl )

        pv = tc.createOverride(attrName,"absOverride")
        pv.setAttributeName(attrName)
        pv.finalize(attrName)
        pv.setAttrValue(val)

def createLightOverrides( ):
    rs = renderSetup.instance()
    rls = viewCmds.getSelection(renderLayers=True)

    if len(rls)==0:
        rls.append( rs.getVisibleRenderLayer().name() )
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
    
    for l in rls:
        rl = rs.getRenderLayer(l)
        ##stop if we are on default render layer
        if  rl.name() == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        #Find if we have our Override Nodes
        #tc = findCollectionNode( "Lights" , rl ,"*")

        lOn = findCollectionNode( "LightsOn" , rl )
        lOff = findCollectionNode( "LightsOff" , rl )
        
        pv = lOn.createOverride("LightVisibilityOn","absOverride")
        pv.setAttributeName("visibility")
        pv.finalize("visibility")
        pv.setAttrValue(1)

        pv = lOff.createOverride("LightVisibilityOff","absOverride")
        pv.setAttributeName("visibility")
        pv.finalize("visibility")
        pv.setAttrValue(0)

def GetWorkspace():
        return cmds.workspace( q=True, fn=True)

def BrowseLocationNameBox():
    return cmds.fileDialog2(dir=GetWorkspace(),dialogStyle=1,fileMode=3, cap="Browse for a maya workspace to save asset to.")



def RenameRenderLayers():
    result = cmds.promptDialog(
                title='Rename Layers',
                message='Rename the prefix on your render setup layers.',
                button=['OK', 'Cancel'],
                defaultButton='OK',
                cancelButton='Cancel',
                dismissString='Cancel')

    if result == 'OK':
        text = cmds.promptDialog(query=True, text=True)
        rs = renderSetup.instance()
        
        renderlayers = viewCmds.getSelection(renderLayers=True)
        for layer in renderlayers:
            rl = rs.getRenderLayer(layer)
            if layer.find("_")!= -1:
                name = layer[layer.find("_"):]
            else:
                name = "_" + layer
                
            name = name.rstrip(string.digits)
            rl.setName(text + name)

def sortRenderLayersKey(e):
    return e.name()
    
def sortRenderLayers():
    rs = renderSetup.instance()
    rls = rs.getRenderLayers()
    rls.sort(key=sortRenderLayersKey)
        
    for x in rls:
        rs.detachChild(x)
        
    count = 0
    for x in rls:
        rs.attachChild(count, x)
        count+=1

def createBeautyLayer():
    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/BeautyPass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass


def createAOLayer():
    rs = renderSetup.instance()
    
    #check if we have the AO shader
    if not cmds.objExists("AO_shdr") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechDirtShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    

    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/AO_Pass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createFresnelLayer():
    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("Fresnel_shdr") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechFresnelShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/FresnelPass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createReflectLayer():
    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("Reflect_shdr") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechReflectShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/ReflectPass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createSSSLayer():
    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("SSS_backlight") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechSSS_Shader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/SSS_BacklightPass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createMatteLayer():
    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_Red") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechMatteRedShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_Green") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechMatteGreenShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_Blue") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechMatteBlueShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/MattePass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createDiffuseLayer():

    rs = renderSetup.instance()
    
    #check if we have the black hole shader
    if not cmds.objExists("Diffuse_shdr") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechDiffuseShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/DiffusePass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createUVLayer():
    if not checkRedshift():
        cmds.confirmDialog(title='Use Redshift', message='This layer requires redshift, please make sure it is ready to be used.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    rs = renderSetup.instance()
    
    #check if we have the AO shader
    if not cmds.objExists("UV_Map_Shader") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechUV_MapShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    #check if we have the black hole shader
    if not cmds.objExists("Matte_BlackHole") :
        try:
            mel.eval("source MaterialBuilder.mel")
            mel.eval("createMeditechBlackHoleShader ( ) ;")
        except:
            print ("Can't create shader. Make sure you have MaterialBuilder.mel installed.")
    
    path = os.path.dirname(os.path.abspath(__file__))
    jsonFile = path+"/JSON/UV_Pass.json"

    with open(jsonFile, "r") as file:
        rs.decode(json.load(file), renderSetup.DECODE_AND_RENAME, None)
    pass

def createPlayblastOverrides():
    #Lets set the renderer temporarily.
    curRenderer = cmds.getAttr("defaultRenderGlobals.currentRenderer")
    cmds.setAttr("defaultRenderGlobals.currentRenderer","mayaHardware2", type="string")
    cmds.refresh(f=True)

    rs = renderSetup.instance()
    rls = viewCmds.getSelection(renderLayers=True)
    selectedRL = rs.getVisibleRenderLayer().name()

    if len(rls)==0:
        rls.append( selectedRL )
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
    
    onSelectedRL = False
    for l in rls:
        rl = rs.getRenderLayer(l)
        ##stop if we are on default render layer
        if  rl.name() == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        #Find if we have our Override Nodes
        #tc = findCollectionNode( "Lights" , rl ,"*")
        try:
            if selectedRL == rl.name():
                onSelectedRL = True
            over = rl.createAbsoluteOverride("defaultRenderGlobals", 'currentRenderer')
            over.setAttrValue("mayaHardware2")
            over = rl.createAbsoluteOverride("defaultRenderGlobals", 'imageFormat')
            over.setAttrValue(32)
            over = rl.createAbsoluteOverride("hardwareRenderingGlobals", 'ssaoEnable')
            over.setAttrValue(True)
            over = rl.createAbsoluteOverride("hardwareRenderingGlobals", 'multiSampleEnable')
            over.setAttrValue(1)
            over = rl.createAbsoluteOverride("hardwareRenderingGlobals", 'lightingMode')
            over.setAttrValue(0)
            over = rl.createAbsoluteOverride("hardwareRenderingGlobals", 'renderDepthOfField')
            over.setAttrValue(0)
            over = rl.createAbsoluteOverride("hardwareRenderingGlobals", 'renderMode')
            over.setAttrValue(3)
            if (rl.name().lower().find("matte")!=-1):
                print ("Setting Disabled!")
                over.setSelfEnabled(False)#setSelfEnabled  _setEnabled
                #help(over)

            mel.eval("colorManagementPrefs -e -ovt -ote true;")
            
            melGeneratePreview = cmds.getAttr("defaultRenderGlobals.preMel")
            if melGeneratePreview == None:
                melGeneratePreview=""

            if melGeneratePreview.find("generateAllUvTilePreviews")==-1:
                cmds.setAttr("defaultRenderGlobals.preMel",melGeneratePreview+"source generateUvTilePreview;generateAllUvTilePreviews;", type="string")

        except:
            cmds.confirmDialog(title='Not supported.', message='An error happened while trying to apply the AOV layer.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    if (curRenderer!='arnold' and not onSelectedRL):
        cmds.setAttr("defaultRenderGlobals.currentRenderer",curRenderer, type="string")

    pass


def checkRedshift():
    renderer = cmds.getAttr("defaultRenderGlobals.currentRenderer")
    if renderer != "redshift":
        prompt =cmds.confirmDialog(title='Change Renderer', message='This toolset only supports Redshift. Please switch to redshift.', button=['Okie Dookie'], defaultButton='Okie Dookie', cancelButton='Okie Dookie', dismissString='Okie Dookie')
        if prompt == 'Okie Dookie':
            return False
    return True


def createDepthAOV():
    if not checkRedshift():
        return

    AOVs = cmds.ls(type="RedshiftAOV")

    depthPass = None
    for AOV in AOVs:
        if ( cmds.getAttr(AOV+".name") == "Depth"):
            depthPass = AOV
    
    if depthPass == None:
        defaultImageFormat = cmds.getAttr("redshiftOptions.imageFormat") 
        if (defaultImageFormat==0):
            cmds.setAttr("redshiftOptions.imageFormat",2)
        depthPass = cmds.rsCreateAov(type='Depth')
        try:
            mel.eval("redshiftUpdateActiveAovList();")
        except:
            pass

        cmds.setAttr(depthPass+".name","Depth",type="string")
        cmds.setAttr(depthPass+".enabled",0)
        cmds.setAttr(depthPass+".fileFormat",2)
        cmds.setAttr(depthPass+".pngBits",16)
        cmds.setAttr(depthPass+".useCameraNearFar",0)
        cmds.setAttr(depthPass+".minDepth",0)
        cmds.setAttr(depthPass+".maxDepth",100)
        cmds.setAttr(depthPass+".setEnvironmentRaysToBlack",1)
        cmds.setAttr(depthPass+".filterMode",1)
        cmds.setAttr(depthPass+".depthMode",1)
        

    rs = renderSetup.instance()
    rls = viewCmds.getSelection(renderLayers=True)

    if len(rls)==0:
        rls.append( rs.getVisibleRenderLayer().name() )
        ##stop if we are on default render layer
        if  rls[0] == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
    
    for l in rls:
        rl = rs.getRenderLayer(l)
        ##stop if we are on default render layer
        if  rl.name() == "defaultRenderLayer":
            cmds.confirmDialog(title='Default Render Layer', message='Cant add to default layer, please switch layer to the layer that you want to add the override to.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        #Find if we have our Override Nodes
        #tc = findCollectionNode( "Lights" , rl ,"*")
        try:
            over = rl.createAbsoluteOverride(depthPass, 'enabled')
            over.setAttrValue(True)
        except:
            cmds.confirmDialog(title='Not supported.', message='An error happened while trying to apply the AOV layer.' , button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    pass