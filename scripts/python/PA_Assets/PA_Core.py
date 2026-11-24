##OS IMPORTS
import os
from os.path import join as join_paths
import subprocess
import json
import re
import shutil
import glob
import base64
import sys

##Maya Imports
import maya.OpenMayaUI as omUI
import maya.cmds as cmds
import maya.mel as mel
import maya.app.renderSetup.model.renderSetup as renderSetup

##QT IMPORTS
try:
    import PySide6.QtCore as QtCore
    import PySide6.QtWidgets as QtWidgets
    import PySide6.QtGui as QtGui
    from PySide6 import QtUiTools
except ImportError:
    from PySide2.QtWidgets import *
    from PySide2.QtCore import *
    from PySide2.QtGui import *
    from PySide2 import QtUiTools

###MY SCRIPTS IMPORT
#import PA_Settings_Default

if sys.version_info>(3,0):
    from PA_Assets import PA_Settings_Default
    from PA_Assets import PA_Server
else:
    import PA_Settings_Default
    import PA_Server

import MayaCopyFile as MCF
import SetRelLock as SRL

## INITIALIZED GLOBAL SETTINGS VARIABLES - These are set using PA_Settings_Default.py
currentManagerVersion = "2.2"
artistName = ""
serverLocOn = 1 
assetServerLoc = ""
projectServerLoc = ""
assetLocation = ""
networkFail = 1
networkDrive = ""
getJobNamePath = 1 
jobNamePath = 1
getJobCodePath = 1 
jobCodePath = 2
jobCodeSeperator = 1 
jobCodeSeperatorString = ""
jobCodeSeperatorPath = 0
encodeBase64 = 1

### More settings
CheckTex = 1
BinMaterial = 1
RemoveBind = 1
ExportSets = 1
Lambert1Warn = 1
SubfolderTex = 1
removeUnknown = 1

#  _   _ _   _ _ _ _   _        
# | | | | |_(_) (_) |_(_)___ ___
# | |_| |  _| | | |  _| / -_|_-<
#  \___/ \__|_|_|_|\__|_\___/__/

def SetWorkspace(path):
    previousWorkspace = GetWorkspace()
    try:
        cmds.workspace( path , o=True )
        return True
    except:
        cmds.confirmDialog(title='Set Workspace Error', message=('Could not set your workspace to the current path. ' + path), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        #lets not get this all f*d up now
        try:
            cmds.workspace( previousWorkspace , o=True )
        except:
            pass
        return False

def GetWorkspace():
        return cmds.workspace( q=True, fn=True)
        
def GetObjectName():
    names = cmds.ls(sl=True)
    newName = ""
    if(len(names) != 0):
        newName = names[0]
    return newName

def NewFile():
    if cmds.file(q=True,modified=True):
        prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
        if prompt == 'Cancel':
            return
        
        if prompt == 'Yes':
            if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '':
                multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)" 
                renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                if renderfilePath == None:
                    cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                    return

    try:
        cmds.file(new=True,f=True)
        mel.eval("source brianUtilities.mel;")
        mel.eval("createMeditechFileNew;")
    except:
        cmds.confirmDialog(title='Mel Proc not found.', message='New scene requires a mel script that is not found. Please contact your admin.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

    
def mk_dir_recursive(dir_path):
    if os.path.isdir(dir_path):
        return
    h, t = os.path.split(dir_path)  # head/tail
    if not os.path.isdir(h):
        mk_dir_recursive(h)

    new_path = join_paths(h, t)
    if not os.path.isdir(new_path):
        os.mkdir(new_path)

def IgnorePlugins(plugin):
    if ( plugin == "curveWarp" 
        or plugin == "Type"   
        or plugin == "stereoCamera"  ):
        return True
    else:
        return False

def CleanUpPlugins(Plugins):
    keptData = ""
    count = 0
    if Plugins != None:
        for x in range(0,len(Plugins),2):
            if ( IgnorePlugins(Plugins[x]) != True ):
                if count != 0:
                    keptData += ", "
                count += 1
                keptData += Plugins[x] + " - " + Plugins[x+1]
    return keptData

def checkSeverFailed(path):
    drives = networkDrive.split(";")
    path = path.replace("\\","/")
    mainDrive = path.split("/")

    for drive in drives:
        print (drive + "  " + mainDrive[0] + "\n")
        if drive.lower() == mainDrive[0].lower():
            return True
    
    return False



def defaultShaderNames():
    data = ['lambert', 
    'particleCloud', 
    'shaderGlow', 
    'ShaderfxGameHair', 
    'ShaderfxShader', 
    'StingrayPBS', 
    'VRayAlSurface', 
    'VRayBlendMtl',
    'VRayBumpMtl',
    'VRayCarPaintMtl',
    'VRayFastSSS2Mtl',
    'VRayFlakesMtl',
    'VRayLightMtl',
    'VRayMeshMaterial',
    'VRayMtl',
    'VRayMtl2Sided',
    'VRayMtlGLSL',
    'VRayHair3Mtl',
    'VRayMtlMDL',
    'VRayMtlOSL',
    'VRayMtlRenderStats',
    'VRayMtlWrapper',
    'VRayPluginNodeMtl',
    'VRayPointParticleMtl',
    'VRayScannedMtl',
    'VRaySimbiont',
    'VRaySkinMtl',
    'VRayStochasticFlakesMtl',
    'VRaySwitchMtl',
    'VRayVRmatMtl',
    'anisotropic',
    'bifrostAeroMaterial',
    'bifrostFoamMaterial',
    'bifrostLiquidMaterial',
    'blinn',
    'dx11Shader',
    'hairPhysicalShader',
    'hairTubeShader',
    'layeredShader',
    'oceanShader',
    'phong',
    'phongE',
    'rampShader',
    'shadingMap',
    'useBackground',
    'rsArchitectural',
    'rsCarPaint',
    'rsHair',
    'rsIncandescent',
    'rsMaterial',
    'rsMaterialBlender',
    'rsMatteShadow',
    'rsShaderSwitch',
    'rsSkin',
    'rsSprite',
    'rsSubSurfaceScatter']
    return data



#  _   _ ___          ___ ___  ___ ___   ___             _   _             
# | | | |_ _|  ___   / __/ _ \| _ \ __| | __|  _ _ _  __| |_(_)___ _ _  ___
# | |_| || |  |___| | (_| (_) |   / _|  | _| || | ' \/ _|  _| / _ \ ' \(_-<
#  \___/|___|        \___\___/|_|_\___| |_| \_,_|_||_\__|\__|_\___/_||_/__/


############V1 - - Had different use case.
def GetClientJobFromPath(path,default):
    if getJobNamePath:
        #Lets turn the paths to one direction, and doubles into a single.
        path = path.replace("\\","/")
        path = path.replace("//","/")
        paths = path.split("/")
        return paths[jobNamePath]
    
    return default

def GetClientCodeFromPath(path,default):
    if getJobCodePath:
        #Lets turn the paths to one direction, and doubles into a single.
        path = path.replace("\\","/")
        path = path.replace("//","/")
        paths = path.split("/")
        if jobCodeSeperator:
            pathPart = paths[jobCodePath].split(jobCodeSeperatorString)
            return pathPart[jobCodeSeperatorPath]
        else:
            return paths[jobCodePath]
    
    return default


def FindImageLocation(image,curPath):
    #step 1, is the image a whole path, and does it exist.
    if os.path.exists(image):
        #ITS AN IMAGE!
        return image
    
    #its not an image, so lets try adding our cur path to the image path see if that works.
    if os.path.exists(curPath + "/" + image):
        return curPath + "/" + image

    #oh boy, its neither, so lets return the image as is, until i make a smart method of this working.
    return image

def UpdateProjectNameBox ( targetText ):
    targetText.setText (GetWorkspace())

def BrowseProjectNameBox(targetText,setWorkspace=True):
    directory = cmds.fileDialog2(dir=GetWorkspace(),dialogStyle=1,fileMode=3, cap="Browse for a maya workspace to save asset to.")

    if(setWorkspace):
        if(directory!=None):
            if(len(directory)!=0 ):
                targetText.setText (directory[0])
                SetWorkspace(directory[0])

def AutoSetProject():
    mel.eval("source autoSetProject.mel; autoSetProject;")
    cmds.refresh()
    return GetWorkspace()

def CleanUpName (objectName):
    hasPipe = objectName.rfind("|")
    if(hasPipe!= -1):
        objectName = objectName[hasPipe+1:]
    
    m = re.search(r'\d+$', objectName)

    if m is not None:
        endNum = objectName.rfind(m.group())
        if(endNum!= -1):
            objectName = objectName[:endNum]

    return objectName


def UpdateObjectNameBox(selectedObject, variable):
    objectName = GetObjectName()
    selectedObject.setText (objectName)
    variable = objectName


def ImageBrowse():
    FileFilter="PNG (*.png);;JPEG (*.jpg *.jpeg)"
    imageFile = cmds.fileDialog2(dir=GetWorkspace(),dialogStyle=1,fileMode=1,fileFilter=FileFilter, cap="An Image to represent the asset in its current state.")
    return imageFile


def copyFromClipboard():
    path = os.path.dirname(os.path.abspath(__file__))
    output = subprocess.check_output(path+"\\GrabFromClipboard.exe" , shell=True)
    return output[:len(output)-2]
        

def UpdateImage(imagePath, imageLocation, groupbox=None):
    try: #2 doesnt care, this is more for py3, so we can abandon this line when fully py3
        imagePath=imagePath.decode("utf-8") 
    except:
        pass

    try:
        pixmap = QtGui.QPixmap(imagePath)
        if pixmap.isNull():
            print("Failed to load image:", imagePath)
        w = imageLocation.width()
        h = imageLocation.height()
        #imageLocation.setMinimumSize(50,50)
        #imageLocation.setMaximumSize(300,100)
        if groupbox!=None:
            w=groupbox.width()/2
            h=groupbox.height()

            if w < 300:
                w=300
            if h< 250:
                h=250

            iw = pixmap.width()
            ih = pixmap.height()

            wr = float(w)/float(iw)
            hr = float(h)/float(ih)
            if wr > hr:
                wr = hr
            
            nw = iw*wr
            nh = ih*wr

            imageLocation.setMaximumWidth(nw)
            imageLocation.setMaximumHeight(nh)

        
        pixscaled = pixmap.scaled ( nw,nh, QtCore.Qt.KeepAspectRatio ,QtCore.Qt.SmoothTransformation)

        imageLocation.setPixmap(pixscaled)
        imageLocation.show()
    except Exception as e:
        print("Error:", e)

    return imagePath


def getObjectsPath(path):
    path = path.replace("/","|")
    path = path.replace("\\","|")
    path = "Scene|"+path
    return path


def checkWorkspaceIsValid(workspaceInfo):
    relativePath = "scenes/~Published_Assets/Assets/" 
    fullPath = workspaceInfo.text() + "/" + relativePath

    if not os.path.isdir(fullPath):
        workspaceInfo.setStyleSheet("QLineEdit { background-color : red; }")
        workspaceInfo.setToolTip("Make you have a valid workspace, and there is a scenes/~Published_Assets/Assets inside your workspace.")
        return False
        
    workspaceInfo.setStyleSheet("")
    workspaceInfo.setToolTip("")
    return True

def MakeWorkspaceValid():
    directories = cmds.fileDialog2(dir=GetWorkspace(),dialogStyle=1,fileMode=3, cap="Browse for a maya workspace to save asset to.")
    workspaceInfo = directories[0]
    relativePath = "scenes/~Published_Assets/Assets/"
    shotPath = "scenes/~Published_Assets/Shots/"
    fullPath = workspaceInfo + "/" + relativePath
    fullShotPath = workspaceInfo + "/" + shotPath

    if not os.path.isdir(fullPath) or not os.path.isdir(fullShotPath):
        prompt = cmds.confirmDialog(title='Workspace Path Not Valid', message='Make you have a valid workspace, and there is a scenes/~Published_Assets/Assets inside your workspace. Your current workspace is ' + workspaceInfo + ' Create?', button=['Create Path', 'Browse Workspace','Create Workspace', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
        if prompt == 'Cancel':
            return False
        
        if prompt == 'Create Path':
            mk_dir_recursive(fullPath )
            mk_dir_recursive(fullShotPath)
            SetWorkspace(workspaceInfo)

        if prompt == 'Create Workspace':
            try:
                mel.eval('source brianUtilities.mel; createMeditechWorkspace;')
            except:
                pass

        if prompt == 'Browse Workspace':
            newPath = cmds.fileDialog2(dir=workspaceInfo,cap="Please select a valid workspace.",fm=2)

            if newPath != None:
                fullPath = newPath[0] + "/" + relativePath
                cmds.workspace( newPath, o=True )

                if not os.path.isdir(fullPath):
                    prompt = cmds.confirmDialog(title='Workspace Path Still Not Valid', message='Make you have a scenes/~Published_Assets/Assets inside your workspace. Your current workspace is ' + workspaceInfo + ' Create?', button=['Create Path', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
                    if prompt == 'Cancel':
                        return False
                    
                    if prompt == 'Create Path':
                        mk_dir_recursive(fullPath )
                        mk_dir_recursive(fullShotPath)
                        SetWorkspace(workspaceInfo)
    
    return True



def UpdateAssetList( comboBox , workspaceInfo , versionBox=None , lookForTool = False ):
    relativePath = "scenes/~Published_Assets/Assets/" 
    fullPath = workspaceInfo.text() + "/" + relativePath

    if not checkWorkspaceIsValid(workspaceInfo):
        return
        
    comboBox.clear()
    comboBoxItems = []

    for dirname, dirnames, filenames in os.walk(fullPath):
        # print path to all subdirectories first.
        for subdirname in dirnames:
            if subdirname != 'Old':
                curDirectory = dirname + "/" + subdirname
                jsonFile = "/" + subdirname +".json"

                if os.path.isfile(curDirectory+jsonFile):
                    assetName = curDirectory[len(fullPath):]
                    comboBox.addItem(assetName)
                    comboBoxItems.append(assetName)

    data = None

    for i in range(0 ,len(comboBoxItems)  ):
        items = cmds.ls( getObjectsPath(comboBoxItems[i]) )
        if len(items)!= 0:
            data = GetAndReadUpdatedAssetJson(comboBoxItems[i], workspaceInfo.text(), versionBox,True)
            comboBox.setCurrentIndex(i)
            pass

    if data == None:
        data = GetAndReadUpdatedAssetJson(comboBox.currentText(), workspaceInfo.text(), versionBox,True)

    return data
    
def GetAndReadUpdatedAssetJson(text,workspaceInfo, versionBox=None,UpdateVersion=False):
    relativePath = "scenes/~Published_Assets/Assets/"
    fullPath = workspaceInfo + "/" + relativePath

    ##get AssetName
    assetName = text[text.rfind("/"):]

    ##Here is the final file.
    jsonFile = fullPath + "/" + text + "/" + assetName +".json"

    ##or was that the final full file... dun dun... ugh... now look for versions.
    if versionBox != None:
        if UpdateVersion:
            versionBox.clear()
            versionBox.addItem("Latest")

            oldFilePath = fullPath + "/" + text + "/Old"
            if os.path.exists(oldFilePath):
                fileCount = abs(len(os.listdir(oldFilePath)) / 3)
                for i in range(int(fileCount),0,-1):
                    versionBox.addItem(str(i))
    

    #This if is to find the versions file.
    if versionBox != None:
        versionText = versionBox.currentText()
        if versionText != "" or versionText != "Lastest":
            #Lets look for a version number.
            newJason = fullPath + "/" + text + "/Old" + assetName + "_V" + versionText +".json"

            if os.path.isfile(newJason):
                jsonFile = newJason

    data={}
    try:
        with open(jsonFile) as f:
            data = json.load(f)
    except:
        pass

    return data
        
def defaultTagList(tagButton):
    tagButton.addItem('-- Select a tag --')
    tagButton.addItem('Valve')
    tagButton.addItem('Device')
    tagButton.addItem('Stent')
    tagButton.addItem('Heart')
    tagButton.addItem('Bones')
    tagButton.addItem('Muscles')
    tagButton.addItem('Character')
    tagButton.addItem('Male')
    tagButton.addItem('Female')

def updateTagWithItem(tagTextBox,tagButton):
    curText = tagButton.currentText()
    curTagText = tagTextBox.text()
    if curText == '-- Select a tag --':
        return

    if curTagText == '':
        curTagText = curText
    else:
        curTagText = curTagText + "," + curText
    
    tagTextBox.setText(curTagText)


def renameNodeWithAssetName(name,assetName):
    findName = name.rfind(assetName)
    if findName == -1 and name != "lambert1" and name != "standardSurface1":
        if cmds.objExists(name):
            return cmds.rename(name, name+'_'+ assetName)

    return name

#    _   ___ ___ ___ _____   ___   ___   _____ 
#   /_\ / __/ __| __|_   _| / __| /_\ \ / / __|
#  / _ \\__ \__ \ _|  | |   \__ \/ _ \ V /| _| 
# /_/ \_\___/___/___| |_|   |___/_/ \_\_/ |___|

def AddTexturesToSubfolder(assetName):
    if SubfolderTex:
        SRL.moveIntoSubfolder(assetName)

def CheckTexturesLocation():
    if CheckTex:
        SRL.CheckFiles()

def removeMentalRayandUnknownNodes():
    if removeUnknown:
        #oldLayers = cmds.ls(type="renderLayer")
        #realLayers = cmds.editRenderLayerGlobals(q=1, crl=1)

        #for ol in oldLayers:
        #    if ol not in realLayers:
        #        cmds.delete(ol)

        try:
            unknownNodes = cmds.select(cmds.ls(type="unknown"),r=True)
            cmds.delete(unknownNodes)
        except:
            pass

        try:
            cmds.unknownPlugin("Mayatomr", remove=True)
        except:
            pass


def CheckForLambert1():
    if Lambert1Warn:
        pass

def AddMaterialsToOrganizedBin(assetName, object):
    textureNodes = []
    warnedLambert = False
    if (BinMaterial):
        name = assetName + "_Bin"
    
        alreadyUsedNodes=[]
        tmpObj = cmds.ls(object,l=True)
        fullPathObject=tmpObj[0]

        #grab the shading networks.
        SGs = cmds.ls(type="shadingEngine")
        for sg in SGs:
            if sg != None:
                for sg in SGs:
                    geometry = cmds.sets(sg,q=True)
                    if geometry != None:
                        for geo in geometry:
                            objLong = cmds.ls(geo,l=True)
                            if objLong!=None and len(objLong) > 0:
                                if objLong[0][:len(fullPathObject)] == fullPathObject:
                                    #check Lambert
                                    if (sg == "initialShadingGroup"):
                                        if Lambert1Warn and not warnedLambert:
                                            warnedLambert = True
                                            lamberts = '\n'.join(geometry)
                                            print ("LAMBERT SHADED: " + lamberts)
                                            prompt = cmds.confirmDialog(title='Geometry nodes have lambert1 or surfaceShader1.', message='Lambert1 or surfaceShader1 on geo can create problems due to the default SG group.  It is highly recommended to have even temporary matrials on your objects to prevent referencing errors.', button=['Continue','Cancel'], defaultButton='Continue', cancelButton='Cancel', dismissString='Cancel')
                                            
                                            if prompt == 'Cancel':
                                                return True

                                    attributes = [".surfaceShader",".volumeShader",".displacementShader",".rsDisplacementShader",".rsBumpmapShader",".rsEnvironmentShader",".rsPhotonShader",".rsShadowShader",".rsVolumeShader",".rsSurfaceShader"]

                                    materialEditor=[]
                                    for a in attributes:
                                        try:
                                            tmpObjects = cmds.listConnections(sg+a)
                                            if tmpObjects != None:
                                                materialEditor+=tmpObjects
                                        except:
                                            pass#probably doesnt have redshift.
                                        
                                    materialEditor = list(set(materialEditor))
                                    
                                    #materialEditor = cmds.listConnections(sg,s=True)
                                    if materialEditor != None:
                                        for Mat in materialEditor:
                                            if  ( cmds.nodeType(Mat) != 'lightLinker' and
                                                cmds.nodeType(Mat) != 'materialInfo' and
                                                cmds.nodeType(Mat) != 'partition' and
                                                cmds.nodeType(Mat) != 'materialOverride' and
                                                cmds.nodeType(Mat) != 'transform' and
                                                cmds.nodeType(Mat) != 'groupId'):
                                                shaderForABin = cmds.listHistory(Mat)
                                                if shaderForABin != None:
                                                    for shade in shaderForABin:
                                                        cmds.binMembership(shade,add=name)
                                                        foundNodeAlready=False
                                                        for node in alreadyUsedNodes:
                                                            if node == shade:
                                                                foundNodeAlready=True
                                                        if cmds.nodeType(shade) == 'file' and not foundNodeAlready :
                                                            textureNodes.append( shade )
                                                            textureNodes.append( cmds.getAttr(shade+".fileTextureName") )
                                                        alreadyUsedNodes.append(shade)
                                                        #print ("Shader:"+ shade)
                                                        cmds.refresh(f=True)
                                            cmds.refresh(f=True)
                                    break

        if alreadyUsedNodes != None:
            alreadyUsedNodes=list(set(alreadyUsedNodes))
            for node in alreadyUsedNodes:
                if  ( cmds.nodeType(node) != 'lightLinker' and
                    cmds.nodeType(node) != 'materialInfo' and
                    cmds.nodeType(node) != 'partition' and
                    cmds.nodeType(node) != 'materialOverride' and
                    cmds.nodeType(node) != 'transform' and
                    cmds.nodeType(node) != 'groupId'):
                    renameNodeWithAssetName(node,assetName)

    #return textureNodes
    return False

def RemoveBindPose(object):
    if (RemoveBind):
        dagPoses = cmds.ls(type='dagPose')

        for dag in dagPoses:
            connectedObjects = cmds.listConnections(dag, s=True,type='transform')
            if connectedObjects != None:
                for obj in connectedObjects:
                    longName = cmds.ls(obj, l=True)
                    if longName[0][:len(object)] != object:
                        connections = cmds.listConnections(longName[0], c=True,p=True,type='dagPose')
                        if connections != None:
                            for i in range(0,len(connections),2):
                                cmds.disconnectAttr(connections[i],connections[i+1])


def FindConnectedSelectionSets(nameOfAsset):
    if (ExportSets):
        objs = cmds.listRelatives(nameOfAsset,c=True)
        sets = cmds.ls(sets=True)

        for set in sets :
            if set != "defaultLightSet" and set != "defaultObjectSet" and set != "initialParticleSE" and set != "initialShadingGroup" :
                setObj = cmds.sets(set,q=True)
                found = False
                if setObj != None:
                    for obj in objs:
                        if not found:
                            for sobj in setObj:
                                if obj ==sobj:
                                    found = True
                                    #Lets find out the default name, and if it has a default name, rename it to the asset.
                                    nodeName = cmds.nodeType (set)
                                    if nodeName.lower() == set[:len(nodeName)].lower():
                                        set = cmds.rename(set, nameOfAsset + "_" + nodeName + '#' );
                                    
                                    ##REDSHIFT SUCKS - I gotta base it off of one of these 
                                    redshiftNodes = ["rsObjectId", "rsMeshParameters", "rsVisibility", "rsMatteParameters"]
                                    
                                    for redNodes in redshiftNodes:
                                        if redNodes.lower() == set[:len(redNodes)].lower():
                                            set = cmds.rename(set, nameOfAsset + "_" + redNodes + '#' );
                                            
                                    cmds.select(set,add=True,ne=True)

def renameFiles(data):
    originalName = data['asset_name']

    result = cmds.promptDialog(
		title='Rename Object',
		message='Enter New Asset Name:',
		button=['OK', 'Cancel'],
		defaultButton='OK',
		cancelButton='Cancel',
		dismissString='Cancel')

    if result == 'OK':
	    newResultName = cmds.promptDialog(query=True, text=True)
    else:
        return None

    try:
        newName = cmds.rename(originalName,newResultName )
    except:
        cmds.confirmDialog(title='Asset Not Found!', message='The original asset name could not be found. Please make sure it is named correctly.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return None

    #rename files.
    ## Alright we need to copy the working file over.
    origFile = data['asset_file_location'] + "/" + data['asset_file_name']

    ####Grab the asset files.
    relativePath = "scenes/~Published_Assets/Assets/"
    fullpath = data['asset_file_location'] + "/" + relativePath + data['asset_type'] + "/"
    origPath =  fullpath + data['asset_name'] 
    newPath =  fullpath + newName

    if os.path.isdir(origPath):
        for root, directory, filenames in os.walk(origPath):
            for name in filenames:
                file_path = os.path.join(root,name)
                newtempFile = os.path.join(root,name.replace(data['asset_name'],newName))
                os.rename(file_path, newtempFile)

        #rename base directory.
        os.rename(origPath, newPath)

    #rename data elements.
    data['asset_name'] = newName
    data['asset_image'] = data['asset_image'].replace(originalName,newName)

    ##Make Sure the asset name and image are updated if we fail.
    #save out the .json file.
    with open( newPath +"/"+newName +".json", 'w') as json_file:
        json.dump(data, json_file)

    #add a check for the name.
    return data

def ExportData ( data , existing , copyFile=False ):
    ##Lets check if were saving to a network location.
    if networkFail == 1 and not encodeBase64 == 1:
        if not checkSeverFailed(data["asset_file_location"]) :
            cmds.confirmDialog(title='Asset Not on Network Drive', message='This is set to fail if you are not publishing to our network drives. This is so that the Asset server can see your images you upload. Uncheck if you are not updating the image, but it is prefered if you publish this to a shared network drive location.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    ##Select Asset for exporting
    if artistName != "":
        data['asset_artists'] = artistName
    else:
        cmds.confirmDialog(title='Unknown Artist.', message='Please fill out your (First Last) name in the settings box.  We like knowing who built things.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    try:
        asset = cmds.select(data['asset_name'])
    except ValueError:
        cmds.confirmDialog(title='Object not Found.', message='Object name doesn\'t match. Make sure the Object is updated in Name Your Asset selection, or that you have the correct asset selected. If there is a pipe "|" in the name make sure the name is unique. Then pipe will be removed upon update.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    #Find out where this is at in our org.
    path = cmds.ls(l=True,selection=True)
    startIndex = path[0].find("Scene|")
    endIndex = path[0].rfind("|")
    

    #good ole error checking
    if (startIndex == -1 or endIndex == -1 or endIndex == 6):
        cmds.confirmDialog(title='Object not Organized.', message='Object MUST be in one of the scene groups for organization.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return
    
    #grab our organization
    organization = path[0][startIndex+6:endIndex]

    #find our root object.
    startIndex = organization.find("|")
    category = organization[:startIndex]

    #fix our root if needed.
    if (startIndex==-1):
        category = organization

    #Apply to Json file.
    data["asset_type"] = category

    if copyFile:
        curtemploc = cmds.file(q=True,sn=True)
        curtempPath = curtemploc[:len(data["asset_file_location"])]
        if curtempPath != data["asset_file_location"]:
            multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
            newfilePath = cmds.fileDialog2(dir=data["asset_file_location"],cap="Please save your scene in the new workspace.",fileFilter=multipleFilters,fm=0)
            if newfilePath == None:
                cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                return

    #Make sure we have our published directorie created.
    mk_dir_recursive(data["asset_file_location"] + "/" + "scenes/~Published_Assets/Assets/" )

    #Figure out our path.
    relativePath = "scenes/~Published_Assets/Assets/" + organization.replace("|","/") + "/" + data["asset_name"]
    relativeFile = relativePath + "/" + data["asset_name"]
    relativeMaya = relativeFile + ".mb"
    relativeJSON = relativeFile + ".json"
    relativeImage = relativeFile + ".png"
    
    ##Export Current File
    fullpath = data["asset_file_location"] + "/" + relativeMaya
    #Save the image to location.

    newImagePath = data["asset_file_location"] + "/" + relativeImage
    
    curImageFullPath = "" # does not exist.
    if 'asset_image' in data:
        ##check if the path is already a full path. - this happens with new images, or old asset manager.
        
        if os.path.exists(data['asset_image']):
            curImageFullPath = data['asset_image']
        else:
            curImageFullPath = data["asset_file_location"] + "/" + data['asset_image']
    
    #Does file exist??
    fileExists = os.path.isfile(fullpath)

    #grab our file name, and workspace
    curFile = cmds.file(q=True,sn=True)
    if curFile == "":
        cmds.confirmDialog(title='Original File Scene', message='You must have an original file scene. Please save the scene in an appropriate folder.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return
    
    #Add original file data to your category.
    data["asset_file_name"] = curFile[len(data["asset_file_location"])+1:]
    data['asset_software'] = cmds.about(iv=True)
    data['asset_plugins'] = CleanUpPlugins(cmds.pluginInfo(q=True,pu=True))

    if not 'asset_file_version' in data:
        data['asset_file_version'] = 1
    else:
        data['asset_file_version'] = data['asset_file_version'] + 1
    

    ##Do some checking make sure user is okay with this.
    CheckTexturesLocation()

    #New Asset users confirm.
    if (not fileExists and not existing ):
        prompt = cmds.confirmDialog(title='Export New Asset?', message='Are you sure you want to export this asset?', button=['Ok','No'], defaultButton='Ok', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return

    #New Asset users shouldnt be exporting.
    if (fileExists and not existing ):
        cmds.confirmDialog(title='Object already exists!', message='This is to create new Assets. Please use export existing Asset.  If you wanted a variant of an asset use save varient in the Export Existing Asset section.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return
    
    #Warn existing Asset users if somehow the file does not exist.
    if (not fileExists and existing ):
        print (fullpath)
        prompt = cmds.confirmDialog(title='Create file varient?', message='The exported name does not exist, should I make a new varient?', button=['Ok','No'], defaultButton='Ok', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return

    #Warn existing Asset users.
    if (fileExists and existing ):
        prompt = cmds.confirmDialog(title='Update existing file?', message='Update the referenced file with currently selected options?', button=['Ok','No'], defaultButton='Ok', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return

    ##Find the group this belongs in
    ##print data["asset_file_location"] + "/" + relativePath
    
    #Make sure we have our directories
    mk_dir_recursive(data["asset_file_location"] + "/" + relativePath )

    #Find connected files here

    #Check for external bind poses - bastards. - make sure they are only connected to our group.
    removeMentalRayandUnknownNodes()
    RemoveBindPose(path[0])
    shouldCancel = AddMaterialsToOrganizedBin(data['asset_name'],path[0]) ##data['textureFiles'] =  removed texture files linking.

    if shouldCancel:
        return
    
    AddTexturesToSubfolder(data['asset_name'])

    ##Do Required things to export file
    parentObject = cmds.listRelatives(data['asset_name'],parent=True,fullPath=True)
    cmds.parent(data['asset_name'],world=True)
    unparentedObject = cmds.ls(selection=True)

    if(fileExists):
        #create or check if theres an old folder
        oldFolder = data["asset_file_location"] + "/" + relativePath +"/Old"
        mk_dir_recursive(oldFolder)

        fileCount = data['asset_file_version'] -1

        #grab that versions .json file.
        oldData={}
        try:
            with open(data["asset_file_location"] + "/" + relativeJSON) as f:
                oldData = json.load(f)
                if not 'asset_manager_version' in oldData:
                    oldData = PA_Settings_Default.updateV1JsonToV2 (oldData)
        except:
            pass

        oldData['asset_image'] = oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".png"

        if curImageFullPath != newImagePath:
            MCF.MayaMoveFile(data["asset_file_location"] + "/" + relativeImage, oldData['asset_image'])
            #shutil.move(data["asset_file_location"] + "/" + relativeImage, oldData['asset_image'])
        else:
            MCF.MayaCopyFile(data["asset_file_location"] + "/" + relativeImage, oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".png")
            #shutil.copy2(data["asset_file_location"] + "/" + relativeImage, oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".png")

        oldData['asset_file_version'] = fileCount
        oldData['asset_image'] = oldData['asset_image'][len(data["asset_file_location"]):] # To get a relative file path

        #shutil.move(data["asset_file_location"] + "/" + relativeJSON, oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".json")
        MCF.MayaMoveFile(fullpath, oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".mb")
        #shutil.move(fullpath, oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".mb")

        #save out the .json file.
        with open( oldFolder + "/" + data["asset_name"] + "_V" + str(fileCount) + ".json", 'w') as json_file:
            json.dump(oldData, json_file)

    data['base64_image'] = ""

    #Save out the image
    if (curImageFullPath != "" ):
        print('\n curImage:')
        print (curImageFullPath)
        if (os.path.isfile(curImageFullPath)):
            if curImageFullPath != newImagePath:
                MCF.MayaCopyFile(curImageFullPath , newImagePath)
                #shutil.copy2(curImageFullPath , newImagePath)

            #Update the image location in our .json
            data['asset_image'] = str(relativeImage.replace("\\","/").encode("UTF-8"))
            if sys.version_info>(3,0):
                data['asset_image'] = relativeImage.replace("\\","/")

            if encodeBase64 == 1:
                with open(curImageFullPath,'rb') as png:
                    data['base64_image'] = base64.b64encode(png.read())
        else:
            cmds.confirmDialog(title='Image not found.', message='In order to find assets on our website, an image is required. The updated source image could not be found.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
    else:
        cmds.confirmDialog(title='Image not found.', message='In order to find assets on our website, an image is required.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    
    #Select the hiarchy of our object - so we can get sets exported as well.
    FindConnectedSelectionSets(unparentedObject[0])

    cmds.file(fullpath,es=True,force=True,type="mayaBinary",options="v=0;",pr=True,shader=True)
    data["asset_file_size"] = round(os.path.getsize(fullpath) / 1024 / 1024 ,2 )  ##kb -> MB

    if sys.version_info>(3,0):
        #we gotta check if files are bytes strings.
        if not isinstance(data['asset_image'], str):
            data['asset_image'] = data['asset_image'].decode('UTF-8')

        if not isinstance(data['base64_image'] ,str):
            data['base64_image'] = data['base64_image'].decode('UTF-8')
    
    #save to our asset server if we have it.
    if serverLocOn:
        if not checkSeverFailed(data["asset_file_location"] + data['asset_image']) and data['base64_image'] == "":
            cmds.confirmDialog(title='Network Error!!', message='The image selected for the asset will not be uploaded as it can not be seen from the sever. Please make sure your on a network drive.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

        newJson = PA_Server.SendData ( assetServerLoc , data )
        if newJson[:len("error")].lower() == "error":
            cmds.confirmDialog(title='Server Error!', message='Error Connecting to the Server.  Asset is still saved locally. The server error is below: \n\n' + newJson, button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            ourLogFile = data["asset_file_location"] + "/"  + 'log.log'
            print (ourLogFile)
            print ("\n\n" + newJson + "\n\n")
            f = open(ourLogFile, "w+")
            f.write (newJson)
            f.close()
        else:
            #convert to json for new data.
            try:
                data = json.loads(newJson)
            except:
                cmds.confirmDialog(title='Server Error!', message='Error Connecting to the Server.  Asset is still saved locally. The server error is below: \n\n' + newJson, button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                ourLogFile = data["asset_file_location"] + "/"  + 'log.log'
                print (ourLogFile)
                print ("\n\n" + newJson + "\n\n")
                f = open(ourLogFile, "w+")
                f.write (newJson)
                f.close()

    #save out the .json file.
    with open( data["asset_file_location"] + "/" + relativeJSON, 'w') as json_file:
        json.dump(data, json_file)

    #UNDO Requried Things
    cmds.parent(unparentedObject,parentObject)

    #Sucess!!
    if existing:
        cmds.confirmDialog(title='Successful!', message='Successfully updated an Asset!', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return True
    else:
        cmds.confirmDialog(title='Successful!', message='Successfully created an Asset!', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return True

    
#  ___ __  __ ___  ___  ___ _____     _   ___ ___ ___ _____ ___ 
# |_ _|  \/  | _ \/ _ \| _ \_   _|   /_\ / __/ __| __|_   _/ __|
#  | || |\/| |  _/ (_) |   / | |    / _ \\__ \__ \ _|  | | \__ \
# |___|_|  |_|_|  \___/|_|_\ |_|   /_/ \_\___/___/___| |_| |___/

def ImportAsset ( text, data , workspaceInfo , Reference ): 
    #Find our Asset.
    relativePath = "scenes/~Published_Assets/Assets/"
    fullPath = relativePath
        
    ##get AssetName
    assetName = text[text.rfind("/")+1:]
    
    ##Here is the final file.
    relFile = fullPath + "/" + text + "/" + assetName + ".mb"
    mayaFile = workspaceInfo + "/" + relFile
    
    if not 'asset_file_version' in data:
        data['asset_file_version'] = 0

    ##Version file for testing.
    testFile = workspaceInfo + "/" + fullPath + "/" + text + "/Old" + assetName +"_V" + str(data['asset_file_version']) + ".mb"

    if os.path.isfile(testFile):        
        if Reference:
            cmds.confirmDialog(title='Cant Reference Old Version.', message='You cant reference an old version. If you need to use that version - import, and then export as a variant.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        else:
            prompt = cmds.confirmDialog(title='Import Old Version.', message='Your about to import an old version of this asset. Proceed?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
            if prompt == 'Yes':
                mayaFile = testFile
            else:
                return

    if Reference:
        fileNodes = cmds.file(relFile,r=True,force=True,ignoreVersion=True,loadReferenceDepth="all",type="mayaBinary",shd=["displayLayers"],mergeNamespacesOnClash=True,rnn=True,namespace=assetName+"#",options="v=0;p=17;f=0")
    else:
        fileNodes = cmds.file(mayaFile,i=True,force=True,type="mayaBinary",ignoreVersion=True,rdn=True,rnn=True,rpr="",options="v=0;",pr=True,shader=True)

    objectLocation = text.split("/")
    ObjectsCreated = "Scene"

    #Make sure our scene group exists
    if not cmds.objExists(ObjectsCreated):
        cmds.group(em=True, name=ObjectsCreated)
    
    for obj in range(0,len(objectLocation)-1):
        newObject = ObjectsCreated + "|" + objectLocation[obj]

        if not cmds.objExists(newObject):
            cmds.group(em=True, parent=ObjectsCreated, name=objectLocation[obj])
        
        ObjectsCreated = newObject

    #Find our root parent Node
    parentNode = ""
    for obj in fileNodes:
        if cmds.nodeType(obj) == 'transform':
            if cmds.listRelatives(obj, p=True) == None:
                parentNode = obj
                break
    
    cmds.parent(parentNode,ObjectsCreated)

def CopyAssetToCurrentProject(text,data,workspace,copyOrig=False,copyAsset=False):
    ## Alright we need to copy the working file over.
    origFile = data['asset_file_location'] + "/" + data['asset_file_name']
    newFile = workspace + "/" + data['asset_file_name']

    ####Grab the asset files.
    relativePath = "scenes/~Published_Assets/Assets/"
    origPath = data['asset_file_location'] + "/" + relativePath
    newPath = workspace + "/" + relativePath
    
    ##get AssetName
    assetName = text[text.rfind("/")+1:]
    
    ##Here is the final files
    mayaFile = origPath + "/" + text + "/" + assetName 
    newMayaFile = newPath + "/" + text + "/" + assetName 

    if copyAsset:
        #Now to check if the files exist
        if ( not os.path.isfile(mayaFile+".mb") ):
            cmds.confirmDialog(title='Cant find original published file', message='Cant find the published file.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return

        #Now to check if the json exist
        if ( not os.path.isfile(mayaFile+".json") ):
            cmds.confirmDialog(title='Cant find original published file Data', message='Cant find the data of the original File.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return

        #Now to check if the png exist
        if ( not os.path.isfile(mayaFile+".png") ):
            cmds.confirmDialog(title='Cant find original published file', message='Cant find the Image of the original file.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return

        #I only care if the maya asset exists
        if ( os.path.isfile(newMayaFile+".mb") ):
            prompt =cmds.confirmDialog(title='Asset Exists!!', message='Asset exists with the same name in workspace already. Overwrite?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
            if prompt == 'No':
                return
            elif prompt =='Yes':
                pass
        
    if copyOrig:
        #check if the original file exists
        if ( not os.path.isfile(origFile) ):
            prompt =cmds.confirmDialog(title='Cant find original file', message='Cant find the original working file to copy over, continue and just copy the asset files?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
            if prompt == 'No':
                return
            elif prompt =='Yes':
                pass


    if copyAsset:
        ##I guess we can finally start our copying!
        if (not os.path.isdir(newPath + "/" + text + "/")) :
            os.makedirs(newPath + "/" + text + "/")
        
        try:
            MCF.MayaCopyFile(mayaFile+".mb" , newMayaFile+".mb")
            #shutil.copy2(mayaFile+".mb" , newMayaFile+".mb")
            ##shutil.copy2(mayaFile+".json" , newMayaFile+".json") #We will create one below
            MCF.MayaCopyFile(mayaFile+".png" , newMayaFile+".png")
            #shutil.copy2(mayaFile+".png" , newMayaFile+".png")
        except:
            cmds.confirmDialog(title='Error Copying Asset Files', message='There was an unknown error in copying the files.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return

    if copyOrig:
        if (not os.path.isdir( newFile[:newFile.rfind("/")] ) ) :
            os.makedirs(newFile[:newFile.rfind("/")])
        
        try:
            MCF.MayaCopyFile(origFile , newFile)
            #shutil.copy2(origFile , newFile)
        except:
            cmds.confirmDialog(title='Error Copying Files', message='There was an unknown error in copying the original file.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return

    if copyAsset:
        ##Update some data!
        if assetLocation == workspace:
            data['asset_job_code'] = "Asset"
            data['clientname'] = "Common"
        else:
            data['asset_job_code'] = GetClientCodeFromPath(newPath,"")
            data['clientname'] = GetClientJobFromPath(newPath,"")
        data['asset_file_location'] = workspace
        data['asset_child_id'] = data['id']
        data['asset_file_version'] = 0 #reset

        if copyOrig:
            data['id'] = "" # clear out for when we publish it again.

        #save out the .json file.
        with open( newMayaFile+".json", 'w') as json_file:
            json.dump(data, json_file)

    cmds.confirmDialog(title='Success!!', message='SUCCESSFUL!!\nCopied over a new asset. This asset is linked to the old asset. Export using export existing data to keep the link. If you copied the original file over, remember to use Set Rel Lock to copy the textures.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')

    return data
        
    

def CopyShotsToCurrentProject(origWorkspace,workspace):
    newWorkspace = workspace.text()
    relativePath = "scenes/~Published_Assets/Assets/" 
    fullPath = newWorkspace + "/" + relativePath

    if not checkWorkspaceIsValid(workspace):
        isValid = MakeWorkspaceValid()
        if not isValid:
            cmds.confirmDialog(title='Set Valid Workspace', message='Please select a valid workspace to continue.', button=['ok'], defaultButton='ok', cancelButton='ok', dismissString='ok')
            return
    else:
        SetWorkspace(newWorkspace)

    #okay, we are doing this. Lets grab all reference nodes.
    refNodes = cmds.ls(type="reference")

    nodeInfo = SRL.getNodeInfo(refNodes)
    SRL.setRelLocAndCopyOverride(nodeInfo, False, False, False,False)

    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
    renderfilePath = cmds.fileDialog2(dir=newWorkspace,cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
    if renderfilePath == None:
        cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    cmds.file(rename=renderfilePath[0])
    cmds.file(save=True) 
    
    

def createAsset(data,text):
    workspace = GetWorkspace()

    #Find our Asset.
    relativePath = "scenes/~Published_Assets/Assets/"
    fullPath = relativePath
        
    ##get AssetName
    assetName = text[text.rfind("/")+1:]
    
    ##Here is the final file.
    relFile = fullPath + "/" + text + "/" + assetName 
    filePath = workspace + "/" + relFile + ".mb"
    jsonFile = workspace + "/" + relFile + ".json"

    fileExists = os.path.isfile(filePath)
    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"

    if fileExists:
        if cmds.file(q=True,modified=True):
            prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
            if prompt == 'Cancel':
                return
            
            if prompt == 'Yes':
                if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                    renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                    if renderfilePath == None:
                        cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                        return

                    cmds.file(rename=renderfilePath[0])
            
                cmds.file(s=True)

            cmds.file(filePath,o=True,f=True)
        else:
            cmds.file(filePath,o=True,f=True)

        parent = cmds.ls( "|*", type="transform" )

        mel.eval("source brianUtilities.mel;")
        mel.eval("createGroupNodes();")
        
        try:
            cmds.parent( parent[0],"Scene|" + data["asset_type"])
        except:
            print ("Could not parent top level object.")

        renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
        if renderfilePath == None:
            cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        cmds.file(rename=renderfilePath[0])
        cmds.file(s=True)

        fileLoc = renderfilePath[0]
        data["asset_file_name"] = fileLoc[len(workspace)+1:]
        #save out the .json file.
        with open( jsonFile, 'w') as json_file:
            json.dump(data, json_file)

    

    


def OpenScene(data):
    filePath = data['asset_file_location'] + "/" + data['asset_file_name']

    fileExists = os.path.isfile(filePath)
    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
    if fileExists:
        if cmds.file(q=True,modified=True):
            prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
            if prompt == 'Cancel':
                return
            
            if prompt == 'Yes':
                if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                    renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                    if renderfilePath == None:
                        cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                        return

                    cmds.file(rename=renderfilePath[0])
            
                cmds.file(s=True)

            cmds.file(filePath,o=True,f=True)
        else:
            cmds.file(filePath,o=True,f=True)
    else:
        filePath= filePath.replace("\\","/")
        folder = filePath[:filePath.rfind("/")]
        if os.path.exists(folder):
            path = cmds.fileDialog2(dir=folder,cap="Please select your file.",fm=1)
            if path != None:
                prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
                if prompt == 'Cancel':
                    return
                
                if prompt == 'Yes':
                    if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                        renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                        if renderfilePath == None:
                            cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                            return

                        cmds.file(rename=renderfilePath[0])
                
                    cmds.file(s=True)

                cmds.file(path,o=True,f=True)
    pass

#  ___      _     _           _               _   
# |   \ ___| |___| |_ ___    /_\   ______ ___| |_ 
# | |) / -_) / -_)  _/ -_)  / _ \ (_-<_-</ -_)  _|
# |___/\___|_\___|\__\___| /_/ \_\/__/__/\___|\__|

def DeleteAsset ( text, data , workspaceInfo ):
    #Warn THEM!.
    #Lets do it!
    #Find our Asset.
    relativePath = "scenes/~Published_Assets/Assets/"
    fullPath = workspaceInfo + "/" + relativePath

    ##Here is the final file.
    folderLoc = fullPath + "/" + text 

    fileExists = os.path.exists(folderLoc)

    if (fileExists ):
        prompt = cmds.confirmDialog(title='Delete Existing Asset?', message='Are you sure you want to delete the asset?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        if prompt == 'Yes':
            #Warn THEM!.
            prompt = cmds.confirmDialog(title='Seriously, Delete Existing Asset?', message='Are you serioulsy concidering deleting the existing asset? It will be gone forever.', button=['Yes, I am sure!','No, I wasn\'t thinking.'], defaultButton='Ok', cancelButton='No, I wasn\'t thinking.', dismissString='No, I wasn\'t thinking.')
            if prompt == 'No, I wasn\'t thinking.':
                return
            if prompt == 'Yes, I am sure!':
                ##I suck at python, not sure why i need to do it twice.
                try:
                    shutil.rmtree(folderLoc)
                except:
                    pass

                try:
                    shutil.rmtree(folderLoc)
                except:
                    pass

                fileExists = os.path.exists(folderLoc)

                if serverLocOn:
                    if 'id' in data:
                        if data['id'] != "":
                            result = PA_Server.DeleteData ( assetServerLoc , data["id"] )
                            print (result)

                if ( not fileExists ):
                    cmds.confirmDialog(title='File Deleted.', message=('Congrats! You deleted '+ text + ' forever. Hope you ment to do that!'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                else:
                    cmds.confirmDialog(title='Files Somewhat deleted.', message=('There was an error deleting files. One or more files may have been removed.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

    else:
        cmds.confirmDialog(title='Asset Not Found.', message=('Asset was not found. Did you loop hole delete it?'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')


#    _   _  _ ___ __  __   _ _____ ___ ___  _  _ 
#   /_\ | \| |_ _|  \/  | /_\_   _|_ _/ _ \| \| |
#  / _ \| .` || || |\/| |/ _ \| |  | | (_) | .` |
# /_/ \_\_|\_|___|_|  |_/_/ \_\_| |___\___/|_|\_|

def UpdateRenderingNotes(data):
    if 'Rendering_Notes' in data:
        return data['Rendering_Notes']
    else:
        return ""

def UpdateAnimationNotes(data):
    if 'Animation_Notes' in data:
        return data['Animation_Notes']
    else:
        return ""

def UpdateAnimationShots(data):
    notes = "Frame rate: " + data['frameRate'] +"\n\nShots: ( NAME:FRAME RANGE:CAMERA )\n"
    notes += data['shotNotes']

    try:
        if data['renderFiles'] != None:
            notes += "\n\nRender files:\n"
            for  i in data['renderFiles'] :
                notes += i + "\n\n"
    except KeyError:
        pass

    return notes

def ShouldAddRenderFile(file,allFiles):
    found = False
    if allFiles != None:
        for findFile in allFiles:
            if file == findFile:
                found = True
    return found

def UpdateAnimationList( comboBox , workspaceInfo , readonly = False ):
    relativePath = "scenes/~Published_Assets/Shots/"
    fullPath = workspaceInfo.text() + "/" + relativePath

    if not checkWorkspaceIsValid(workspaceInfo):
        return
    
    comboBox.clear()
    if not readonly:
        comboBox.addItem("--New Animation File--")

    ## Grab current maya file to see if we have a match.
    mayaFile = cmds.file(q=True,sn=True,shn=True)

    currentFile = ""

    for dirname, dirnames, filenames in os.walk(fullPath):
        # print path to all subdirectories first.
        for subdirname in dirnames:
            if subdirname.lower() != 'Old' and subdirname.lower() != 'Renders' and subdirname.lower() != 'incrementalSave':
                files = glob.glob(dirname + "/" + subdirname + "/*.mb")
                
                if files != None:
                    for f in files:
                        comboBox.addItem(f[len(dirname + "/" ):])
                        currentFile = f[len(dirname + "/" + subdirname + "/" ):]
                        if (currentFile == mayaFile):
                            comboBox.setCurrentIndex(comboBox.count()-1)

    
    data = GetAndReadUpdatedAnimationJson(comboBox.currentText(), workspaceInfo.text())
    return data

def GetAndReadUpdatedAnimationJson(text,workspaceInfo):
    relativePath = "scenes/~Published_Assets/Shots/"
    fullPath = workspaceInfo + "/" + relativePath

    ##get AssetName
    mayaFile = text

    ##Here is the final file.
    jsonFile = fullPath + "/" + mayaFile + ".json"

    data={}
    try:
        with open(jsonFile) as f:
            data = json.load(f)
    except:
        pass

    return data


def saveAnimation(textObject,animationCheck,combobox,animatorNotes,new=False):
    prompt = cmds.confirmDialog(title='Publish Animation?', message='Are you sure you want to publish this animation so that others can reference it?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
    if prompt == 'No':
        return
        
    workspaceInfo = textObject.text()

    relativePath = "scenes/~Published_Assets/Shots/"
    
    ##Check and see if there is a .json file
    data={}
    data['shotType'] = ""
    if animationCheck.isChecked():
        relativePath += "Animation"
        data['shotType'] = "Animation"
    else:
        relativePath += "~Previs"
        data['shotType'] = "~Previs"

    #PATH POINT
    fullPath = workspaceInfo + "/" + relativePath
    mayaFile = cmds.file(q=True,sn=True,shn=True)


    ##TEST IF THIS IS A NEW ANIMATION OR NOT, and file exists.
    if os.path.isfile(fullPath + "/" + mayaFile):
        if new:
            cmds.confirmDialog(title='Animation Currently exists!', message='This animation file currently exists! Please save new animation, or publish opened animation below.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

    cText = combobox.currentText() 
    cText = cText.replace("\\","/")

    if new:
        if cText != "--New Animation File--":
            cmds.confirmDialog(title='Select New Animation File', message='Please make sure the combobox is set to New Animation file for new animations.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
    else :
        
        #if cText == "--New Animation File--":
        #    cmds.confirmDialog(title='Select Current Animation File', message='Please select and update your current animation file in the combobox above.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        #    return
        
        if mayaFile != cText[cText.rfind("/")+1:]:
            cmds.confirmDialog(title='Maya File does not match published File Name.', message='The Maya file should match the published file\'s name. If you needed to version up, use the version up and save in the file menu.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

##Here is the final file.
    jsonFile = fullPath + "/" + mayaFile + ".json"

    ##Try Loading json file information.
    try:
        with open(jsonFile) as f:
            data = json.load(f)
    except:
        pass

##Here is the final file.
    data['asset_manager_version'] = currentManagerVersion
    data['asset_name'] = mayaFile
    data['origFile'] = cmds.file(q=True,sn=True)
    data['shotPath'] = relativePath
    data['frameRate'] = cmds.currentUnit(q=True,time=True)
    data['Animation_Notes'] = animatorNotes

    try:
        if data['renderFiles'] == None:
            pass
    except KeyError:
        data['renderFiles'] = []

##COUPLE TESTS TO SEE IF WE CAN SAVE
    if cmds.namespace(ex="Render"):
        cmds.confirmDialog(title='Looks like a render scene.', message='This shot looks like its a render scene. It contains a namespace Render. Please Fix before publishing.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    if mayaFile == None or mayaFile == '':
        cmds.confirmDialog(title='Must save the shot.', message='This shot needs to be saved (have a filename) in its appropriate folder before publishing.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

#SHOTLIST NODES
    shotlistNode = cmds.ls ('shotlistScriptNode')

    if shotlistNode == None or shotlistNode == []:
        #ALERT!!!
        cmds.confirmDialog(title='Must have a shot to save.', message='Please add one or more shots to the shotlist manager before publishing an animation.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    shotlistInfo = cmds.getAttr(shotlistNode[0]+'.before')

    shots = shotlistInfo.split('\n')
    shotsNotes = ""
    if shots != None:
        for shot in shots:
            shotInfo = shot.split('\t')
            if len(shotInfo) > 1:
                shotsNotes += shotInfo[0] + " : " + shotInfo[1] +" - " + shotInfo[2] +" : "+ shotInfo[3]+"\n"
    
    data['shotNotes'] = shotsNotes

    ##Switch to default render layer
    if renderSetup.hasInstance():
        rs = renderSetup.instance()
        rs.switchToLayer(rs.getDefaultRenderLayer())
        cmds.refresh()

    ##Make Our Directories
    mk_dir_recursive(fullPath)

    #save out the .json file.
    with open( fullPath + "/" + mayaFile + ".json", 'w') as json_file:
        json.dump(data, json_file)

    if cmds.file(q=True,modified=True):
        cmds.file(f=True,s=True)

    try:
        MCF.MayaCopyFile(data['origFile'],fullPath + "/" + mayaFile) #maya copy with progress.
        #shutil.copy2(data['origFile'], fullPath + "/" + mayaFile )
        cmds.confirmDialog(title='Animation File Updated!', message='Animation file successfully updated!!', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
    except:
        cmds.confirmDialog(title='Animation File Error!', message='Animation file didnt update correctly. Probably in use. Try again!', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
    

def openOriginalAnimation(data):
    if data == {}:
        #ALERT!!!
        cmds.confirmDialog(title='Must have an animation.', message='Please make sure an animation is selected.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return
    
    filePath = data['origFile'] 

    fileExists = os.path.isfile(filePath)

    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
    if fileExists:
        if cmds.file(q=True,modified=True):
            prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
            if prompt == 'Cancel':
                return
            
            if prompt == 'Yes':
                if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                    renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                    if renderfilePath == None:
                        cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                        return

                    cmds.file(rename=renderfilePath[0])
            
                cmds.file(s=True)

            cmds.file(filePath,o=True,f=True)
        else:
            cmds.file(filePath,o=True,f=True)
    else:
        filePath= filePath.replace("\\","/")
        folder = filePath[:filePath.rfind("/")]
        if os.path.exists(folder):
            path = cmds.fileDialog2(dir=folder,cap="Please select your file.",fm=1)
            if path != None:
                prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
                if prompt == 'Cancel':
                    return
                
                if prompt == 'Yes':
                    if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                        renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                        if renderfilePath == None:
                            cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                            return

                        cmds.file(rename=renderfilePath[0])
                
                    cmds.file(s=True)

                cmds.file(path,o=True,f=True)

def RemoveAnimation(data,text,workspaceInfo):
    #Warn THEM!.
    #Lets do it!
    #Find our Asset.
    relativePath = "scenes/~Published_Assets/Shots/"
    fullPath = workspaceInfo + "/" + relativePath

    ##get AssetName
    mayaFile = fullPath + "/" + text
    
    fileExists = os.path.isfile(mayaFile)

    if (fileExists ):
        prompt = cmds.confirmDialog(title='Delete Existing Animation?', message='Are you sure you want to delete the animation?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        if prompt == 'Yes':
            #Warn THEM!.
            prompt = cmds.confirmDialog(title='Seriously, Delete Existing Animation?', message='Are you serioulsy concidering deleting the existing animation? It will be gone forever!!! FOR-EV-ER!!', button=['Yes, I am sure!','No, I wasn\'t thinking.'], defaultButton='Ok', cancelButton='No, I wasn\'t thinking.', dismissString='No, I wasn\'t thinking.')
            if prompt == 'No, I wasn\'t thinking.':
                return
            if prompt == 'Yes, I am sure!':
                ##I suck at python, not sure why i need to do it twice.
                try:
                    os.remove(mayaFile)
                    os.remove(mayaFile+".json")
                except:
                    pass

                fileExists = os.path.isfile(mayaFile)

                if (not fileExists ):
                    cmds.confirmDialog(title='File Deleted.', message=('Congrats! You deleted '+ text + ' forever. Hope you ment to do that!'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                else:
                    cmds.confirmDialog(title='Files Somewhat deleted.', message=('There was an error deleting files. One or more files may have been removed.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

    else:
        if text == "--New Animation File--":
            cmds.confirmDialog(title='You Cant Remove a new empty file.', message=('Please select the file to remove in the animation list. You cant remove a new empty file.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        else:
            cmds.confirmDialog(title='Asset Not Found.', message=('Asset was not found. Did you loop hole delete it?'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')


def referenceAnimation(data,text,workspaceInfo,addToRenderbase = True):
    relativePath = "scenes/~Published_Assets/Shots/"
    fullPath = workspaceInfo + "/" + relativePath

    ##get AssetName
    mayaFile = fullPath + "/" + text
    relFile = relativePath + "/" + text

    fileExists = os.path.isfile(mayaFile)
    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
    if (fileExists ):
        prompt = cmds.confirmDialog(title='Reference Animation.', message='Referencing an animation file, requires a new file. Okay to start a new file?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        if prompt == 'Yes':
            if cmds.file(q=True,modified=True):
                prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
                if prompt == 'Cancel':
                    return
                
                if prompt == 'Yes':
                    if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                        renderfilePath = cmds.fileDialog2(cap="Please save your new render file.",fileFilter=multipleFilters,fm=0)
                        if renderfilePath == None:
                            cmds.confirmDialog(title='Make sure to save your current file.', message=('Please pick a file location for your current file before creating a new one.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                            return

                        cmds.file(rename=renderfilePath[0])
            
                    cmds.file(s=True)

            ##Make Our Directories
            browsePath = workspaceInfo + "/" + "/scenes/Shots/Lighting"
            mk_dir_recursive( browsePath)

            renderfilePath = cmds.fileDialog2(dir=browsePath,cap="Please save your new render file.",fileFilter=multipleFilters,fm=0)
            
            if renderfilePath == None:
                cmds.confirmDialog(title='Must Pick a file save location.', message=('In order to find renderfiles better you must pick a location to save it to.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                return

            cmds.file(new=True,f=True)
            cmds.currentUnit(time=data['frameRate'])
            cmds.file(relFile,r=True,force=True,ignoreVersion=True,loadReferenceDepth="all",type="mayaBinary",rnn=True,namespace="Render",options="v=0;p=17;f=0")

            if addToRenderbase:
                try:
                    if not ShouldAddRenderFile(renderfilePath[0],data['renderFiles']):
                        data['renderFiles'].append(renderfilePath[0])
                except KeyError:
                    data['renderFiles'] = []
                    if not ShouldAddRenderFile(renderfilePath[0],data['renderFiles']):
                        data['renderFiles'].append(renderfilePath[0])

            cmds.file(rename=renderfilePath[0])
            cmds.file(s=True)

            #save out the .json file.
            with open( mayaFile + ".json", 'w') as json_file:
                json.dump(data, json_file)
            cmds.confirmDialog(title='Render file created successfully.', message=('Congrats! Your renderfile has been created.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

    else:
        cmds.confirmDialog(title='Asset Not Found.', message=('Asset was not found. Can your system find it?'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')


def openRenderAnimationFile(data):
    if data == {}:
        #ALERT!!!
        cmds.confirmDialog(title='Must have an animation.', message='Please make sure an animation is selected.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return
    
    try:
        filePath = data['renderFiles'][0]
        fileLength = len(data['renderFiles'])
    except KeyError:
        cmds.confirmDialog(title='Animation doesn\'t have any render files associated', message='There are no render files associated with this animation. Create one instead below.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    fileExists = os.path.isfile(filePath)

    multipleFilters = "Maya Binary (*.mb);;Maya Files (*.ma *.mb);;Maya ASCII (*.ma);;All Files (*.*)"
    if fileExists and fileLength == 1:
        if cmds.file(q=True,modified=True):
            prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
            if prompt == 'Cancel':
                return
            
            if prompt == 'Yes':
                if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                    renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                    if renderfilePath == None:
                        cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                        return

                    cmds.file(rename=renderfilePath[0])
            
                cmds.file(s=True)

            cmds.file(filePath,o=True,f=True)
        else:
            cmds.file(filePath,o=True,f=True)
    else:
        filePath= filePath.replace("\\","/")
        folder = filePath[:filePath.rfind("/")]
        if os.path.exists(folder):
            path = cmds.fileDialog2(dir=folder,cap="Please select your file.",fm=1)
            if path != None:
                prompt =cmds.confirmDialog(title='Save Current File?', message='Save Current File?', button=['Yes','No','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
                if prompt == 'Cancel':
                    return
                
                if prompt == 'Yes':
                    if cmds.file(q=True,sn=True,shn=True) == None or cmds.file(q=True,sn=True,shn=True) == '': 
                        renderfilePath = cmds.fileDialog2(cap="Please save your scene.",fileFilter=multipleFilters,fm=0)
                        if renderfilePath == None:
                            cmds.confirmDialog(title='Save scene error', message=('Could not save your scene.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
                            return

                        cmds.file(rename=renderfilePath[0])
                
                    cmds.file(s=True)

                cmds.file(path,o=True,f=True)

    
def FinalizeRenderAnimationFile(data,text,workspaceInfo):
    relativePath = "scenes/~Published_Assets/Shots/Renders"
    fullPath = workspaceInfo + "/" + relativePath

    ##get AssetName
    mayaFile = cmds.file(q=True,sn=True,shn=True)

    prompt = cmds.confirmDialog(title='Remove All References!', message='Remove references and save scene for rendering?', button=['Yes','No'], defaultButton='Yes', cancelButton='No', dismissString='No')
    if prompt == 'No':
        return

    while len(cmds.ls(type='reference')) != 0:
        refs = cmds.ls(type='reference')
        for i in refs:
            if i !='sharedReferenceNode' and i !='Render:sharedReferenceNode':
                rFile = cmds.referenceQuery(i, f=True)
                try:
                    cmds.file(rFile, importReference=True)
                except:
                    pass
    
    #Make sure we have a path
    mk_dir_recursive( fullPath)

    cmds.file(rename=fullPath + "/" + mayaFile)
    cmds.file(s=True)

    cmds.confirmDialog(title='Render File.', message=('You created a render file. This is meant just for submitting to render. Please continue making updates to your orignal file.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

    try:
        mel.eval('source shotlistManager.mel; shotlistManager;')
    except:
        print ( "Warning: Shotlist manager is not installed." )
    pass





    

            

