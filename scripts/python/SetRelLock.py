##MAYA
import maya.cmds as cmds
import maya.mel as mel
import MayaCopyFile as MCF

##PYTHON 
import os
import sys
import glob
import shutil
from functools import partial

class fileCheck:
    def __init__(self):
        self.sequence=False
        self.directory=False
        self.udim=False
        self.nodeFileLoc=""
        self.newFileLoc=""


class nodesToCopy:
    def __init__(self):
        self.type=""
        self.nodeType=""
        self.attribute=""
        self.node=""
        self.nodeFileLoc=""
        self.subfolder=""
        self.addSubfolder=""
        self.sequence=False
        self.directory=False
        self.colorSpace=""
        self.udim=False
        self.checkLocation =""
        self.addSubType="Add"

    def addDir(self,subfolder,addType):
        self.addSubfolder=subfolder
        self.addSubType=addType

    def getFile(self,node):
        self.type="BM_setRelLoc_fileTexture"
        self.nodeType=cmds.nodeType(node)
        self.attribute="ftn"
        self.node=node
        self.nodeFileLoc=cmds.getAttr(node+"."+self.attribute).replace("\\","/")
        self.checkLocation = cmds.getAttr(node+"."+self.attribute)
        self.subfolder=cmds.workspace(fre="sourceImages")

        #see if is actually a redshift light.
        isRS = False
        rslights = cmds.listConnections( node + ".outColor" ,d=True )
        for rs in rslights:
            if ( cmds.nodeType(rs) == "RedshiftPhysicalLight" or
                cmds.nodeType(rs) == "RedshiftIESLight" or
                cmds.nodeType(rs) == "RedshiftPortalLight" or
                cmds.nodeType(rs) == "RedshiftDomeLight"  ) :
                isRS = True

        if isRS:
            self.subfolder += "/LightingAssets"

        if cmds.getAttr(node+".uvTilingMode")==3:
            self.udim=True
        if cmds.getAttr(node+".useFrameExtension")==1:
            self.sequence=True
        self.colorSpace = cmds.getAttr(node+".colorSpace")
        self.directory=False

    def setFile(self,newPath,project):
        if not self.udim and not self.sequence:
            relativePath = newPath[len(project)+1:]
            cmds.setAttr(self.node+"."+self.attribute,relativePath, type="string")
        else:
            cmds.setAttr(self.node+"."+self.attribute,newPath, type="string")
        cmds.setAttr(self.node+".colorSpace",self.colorSpace , type="string")
        if self.sequence:
            cmds.setAttr(self.node+".useFrameExtension",0 )
            cmds.setAttr(self.node+".useFrameExtension",1 )
        
    def getReference(self,node):
        self.type="BM_setRelLoc_FileReference"
        self.nodeType=cmds.nodeType(node)
        self.attribute=None
        self.node=node
        self.nodeFileLoc=cmds.referenceQuery(node,filename=True).replace("\\","/")
        self.checkLocation = cmds.referenceQuery(node,filename=True,unresolvedName=True).replace("\\","/")
        self.subfolder=cmds.workspace(fre="scene")
        self.sequence = False

    def setReference(self,newPath,project):
        #file -loadReferenceDepth "asPrefs" -loadReference "ReferenceTestRN" "scenes/ReferenceTest.mb";
        relativePath = newPath[len(project)+1:]
        #some reason I cant get the python command working to do this.
        mel.eval('file -loadReferenceDepth "asPrefs" -loadReference "' + self.node  + '" "' + relativePath + '"; ')
        
    def getRedShiftLight(self,node):
        self.type="BM_setRelLoc_rsLights"
        self.nodeType=cmds.nodeType(node)
        self.attribute="tex0"
        if self.nodeType == "RedshiftIESLight" :
            self.attribute="profile"
        self.node=node
        self.nodeFileLoc=cmds.getAttr(node+"."+self.attribute).replace("\\","/")
        self.checkLocation = cmds.getAttr(node+"."+self.attribute)
        self.subfolder=cmds.workspace(fre="sourceImages") + "/LightingAssets"

    def setRedShiftLight(self,newPath,project):
        #file -loadReferenceDepth "asPrefs" -loadReference "ReferenceTestRN" "scenes/ReferenceTest.mb";
        relativePath = newPath[len(project)+1:]
        cmds.setAttr(self.node+"."+self.attribute,relativePath, type="string")

    def getRedShiftVolume(self,node):
        self.type="BM_setRelLoc_rsVolumes"
        self.nodeType=cmds.nodeType(node)
        self.attribute="fileName"
        self.node=node
        self.nodeFileLoc=cmds.getAttr(node+"."+self.attribute).replace("\\","/")
        self.checkLocation = cmds.getAttr(node+"."+self.attribute)
        self.subfolder=cmds.workspace(fre="BIF")+"/Volumes"

        if cmds.getAttr(node+".useFrameExtension")==1:
            self.sequence=True

    def setRedShiftVolume(self,newPath,project):
        if not self.sequence:
            relativePath = newPath[len(project)+1:]
            cmds.setAttr(self.node+"."+self.attribute,relativePath, type="string")
        else:
            cmds.setAttr(self.node+"."+self.attribute,newPath, type="string")

        if self.sequence:
            cmds.setAttr(self.node+".useFrameExtension",0 )
            cmds.setAttr(self.node+".useFrameExtension",1 )

    def getAlembic(self,node):
        self.type="BM_setRelLoc_Alembic"
        self.nodeType=cmds.nodeType(node)
        self.attribute="abc_File"
        self.node=node
        self.nodeFileLoc=cmds.getAttr(node+"."+self.attribute).replace("\\","/")
        self.checkLocation = cmds.getAttr(node+"."+self.attribute)
        self.subfolder=cmds.workspace(fre="Alembic") 

    def setAlembic(self,newPath,project):
        #file -loadReferenceDepth "asPrefs" -loadReference "ReferenceTestRN" "scenes/ReferenceTest.mb";
        relativePath = newPath[len(project)+1:]
        cmds.setAttr(self.node+"."+self.attribute,relativePath, type="string")

    def getCache(self,node):
        self.type="BM_setRelLoc_MayaCache"
        self.nodeType=cmds.nodeType(node)
        self.attribute="cachePath"
        self.node=node
        self.nodeFileLoc=(cmds.getAttr(node+"."+self.attribute)+cmds.getAttr(node+".cacheName")).replace("\\","/")
        self.checkLocation = cmds.getAttr(node+".cacheName")
        self.subfolder=cmds.workspace(fre="fileCache")
        self.sequence=True
        self.directory=True

    def setCache(self,newPath,project):
        relativePath = newPath[len(project)+1:newPath.rfind("/")+1]
        print(self.node+"."+self.attribute )
        print (newPath[len(project)+1:] )
        cmds.setAttr(self.node+"."+self.attribute,relativePath, type="string")
        


def createOptionBox():
    global testOptionMenu
    global testCheckbox

    #setup our default UI
    defaultUI()

    layout = mel.eval('string $layout = getOptionBox();')
    cmds.setParent(layout)
    mel.eval('setOptionBoxTitle ("Set Rel Lock Options Box");')
    cmds.tabLayout(scr=True, tv=False)

    # set optionBonx saveButton command
    saveBtnVar = mel.eval('string $saveBtnVar = getOptionBoxEditMenuSaveItem();')
    cmds.menuItem(saveBtnVar, edit=True,command=saveUI)

    # set optionBonx resetButton command
    resetBtnVar = mel.eval('string $resetBtnVar = getOptionBoxEditMenuResetItem();')
    cmds.menuItem(resetBtnVar, edit=True,command=resetUI)

    # set optionBon helpItem name and command
    mel.eval('setOptionBoxHelpTag("HelpTag1");')
    helpVar = mel.eval('string $helpVar = getOptionBoxHelpItem();')
    cmds.menuItem(helpVar, edit=True,command="print ('Use to move files to your project. Easy peasy.')")

    # set optionBox applyButton name and command
    applyBtnVar = mel.eval('string $applyBtnVar = getOptionBoxApplyBtn();')
    cmds.button(applyBtnVar, e=True,l="Apply", command="import SetRelLock;SetRelLock.CheckFiles()")

    applyCloseBtnVar = mel.eval('string $applyCloseBtnVar = getOptionBoxApplyAndCloseBtn();')
    cmds.button(applyCloseBtnVar , e=True, l='Apply And Close', command="import SetRelLock;SetRelLock.CheckFiles();mel.eval('hideOptionBox()')")

    
    cmds.frameLayout(l="Set Files Relative to Maya")
    
    cmds.text(l="File nodes to look at:")
    cmds.checkBox(l='File Texture Nodes',v=getOptionVar('BM_setRelLoc_fileTexture'),cc=partial(updateOptionVarValue,'BM_setRelLoc_fileTexture'))
    cmds.checkBox(l='File References',v=getOptionVar('BM_setRelLoc_FileReference'),cc=partial(updateOptionVarValue,'BM_setRelLoc_FileReference'))
    cmds.checkBox(l='Redshift Lights',v=getOptionVar('BM_setRelLoc_rsLights'),cc=partial(updateOptionVarValue,'BM_setRelLoc_rsLights'))
    cmds.checkBox(l='Redshift Volumes',v=getOptionVar('BM_setRelLoc_rsVolumes'),cc=partial(updateOptionVarValue,'BM_setRelLoc_rsVolumes'))
    cmds.checkBox(l='Alembic\'s',v=getOptionVar('BM_setRelLoc_Alembic'),cc=partial(updateOptionVarValue,'BM_setRelLoc_Alembic'))
    cmds.checkBox(l='Maya nCache',v=getOptionVar('BM_setRelLoc_MayaCache'),cc=partial(updateOptionVarValue,'BM_setRelLoc_MayaCache'))
    #cmds.checkBox(l='Bifrost Cache',v=getOptionVar('BM_setRelLoc_BifrostCache'),cc=partial(updateOptionVarValue,'BM_setRelLoc_BifrostCache'))
    cmds.separator()

    cmds.text(l="Copy options:")
    cmds.checkBox(l='Ignore Referenced Files',v=getOptionVar('BM_setRelLoc_ignoreReference'),cc=partial(updateOptionVarValue,'BM_setRelLoc_ignoreReference'))
    cmds.checkBox(l='Overwrite existing Files',v=getOptionVar('BM_setRelLoc_overwriteFiles'),cc=partial(updateOptionVarValue,'BM_setRelLoc_overwriteFiles'))
    cmds.checkBox(l='Only overwrite newer files',v=getOptionVar('BM_setRelLoc_overwriteNewerOnly'),cc=partial(updateOptionVarValue,'BM_setRelLoc_overwriteNewerOnly'))
    cmds.checkBox(l='Check only sequence length match (faster)',v=getOptionVar('BM_setRelLoc_compareSeqLength'),cc=partial(updateOptionVarValue,'BM_setRelLoc_compareSeqLength'))

    mel.eval('showOptionBox();')

def getOptionVar(option):
    if cmds.optionVar(ex=option):
        return cmds.optionVar(q=option)
    return 0

def saveOptionVar(option,value):
    return cmds.optionVar(iv=(option,value))

def updateOptionVarValue(option,*args):
    if cmds.optionVar(ex=option) == False or cmds.optionVar(q=option) == 0:
        saveOptionVar(option,1)
    else:
        saveOptionVar(option,0)

def defaultUI():
    if cmds.optionVar(ex="BM_setRelLocNew_Init")==False:
        resetUI(rebuild=False)

def resetUI(rebuild=True, *args):
    cmds.optionVar( iv=('BM_setRelLocNew_Init', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_fileTexture', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_rsLights', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_Alembic', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_rsVolumes', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_MayaCache', 0) )
    cmds.optionVar( iv=('BM_setRelLoc_BifrostCache', 0) )
    cmds.optionVar( iv=('BM_setRelLoc_FileReference', 1) )
    
    cmds.optionVar( iv=('BM_setRelLoc_ignoreReference', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_overwriteFiles', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_overwriteNewerOnly', 1) )
    cmds.optionVar( iv=('BM_setRelLoc_compareSeqLength', 1) )
    createOptionBox()

def saveUI(*args):
    print ("Jokes on you, settings are saved no matter what! HA!")
    pass




def CheckFiles():
    files = cmds.file(q=True, list=True)
    
    project = cmds.workspace( q=True, fn=True)

    mainFile = files.pop(0)

    if mainFile[mainFile.rfind("/")+1:] == "untitled":
        cmds.confirmDialog(title='Please save your file.', message=('Please save your file and try Set Rel Lock again.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    if ( project != mainFile[:len(project)] ):
        cmds.confirmDialog(title='Set your workspace to your file.', message=('Please set your workspace to the location of your file or vice versa. As long as they are in the same location.'), button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
        return

    nodes = getNodesToCopy()
    nodeInfo = getNodeInfo(nodes)
    
    BadFiles=[]
    for f in nodeInfo:
        if ( isFileInWorkspace(project,f.nodeFileLoc,f.subfolder,f.sequence,True)):
            BadFiles.append(f)

    if (len(BadFiles)!=0):
        prompt =cmds.confirmDialog(title='Files are not in your project.', message='Some files are not in your project. Should copy and set files relative?', button=['Copy And Set','Move And Set','Set Relative','Cancel'], defaultButton='Yes', cancelButton='Cancel', dismissString='Cancel')
        cmds.refresh(f=True)
        if prompt == 'Cancel':
            return
        
        if prompt == 'Copy And Set':
            setRelLocAndCopy(BadFiles )
            pass
            
        if prompt == 'Move And Set':
            setRelLocAndCopy(BadFiles, True )
            pass
            
        if prompt == 'Set Relative':
            setRelLocAndCopy(BadFiles, False, True )
            pass

        return
        

def isFileInWorkspace(project, fileLoc,subfolder="",sequence=False,doPrint = True):
    needsUpdate = True

    path = ""

    #if the path in maya has the full path from our root.
    if( project == fileLoc[:len(project)] ):
        if doPrint:
            print("File is Good: " + fileLoc)
        return False
    else:
        path = project + "/" + subfolder + fileLoc[len(project)+1:]
        

    #find out if its relative and in proper subfolder.
    if (subfolder==fileLoc[:len(subfolder)]):
        if doPrint:
            print("File is Good: " + fileLoc)
        return False
    

    #gotta check if it has all the files.
    if (sequence and path != ""):
        lastPos = fileLoc.rfind(".",0,len(fileLoc)-4)
        fileList = glob.glob(fileLoc[:lastPos]+"*")
        if len(fileList) <= 1:
            #try the underscore.
            lastPos = fileLoc.rfind("_")
            fileList = glob.glob(fileLoc[:lastPos]+"*")
            if len(fileList) <= 1:
                if doPrint:
                    print("Original files not found: " + fileLoc[:lastPos]+"*")
                return True

        lastPos = path.rfind(".",0,len(path)-4)
        newfileList = glob.glob(path[:lastPos]+"*")
        if len(newfileList) <= 1:
            #try the underscore.
            lastPos = path.rfind("_")
            newfileList = glob.glob(path[:lastPos]+"*")
            if len(newfileList) <= 1:
                if doPrint:
                    print("Local files not found: " + path[:lastPos]+"*")
                return True

        if len(newfileList) != len(fileList):
            if doPrint:
                print("File: " + newfileList[0] )
                print("File: " + fileList[0] )
                print("File amounts: " + str(len(newfileList)) + " " + str(len(fileList)))
            return True

        if getOptionVar('BM_setRelLoc_overwriteFiles'):
            if getOptionVar('BM_setRelLoc_overwriteNewerOnly'):
                if not getOptionVar("BM_setRelLoc_compareSeqLength"):
                    fileList.sort()
                    newfileList.sort()

                    for x in range(0,len(fileList)):
                        mOrig = os.path.getmtime(fileList[x])
                        mDest = os.path.getmtime(newfileList[x])
                        if mDest < mOrig:
                            return True
                        
    return needsUpdate


def copyFilesToNewLocation(move,set,project, node):
    #required info
    sequence = node.sequence
    directory = node.directory
    fileLoc= node.nodeFileLoc
    subfolder = node.subfolder
    fileReturn = ""

    #split file apart
    fileDir = fileLoc[:fileLoc.rfind("/")+1]
    fileName = fileLoc[fileLoc.rfind("/")+1:]
    
    if ( not os.path.isdir(fileDir)):
        #lets try and see if it is in our project and its hopefully relative.
        if (os.path.isdir(project+"/"+fileDir)):
            #yay!
            fileDir = project+"/"+fileDir
        else:
            print ("File Directory not found, and thus the file: " + fileDir +"\n")

    #lets find our starting point on our subdirectory.
    startingPoint = fileLoc.lower().find(subfolder.lower()) 

    newSubDirs = subfolder+"/"
    if startingPoint != -1:
        newSubDirs = fileDir[startingPoint:]
    
    #this allows us to insert a folder into our structure
    if node.addSubfolder!="":
        if node.addSubType=="Add":
            newProjectDir = project + "/" + newSubDirs + node.addSubfolder + "/"
        elif node.addSubType=="RequiredInsert":
            findRequiredStarting = fileLoc.lower().find(node.addSubfolder.lower()) 
            #print (fileLoc.lower())
            #print (findRequiredStarting)
            if findRequiredStarting == -1:
                newProjectDir = project + "/" + subfolder + "/" + node.addSubfolder + fileDir[startingPoint+len(subfolder):]
                #print (newProjectDir)
            else:
                newProjectDir = project + "/" + subfolder + "/" + fileDir[findRequiredStarting:] + "/"
                #print (newProjectDir)
    else:
        newProjectDir = project + "/" + newSubDirs

    fileList = []
    if (sequence or node.udim):
        #lets try and find the sequence. its usually a dot, but sometimes "_"
        extension = fileName.rfind(".")
        if extension != -1:
            lastPos = fileName.rfind(".",0,extension)
            fileList = glob.glob(fileDir+fileName[:lastPos]+"*"+fileName[extension:])

            tmpFileList =[]
            if extension == lastPos or lastPos == -1 or len(fileList)==0:
                lastPos = fileName.rfind("_")

                #lets check this
                tmpFileList = glob.glob(fileDir+fileName[:lastPos]+"*"+fileName[extension:])
            
            #this saftey lets us fix a problem when fileList is correct, but is only 1 file, and out of sequence is missing. very rare.
            if len(tmpFileList)>len(fileList):
                    fileList = tmpFileList

        #lets force a subfolder if its directly on our subdirectory.
        if not node.udim:
            if directory:
                lastFolder = fileDir.split("/")
                lastFolder.remove('')
                newProjectDir += lastFolder[len(lastFolder)-1]+"/"
            elif newSubDirs == subfolder+"/":
                newProjectDir += fileName[:fileName.find(".")]+"/"
        
        if len(fileList)==0:
            fileList.append(fileDir+fileName)

    else:
        if directory:
            fileList.append(fileDir)
        else:
            fileList.append(fileDir+fileName)

    if node.type == "BM_setRelLoc_FileReference":
        #lets check for our asset manager aux files
        fullFile = fileDir+fileName
        fullFile = fullFile[:fullFile.rfind(".")]
        
        if os.path.isfile(fullFile + "png"):
            fileList.append(fullFile + "png")
        if os.path.isfile(fullFile + "json"):
            fileList.append(fullFile + "json")
        if os.path.isfile(fileDir+fileName + ".json"):
            fileList.append(fileDir+fileName + ".json")

    if not set:
        ## LETS DO THIS!!!
        if not os.path.exists(newProjectDir):
            os.makedirs(newProjectDir)
            print (newProjectDir+" created!")

        #create a progress bar
        windowTitle="Copying Files"
        cmds.progressWindow(title=windowTitle, progress=0,status="Copying: "+fileList[0],max=100, isInterruptable=True )
        amount = 0
        step=100/len(fileList)
        errors = 0
        for f in fileList:
            cmds.refresh(f=True)
            if cmds.progressWindow(q=True, isCancelled=True):
                break

            cmds.progressWindow(e=True,progress=amount,status="Copying: "+ f )

            origFile = f.replace("\\","/")
            destFile = newProjectDir +  origFile[origFile.rfind("/")+1:]
            
            ready = False

            if os.path.isfile(origFile):
                if os.path.realpath(origFile) != os.path.realpath(destFile):
                    if os.path.exists(destFile):
                        #should we copy?
                        if getOptionVar('BM_setRelLoc_overwriteFiles'):
                            if getOptionVar('BM_setRelLoc_overwriteNewerOnly'):
                                mOrig = os.path.getmtime(origFile)
                                mDest = os.path.getmtime(destFile)
                                if mDest < mOrig:
                                    ready = True
                                else:
                                    print ("Orignal file is older than destination. Not copying.")
                            else:
                                ready = True
                        else:
                            ready = False
                            print ("Not overwriting existing files.")
                    else:
                        ready = True
                else:
                    ready = False
                    print ("Orignal file is destination file!")
            else:
                ready = False
                print ("No original file, cant copy, still can make relative.")

            destCopied = "" 
            if ready:
                if move:
                    try:
                        if sequence or node.udim:
                            destCopied = MCF.MayaMoveFile(origFile,destFile,windowTitle,"",True,amount,amount+step)
                        else:
                            destCopied = MCF.MayaMoveFile(origFile,destFile,windowTitle,"",True)
                        
                        print ("File moved: "+ origFile)
                    except:
                        print ("\n\n!!!-- Failed To move: "+ origFile)
                        errors += 1
                else:
                    try:
                        if sequence or node.udim:
                            #shutil.copy2(origFile,destFile)
                            destCopied = MCF.MayaCopyFile(origFile,destFile,windowTitle,"",True,amount,amount+step)
                        else:
                            destCopied = MCF.MayaCopyFile(origFile,destFile,windowTitle,"",True)
                        print ("File copied: "+ origFile)
                    except:
                        print ("\n\n!!!-- Failed To Copy: "+ origFile)
                        errors += 1
            else:
                print ("File not copied: "+ origFile)
                #errors += 1
            
            #if destCopied == "":
            #    errors +=1

            amount+=step

        cmds.progressWindow(endProgress=1)

        if errors !=0:
            return ""

    fileReturn = (newProjectDir + fileName)
    print("File to be set: " + fileReturn)
    return fileReturn

def remove_empty_dirs(path):
    for root, dirnames, filenames in os.walk(path, topdown=False):
        for dirname in dirnames:
            if dirname != "Branding" and dirname != "LightingAssets" :
                try:
                    os.rmdir(os.path.realpath(os.path.join(root, dirname)))
                except:
                    pass
                    #print ("Error Deleting Empty Dir: " + os.path.realpath(os.path.join(root, dirname)) )

def setRelLocAndCopy(nodeInfo, moveFiles=False, setOnly=False, skipLocationCheck=False):
    setRelLocAndCopyOverride(nodeInfo, moveFiles, setOnly, skipLocationCheck,getOptionVar('BM_setRelLoc_ignoreReference'))

def setRelLocAndCopyOverride(nodeInfo, moveFiles=False, setOnly=False, skipLocationCheck=False,ignoreReference = True):
    project = cmds.workspace( q=True, fn=True)

    checkedOutFiles=[]
    for node in nodeInfo:
        isReferenced = False
        if ignoreReference == True:
            if node.type != "BM_setRelLoc_FileReference":
                isReferenced = cmds.referenceQuery(node.node,isNodeReferenced=True)
        
        if isReferenced==False:
            updatedLocation = ""
            newFile = fileCheck()

            found = False
            for i in checkedOutFiles:
                if ( i.nodeFileLoc == node.nodeFileLoc and
                    i.sequence == node.sequence and
                    i.udim == node.udim and
                    i.directory == node.directory ):
                    updatedLocation = i.newFileLoc
                    found=True

            if not found:
                updatedLocation = copyFilesToNewLocation(moveFiles,setOnly,project,node)
                newFile.nodeFileLoc = node.nodeFileLoc
                newFile.sequence = node.sequence
                newFile.udim = node.udim
                newFile.directory = node.directory
                newFile.newFileLoc = updatedLocation

            if node.type == "BM_setRelLoc_fileTexture":
                if updatedLocation != "":
                    node.setFile(updatedLocation,project)
        
            if node.type == "BM_setRelLoc_FileReference":
                if updatedLocation != "":
                        node.setReference(updatedLocation,project)

            if node.type == "BM_setRelLoc_rsLights":
                if updatedLocation != "":
                        node.setRedShiftLight(updatedLocation,project)

            if node.type == "BM_setRelLoc_rsVolumes":
                if updatedLocation != "":
                        node.setRedShiftVolume(updatedLocation,project)

            if node.type == "BM_setRelLoc_Alembic":
                if updatedLocation != "":
                        node.setAlembic(updatedLocation,project)

            if node.type == "BM_setRelLoc_MayaCache":
                if updatedLocation != "":
                        node.setCache(updatedLocation,project)

    
    pass

def getNodesToCopy(filesOnly=False):
    nodes = []

    if filesOnly:
        nodes += cmds.ls(type='file')
        return nodes

    if (getOptionVar("BM_setRelLoc_fileTexture")==1):
        nodes += cmds.ls(type='file')

    if (getOptionVar("BM_setRelLoc_FileReference")==1):
        refs = cmds.ls(type='reference')
        try:
            refs.remove('sharedReferenceNode')
        except:
            pass # i dont care its not here. Thats actually good!
        nodes += refs

    if (getOptionVar("BM_setRelLoc_rsLights")==1):
        #nodes += cmds.ls(type='RedshiftPhysicalLight')
        nodes += cmds.ls(type='RedshiftIESLight')
        #nodes += cmds.ls(type='RedshiftPortalLight')
        nodes += cmds.ls(type='RedshiftDomeLight')

    if (getOptionVar("BM_setRelLoc_rsVolumes")==1):
        nodes += cmds.ls(type='RedshiftVolumeShape')

    if (getOptionVar("BM_setRelLoc_Alembic")==1):
        nodes += cmds.ls(type='AlembicNode')

    if (getOptionVar("BM_setRelLoc_MayaCache")==1):
        nodes += cmds.ls(type='cacheFile')

    if (getOptionVar("BM_setRelLoc_BifrostCache")==1):
        #nodes += cmds.ls(type='file')
        pass

    return nodes

def getNodeInfo(nodes):
    nodeInfo = []
    for node in nodes:
        info = nodesToCopy()
        if ( cmds.nodeType(node)=="file" ):
            try:
                info.getFile(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )

        if ( cmds.nodeType(node)=="reference" ):
            try:
                info.getReference(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )

        if ( cmds.nodeType(node)=="RedshiftIESLight" or
            cmds.nodeType(node)=="RedshiftDomeLight" ):
            try:
                info.getRedShiftLight(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )
        
        if ( cmds.nodeType(node)=="RedshiftVolumeShape" ):
            try:
                info.getRedShiftVolume(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )

        if ( cmds.nodeType(node)=="AlembicNode" ):
            try:
                info.getAlembic(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )

        if ( cmds.nodeType(node)=="cacheFile" ):
            try:
                info.getCache(node)
                nodeInfo.append(info)
            except:
                print ( "Node has no file name." )

    return nodeInfo

def updateSubfolders(nodeInfo,subfolder,addType):
    for node in nodeInfo:
        node.addDir(subfolder,addType)

def moveFilesToSubFolder(subfolder,nodes,addType):
    project = cmds.workspace( q=True, fn=True)

    nodeInfo = getNodeInfo(nodes)
    updateSubfolders(nodeInfo,subfolder,addType)
    
    #do some checks
    goodNodes = []
    for node in nodeInfo:
        if node.nodeFileLoc[:len(project)] != project:
            if not os.path.exists(project+"/"+node.nodeFileLoc) :
                if os.path.exists(node.nodeFileLoc) :
                    goodNodes.append(node)

    setRelLocAndCopy(goodNodes,True,False,True)

def moveIntoSubfolder(subFolder):
    nodes = cmds.ls(type="file")
    moveFilesToSubFolder(subFolder,nodes,"RequiredInsert")


def addSubFolderToSelectedTexture():
    prompt = cmds.promptDialog(title='Add SubFolder', message='Move textures into a new subfolder, or insert folder at the begining of the root relative directory.', button=['Add','Insert','Cancel'], defaultButton='Add', cancelButton='Cancel', dismissString='Cancel')
    
    if prompt == 'Add':
        nodes = cmds.ls(type="file",sl=True)
        subFolder = cmds.promptDialog(q=True,text=True)
        moveFilesToSubFolder(subFolder,nodes,"Add")
    elif prompt == 'Insert':
        nodes = cmds.ls(type="file",sl=True)
        subFolder = cmds.promptDialog(q=True,text=True)
        moveFilesToSubFolder(subFolder,nodes,"RequiredInsert")

        #Gotta clean up our insert mess.
        remove_empty_dirs(cmds.workspace( q=True, fn=True) + "/" +  cmds.workspace(fre="sourceImages") )
    else:
        return