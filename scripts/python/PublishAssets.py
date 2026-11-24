###BUGS FOUND
#[] - external objects (files, alembics, ncache)
#[] - add client data
#[] - add global info .json
#[] - add check for duplicate named assets
#[] - Add autoset project.
#[] - Create check for unused Assets.
#[] - Make so that if files or images are not found we try a relative path.

##OS IMPORTS
import os
import subprocess
import json
import sys

#This class Imports.
from PA_Assets import PA_Core
from PA_Assets import PA_Server
from PA_Assets import PA_Settings_Default
#from PA_Assets import PA_NewAsset_UI

#reload(PA_NewAsset_UI)
if sys.version_info>(3,0):
    import imp
    imp.reload(PA_Core)
    imp.reload(PA_Server)
    imp.reload(PA_Settings_Default)
else:
    reload(PA_Core)
    reload(PA_Server)
    reload(PA_Settings_Default)

##QT IMPORTS
try:
    from PySide6.QtCore import *
    from PySide6.QtWidgets import *
    from PySide6.QtGui import *
    from PySide6 import QtUiTools
    from shiboken6 import wrapInstance
except ImportError:
    from PySide2.QtWidgets import *
    from PySide2.QtCore import *
    from PySide2.QtGui import *
    from PySide2 import QtUiTools
    from shiboken2 import wrapInstance

##Maya Imports
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
import maya.OpenMayaUI as omUI
import maya.cmds as cmds
from maya import mel as mel

MAM_windowName = 'MeditechAssetManager'
MAM_windowWorkspace = MAM_windowName + 'WorkspaceControl'

##CHECK AND DELETE Our Workspace

if not 'MeditechAssetManagerWindow' in globals():
    MeditechAssetManagerWindow = None

##grabs Maya's Main Window
def maya_main_window():
    main_window_pointer= omUI.MQtUtil.mainWindow()
    return wrapInstance(int(main_window_pointer), QWidget)

class PublishAssetsDockable(MayaQWidgetDockableMixin, QWidget):
    def __init__(self, parent=maya_main_window()):
        super(PublishAssetsDockable, self).__init__(parent=parent)
        
        ## Window specific variables.
        self.imageAssetLocation = ""
        self.CurrentlySelectedObject = ""
        self.mainTabOpened = 0
        self.assetTabOpened = 0
        self.init = False
        #self.setObjectName("MeditechAssetManager")
        #load our UI
        self.init_ui()
        self.setWindowTitle("Meditech's Awesome Asset Manager")

        self.load_Settings()
        self.create_layout()
        self.create_Tabs_Functions()
        self.create_connections_NewAssets()
        self.create_connections_ImportAsset()
        self.create_connections_UpdateAsset()
        self.create_connections_TransferAsset()
        self.create_connections_Animation()
        self.create_connections_Render()
        self.create_connections_transferProject()
        self.init = True
        self.figureOutCurrentTabAndUpdateList()
        #self.show()
    

    def init_ui(self):
        path = os.path.dirname(os.path.abspath(__file__)) + '/PA_Assets/PublishAssets.ui'
        ui_file = QFile(path)
        ui_file.open(QFile.ReadOnly)

        loader = QtUiTools.QUiLoader()
        self.ui = loader.load(ui_file, parentWidget=self)

        #print ("Window Created.")
        ui_file.close()

    def load_Settings(self):
        PA_Core.artistName = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_ArtistName, "string" , PA_Settings_Default.artistName )
        self.ui.Settings_ArtistName.setText(PA_Core.artistName)
        self.ui.Settings_ArtistName.textEdited.connect(self.autoSaveUpdateAllTexts)
        
        PA_Core.serverLocOn = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_Use_Server, "int" , PA_Settings_Default.defaultServerLocOn )
        self.ui.Settings_Use_Server.setChecked(PA_Core.serverLocOn)
        self.ui.Settings_Use_Server.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.assetServerLoc = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_Server_Address, "string" , PA_Settings_Default.defaultAssetServerLoc )
        self.ui.Settings_Server_Address.setText(PA_Core.assetServerLoc)
        self.ui.Settings_Server_Address.textEdited.connect(self.autoSaveUpdateAllTexts)

        PA_Core.projectServerLoc = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_Project_Server_Address, "string" , PA_Settings_Default.defaultProjectServerLoc )
        self.ui.Settings_Project_Server_Address.setText(PA_Core.projectServerLoc)
        self.ui.Settings_Project_Server_Address.textEdited.connect(self.autoSaveUpdateAllTexts)

        PA_Core.assetLocation = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_Common_Assets_Location, "string" , PA_Settings_Default.defaultAssetLocation )
        self.ui.Settings_Common_Assets_Location.setText(PA_Core.assetLocation)
        self.ui.Settings_Common_Assets_Location.textEdited.connect(self.autoSaveUpdateAllTexts)
        
        PA_Core.networkFail  = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_NetworkFail, "int" , PA_Settings_Default.defaultNetworkFail )
        self.ui.Settings_NetworkFail.setChecked(PA_Core.networkFail )
        self.ui.Settings_NetworkFail.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.networkDrive = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_NetworkDrive, "string" , PA_Settings_Default.defaultNetworkDrive )
        self.ui.Settings_NetworkDrive.setText(PA_Core.networkDrive)
        self.ui.Settings_NetworkDrive.textEdited.connect(self.autoSaveUpdateAllTexts)

        PA_Core.getJobNamePath  = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_PathUseJobName, "int" , PA_Settings_Default.defaultGetJobNamePath )
        self.ui.Settings_PathUseJobName.setChecked(PA_Core.getJobNamePath )
        self.ui.Settings_PathUseJobName.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.jobNamePath = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_JobName_Path_Position, "int" , PA_Settings_Default.defaultJobNamePath )
        self.ui.Settings_JobName_Path_Position.setValue(PA_Core.jobNamePath)
        self.ui.Settings_JobName_Path_Position.valueChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.getJobCodePath = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_PathUseJobCode, "int" , PA_Settings_Default.defaultGetJobCodePath )
        self.ui.Settings_PathUseJobCode.setChecked(PA_Core.getJobCodePath)
        self.ui.Settings_PathUseJobCode.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.jobCodePath = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_JobCode_Path_Position, "int" , PA_Settings_Default.defaultJobCodePath )
        self.ui.Settings_JobCode_Path_Position.setValue(PA_Core.jobCodePath)
        self.ui.Settings_JobCode_Path_Position.valueChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.jobCodeSeperator = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_JobCodeHasSeperator, "int" , PA_Settings_Default.defaultJobCodeSeperator )
        self.ui.Settings_JobCodeHasSeperator.setChecked(PA_Core.jobCodeSeperator)
        self.ui.Settings_JobCodeHasSeperator.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.jobCodeSeperatorString = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_JobCode_Seperator, "string" , PA_Settings_Default.defaultJobCodeSeperatorString )
        self.ui.Settings_JobCode_Seperator.setText(PA_Core.jobCodeSeperatorString)
        self.ui.Settings_JobCode_Seperator.textEdited.connect(self.autoSaveUpdateAllTexts)

        PA_Core.jobCodeSeperatorPath = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_JobCode_Seperator_Position, "int" , PA_Settings_Default.defaultJobCodeSeperatorPath )
        self.ui.Settings_JobCode_Seperator_Position.setValue(PA_Core.jobCodeSeperatorPath)
        self.ui.Settings_JobCode_Seperator_Position.valueChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.encodeBase64 = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_EncodeBase64, "int" , PA_Settings_Default.defaultJobEncodeBase64 )
        self.ui.Settings_EncodeBase64.setChecked(PA_Core.encodeBase64)
        self.ui.Settings_EncodeBase64.stateChanged.connect(self.autoSaveUpdateAllTexts)
        
        #### ASSET SETTINGS
        PA_Core.CheckTex = PA_Settings_Default.addorgetdefaultsettings(self.ui.CopyFiles_Settings, "int" , PA_Settings_Default.defaultCheckTex )
        self.ui.CopyFiles_Settings.setChecked(PA_Core.CheckTex)
        self.ui.CopyFiles_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)
        
        PA_Core.BinMaterial = PA_Settings_Default.addorgetdefaultsettings(self.ui.CheckMaterials_Settings, "int" , PA_Settings_Default.defaultBinMaterial )
        self.ui.CheckMaterials_Settings.setChecked(PA_Core.BinMaterial)
        self.ui.CheckMaterials_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.RemoveBind = PA_Settings_Default.addorgetdefaultsettings(self.ui.RemoveBind_Settings, "int" , PA_Settings_Default.defaultRemoveBind )
        self.ui.RemoveBind_Settings.setChecked(PA_Core.RemoveBind)
        self.ui.RemoveBind_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.ExportSets = PA_Settings_Default.addorgetdefaultsettings(self.ui.ExportSets_Settings, "int" , PA_Settings_Default.defaultExportSets )
        self.ui.ExportSets_Settings.setChecked(PA_Core.ExportSets)
        self.ui.ExportSets_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.Lambert1Warn = PA_Settings_Default.addorgetdefaultsettings(self.ui.Lambert1_Settings, "int" , PA_Settings_Default.defaultLambert1Warn )
        self.ui.Lambert1_Settings.setChecked(PA_Core.Lambert1Warn)
        self.ui.Lambert1_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)

        PA_Core.SubfolderTex = PA_Settings_Default.addorgetdefaultsettings(self.ui.SubfolderTex_Settings, "int" , PA_Settings_Default.defaultSubfolderTex )
        self.ui.SubfolderTex_Settings.setChecked(PA_Core.SubfolderTex)
        self.ui.SubfolderTex_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)


        PA_Core.removeUnknown = PA_Settings_Default.addorgetdefaultsettings(self.ui.RemoveUnknown_Settings, "int" , PA_Settings_Default.defaultRemoveUnknown )
        self.ui.RemoveUnknown_Settings.setChecked(PA_Core.removeUnknown)
        self.ui.RemoveUnknown_Settings.stateChanged.connect(self.autoSaveUpdateAllTexts)


        ischecked = PA_Settings_Default.addorgetdefaultsettings(self.ui.Settings_AutoSave, "int" , 1 )
        self.ui.Settings_AutoSave.setChecked(ischecked)
        self.ui.Settings_AutoSave.stateChanged.connect(self.autoSaveUpdateAllTexts)

        

        self.ui.Settings_UpdateInformation.clicked.connect(self.updateAllTexts)
        self.ui.Settings_RestoreDefault.clicked.connect(self.restoreDefaults)
        self.ui.MakeCurrentWorkspaceValid.clicked.connect(self.makeCurrentWorkspaceValid)


    def restoreDefaults(self):
        self.ui.Settings_ArtistName.setText(PA_Settings_Default.artistName)
        self.ui.Settings_Use_Server.setChecked(PA_Settings_Default.defaultServerLocOn)
        self.ui.Settings_Server_Address.setText(PA_Settings_Default.defaultAssetServerLoc)
        self.ui.Settings_Project_Server_Address.setText(PA_Settings_Default.defaultProjectServerLoc)
        self.ui.Settings_Common_Assets_Location.setText(PA_Settings_Default.defaultAssetLocation)
        self.ui.Settings_NetworkFail.setChecked(PA_Settings_Default.defaultNetworkFail)
        self.ui.Settings_NetworkDrive.setText(PA_Settings_Default.defaultNetworkDrive)
        self.ui.Settings_PathUseJobName.setChecked(PA_Settings_Default.defaultGetJobNamePath)
        self.ui.Settings_JobName_Path_Position.setValue(PA_Settings_Default.defaultJobNamePath)
        self.ui.Settings_PathUseJobCode.setChecked(PA_Settings_Default.defaultGetJobCodePath)
        self.ui.Settings_JobCode_Path_Position.setValue(PA_Settings_Default.defaultJobCodePath)
        self.ui.Settings_JobCodeHasSeperator.setChecked(PA_Settings_Default.defaultJobCodeSeperator)
        self.ui.Settings_JobCode_Seperator.setText(PA_Settings_Default.defaultJobCodeSeperatorString)
        self.ui.Settings_JobCode_Seperator_Position.setValue(PA_Settings_Default.defaultJobCodeSeperatorPath)
        self.ui.Settings_EncodeBase64.setValue(PA_Settings_Default.defaultJobEncodeBase64)

        self.ui.CopyFiles_Settings.setValue(PA_Settings_Default.defaultCheckTex)
        self.ui.CheckMaterials_Settings.setValue(PA_Settings_Default.defaultBinMaterial)
        self.ui.RemoveBind_Settings.setValue(PA_Settings_Default.defaultRemoveBind)
        self.ui.ExportSets_Settings.setValue(PA_Settings_Default.defaultExportSets)
        self.ui.Lambert1_Settings.setValue(PA_Settings_Default.defaultLambert1Warn)
        self.ui.SubfolderTex_Settings.setValue(PA_Settings_Default.defaultSubfolderTex)
        self.ui.RemoveUnknown_Settings.setValue(PA_Settings_Default.defaultRemoveUnknown)
        self.ui.Settings_RestoreDefault.setChecked(1)
        self.updateAllTexts()
        pass

    def updateAllTexts(self):
        PA_Core.artistName = PA_Settings_Default.setsettings(self.ui.Settings_ArtistName, "string" , self.ui.Settings_ArtistName.text() )
        PA_Core.serverLocOn = PA_Settings_Default.setsettings(self.ui.Settings_Use_Server, "int" , self.ui.Settings_Use_Server.isChecked() )
        PA_Core.assetServerLoc = PA_Settings_Default.setsettings(self.ui.Settings_Server_Address, "string" , self.ui.Settings_Server_Address.text() )
        PA_Core.projectServerLoc = PA_Settings_Default.setsettings(self.ui.Settings_Project_Server_Address, "string" , self.ui.Settings_Project_Server_Address.text() )
        PA_Core.assetLocation = PA_Settings_Default.setsettings(self.ui.Settings_Common_Assets_Location, "string" , self.ui.Settings_Common_Assets_Location.text() )
        PA_Core.networkFail = PA_Settings_Default.setsettings(self.ui.Settings_NetworkFail, "int" , self.ui.Settings_NetworkFail.isChecked() )
        PA_Core.networkDrive = PA_Settings_Default.setsettings(self.ui.Settings_NetworkDrive, "string" , self.ui.Settings_NetworkDrive.text() )
        PA_Core.getJobNamePath = PA_Settings_Default.setsettings(self.ui.Settings_PathUseJobName, "int" , self.ui.Settings_PathUseJobName.isChecked() )
        PA_Core.jobNamePath = PA_Settings_Default.setsettings(self.ui.Settings_JobName_Path_Position, "int" , self.ui.Settings_JobName_Path_Position.value() )
        PA_Core.getJobCodePath = PA_Settings_Default.setsettings(self.ui.Settings_PathUseJobCode, "int" , self.ui.Settings_PathUseJobCode.isChecked() )
        PA_Core.jobCodePath = PA_Settings_Default.setsettings(self.ui.Settings_JobCode_Path_Position, "int" , self.ui.Settings_JobCode_Path_Position.value() )
        PA_Core.jobCodeSeperator = PA_Settings_Default.setsettings(self.ui.Settings_JobCodeHasSeperator, "int" , self.ui.Settings_JobCodeHasSeperator.isChecked() )
        PA_Core.jobCodeSeperatorString = PA_Settings_Default.setsettings(self.ui.Settings_JobCode_Seperator, "string" , self.ui.Settings_JobCode_Seperator.text() )
        PA_Core.jobCodeSeperatorPath = PA_Settings_Default.setsettings(self.ui.Settings_JobCode_Seperator_Position, "int" , self.ui.Settings_JobCode_Seperator_Position.value() )
        PA_Core.encodeBase64 = PA_Settings_Default.setsettings(self.ui.Settings_EncodeBase64, "int" , self.ui.Settings_EncodeBase64.isChecked() )

        PA_Core.CheckTex = PA_Settings_Default.setsettings(self.ui.CopyFiles_Settings, "int" , self.ui.CopyFiles_Settings.isChecked() )
        PA_Core.BinMaterial = PA_Settings_Default.setsettings(self.ui.CheckMaterials_Settings, "int" , self.ui.CheckMaterials_Settings.isChecked() )
        PA_Core.RemoveBind = PA_Settings_Default.setsettings(self.ui.RemoveBind_Settings, "int" , self.ui.RemoveBind_Settings.isChecked() )
        PA_Core.ExportSets = PA_Settings_Default.setsettings(self.ui.ExportSets_Settings, "int" , self.ui.ExportSets_Settings.isChecked() )
        PA_Core.Lambert1Warn = PA_Settings_Default.setsettings(self.ui.Lambert1_Settings, "int" , self.ui.Lambert1_Settings.isChecked() )
        PA_Core.SubfolderTex = PA_Settings_Default.setsettings(self.ui.SubfolderTex_Settings, "int" , self.ui.SubfolderTex_Settings.isChecked() )
        PA_Core.removeUnknown = PA_Settings_Default.setsettings(self.ui.RemoveUnknown_Settings, "int" , self.ui.RemoveUnknown_Settings.isChecked() )

        pass

    def makeCurrentWorkspaceValid(self):
        PA_Core.MakeWorkspaceValid()

    def autoSaveUpdateAllTexts(self):
        PA_Settings_Default.setsettings(self.ui.Settings_AutoSave, "int" , self.ui.Settings_AutoSave.isChecked() )
        if self.ui.Settings_AutoSave.isChecked() :
            self.updateAllTexts()

    def create_layout(self):
        #self.ui.layout().setContentsMargins(6,6,6,6)
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.ui)
        self.setLayout(main_layout)

    def create_Tabs_Functions(self):
        ##get our settings
        curMainTab = PA_Settings_Default.addorgetdefaultsettings(self.ui.Everything_PublishAssets, "int" , 0 )
        self.ui.Everything_PublishAssets.setCurrentIndex(curMainTab)
        self.ui.Everything_PublishAssets.currentChanged.connect(self.updateMainCurrentTabs)
        self.mainTabOpened = self.ui.Everything_PublishAssets.currentIndex()

        curMainTab = PA_Settings_Default.addorgetdefaultsettings(self.ui.AssetsTabs, "int" , 0 )
        self.ui.AssetsTabs.setCurrentIndex(curMainTab)
        self.ui.AssetsTabs.currentChanged.connect(self.updateAssetsCurrentTabs)
        self.assetTabOpened = self.ui.AssetsTabs.currentIndex()

    def updateMainCurrentTabs(self):
        PA_Settings_Default.setsettings(self.ui.Everything_PublishAssets, "int" , self.ui.Everything_PublishAssets.currentIndex() )
        self.mainTabOpened = self.ui.Everything_PublishAssets.currentIndex()
        if self.init:
            self.figureOutCurrentTabAndUpdateList()
        pass

    def updateAssetsCurrentTabs(self):
        PA_Settings_Default.setsettings(self.ui.AssetsTabs, "int" , self.ui.AssetsTabs.currentIndex() )
        self.assetTabOpened = self.ui.AssetsTabs.currentIndex()
        if self.init:
            self.figureOutCurrentTabAndUpdateList()
        pass

    def figureOutCurrentTabAndUpdateList(self):
        #print ( self.mainTabOpened )
        #print ( self.assetTabOpened )

        if self.mainTabOpened == 0:
            if self.assetTabOpened == 0 :
                self.ui.projectPathInput_ImportAsset.setText (PA_Core.GetWorkspace())
                self.UpdateListOfAssets_ImportAsset()
                pass
            if self.assetTabOpened == 1 :
                self.ui.projectPathInput_UpdateAsset.setText (PA_Core.GetWorkspace())
                self.UpdateListOfAssets_UpdateAsset()
                pass
            if self.assetTabOpened == 2 :
                self.ui.projectPathInput_NewAsset.setText (PA_Core.GetWorkspace())
                self.UpdateObjectNameBox_NewAsset()
                pass
            if self.assetTabOpened == 3 :
                self.ui.projectPathInput_transferAsset.setText (PA_Core.GetWorkspace())
                self.UpdateListOfAssets_transferAsset()
                pass
        elif self.mainTabOpened == 1:
            self.ui.projectPathInput_Animation.setText (PA_Core.GetWorkspace())
            self.UpdateListOfAnimations_Animation()
            pass
        elif self.mainTabOpened == 2:
            self.ui.projectPathInput_Render.setText (PA_Core.GetWorkspace())
            self.UpdateListOfAnimations_Render()
            pass
        elif self.mainTabOpened == 3:
            pass
        elif self.mainTabOpened == 4:
            pass


#  _   _ ___ ___   _ _____ ___     _   ___ ___ ___ _____ ___  
# | | | | _ \   \ /_\_   _| __|   /_\ / __/ __| __|_   _/ __| 
# | |_| |  _/ |) / _ \| | | _|   / _ \\__ \__ \ _|  | | \__ \ 
#  \___/|_| |___/_/ \_\_| |___| /_/ \_\___/___/___| |_| |___/ 


    def create_connections_UpdateAsset(self):
        #Project Options
        text = PA_Core.GetWorkspace()
        self.ui.projectPathInput_UpdateAsset.setText (text)
        self.ui.projectPathInput_UpdateAsset.returnPressed.connect(self.NameBox_UpdateAsset)

        self.ui.browseProjects_UpdateAsset.clicked.connect(self.BrowseProjectNameBox_UpdateAsset)
        self.ui.refresh_UpdateAsset.clicked.connect(self.setProjectNameBox_UpdateAsset)
        self.ui.CommonAssets_UpdateAsset.clicked.connect(self.CommonAssets_NameBox_UpdateAsset)

        #Asset Name
        self.ui.UpdateAsset_UpdateAsset.clicked.connect(self.UpdateListOfAssets_UpdateAsset)
        self.ui.AssetList_UpdateAsset.activated.connect(self.UpdateAssetInfo_UpdateAsset)
        
        #Image options
        self.ui.imageBrowseBTN_UpdateAsset.clicked.connect(self.UpdateImagePreviewBTN_UpdateAsset)
        self.ui.copyFromClipboard_UpdateAsset.clicked.connect(self.UpdateImagePreviewWithClipboard_UpdateAsset)
        self.updatedImage = False

        #Tag Options
        self.ui.predefindedTags_ExportAssets.activated.connect(self.UpdateTags_ExportAssets)
        PA_Core.defaultTagList(self.ui.predefindedTags_ExportAssets)

        #Save and Close Options
        self.ui.UpdateAsset_BTN.clicked.connect(self.save_UpdateAsset)
        #self.ui.saveNewVarient.clicked.connect(self.saveNewVarient_UpdateAsset)
        self.ui.openButton_ExportAssets.clicked.connect(self.OpenScene_ExportAssets)
        self.ui.deleteAsset_BTN.clicked.connect(self.delete_UpdateAsset)
        self.ui.renameAsset_ExportAsset.clicked.connect(self.renameAsset)
        self.ui.createAsset_BTN.clicked.connect(self.createAsset)

#Project Definitions!
    def NameBox_UpdateAsset(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_UpdateAsset.text())
        self.UpdateListOfAssets_UpdateAsset()

    def CommonAssets_NameBox_UpdateAsset(self):
        self.ui.projectPathInput_UpdateAsset.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)
        self.UpdateListOfAssets_UpdateAsset()

    def setProjectNameBox_UpdateAsset(self):
        self.ui.projectPathInput_UpdateAsset.setText(PA_Core.AutoSetProject())
        self.UpdateListOfAssets_UpdateAsset()

    def UpdateProjectNameBox_UpdateAsset(self):
        PA_Core.UpdateProjectNameBox ( self.ui.projectPathInput_UpdateAsset )
        self.UpdateListOfAssets_UpdateAsset()
        
    def BrowseProjectNameBox_UpdateAsset(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_UpdateAsset)
        PA_Settings_Default.setsettings(self.ui.projectPathInput_UpdateAsset, "string" , self.ui.projectPathInput_UpdateAsset.text() )
        self.UpdateListOfAssets_UpdateAsset()

#Update Assets
    def UpdateListOfAssets_UpdateAsset(self):
        data = PA_Core.UpdateAssetList(self.ui.AssetList_UpdateAsset,self.ui.projectPathInput_UpdateAsset,None,True)
        self.UpdateAssetInfoBoxes_UpdateAssets(data)


    def UpdateAssetInfo_UpdateAsset(self):
        text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        self.UpdateAssetInfoBoxes_UpdateAssets(data)

    def UpdateAssetInfoBoxes_UpdateAssets(self,data):
        if data != {} and data != None :
            
            if not 'asset_manager_version' in data:
                data = PA_Settings_Default.updateV1JsonToV2 (data)
            
            info = PA_Settings_Default.convertKeyValueToDict (data['asset_information'])

            self.objectName_UpdateAsset = data['asset_name']
            
            self.ui.newName_ExportExisting.setText(data['asset_name'])
            self.ui.ID_ExistingAsset.setText(str(data['id']))
            self.ui.Client_ExistingAsset.setText(data['clientname'])
            self.ui.JobCode_ExistingAsset.setText(data['asset_job_code'])
            path =self.ui.projectPathInput_UpdateAsset.text()

            try:
                if data['clientname'] == "":
                    self.ui.Client_ExistingAsset.setText(PA_Core.GetClientJobFromPath(path,""))
                if data['asset_job_code'] == "":
                    self.ui.JobCode_ExistingAsset.setText(PA_Core.GetClientCodeFromPath(path,""))
            except:
                cmds.confirmDialog(title='Failed to Update Client info', message='I failed to update client info based on your path.  Make sure your path settings are correct.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

            self.ui.checkModeled_UpdateAsset.setChecked(info['assetModeled'])
            self.ui.checkUV_UpdateAsset.setChecked(info['assetUV'])
            self.ui.checkTexture_UpdateAsset.setChecked(info['assetTexture'])
            self.ui.checkShaded_UpdateAsset.setChecked(info['assetShaded'])
            self.ui.checkRig_UpdateAsset.setChecked(info['assetRigged'])
            self.ui.checkSim_UpdateAsset.setChecked(info['assetSimmed'])
            self.ui.notes_UpdateAsset.setPlainText (data['asset_description'])
            self.ui.tags_UpdateAsset.setText (data['asset_tags'])
            self.imageAssetLocation_UpdateAsset = PA_Core.FindImageLocation(data['asset_image'] , self.ui.projectPathInput_UpdateAsset.text() )
            self.updatedImage = False
            PA_Core.UpdateImage(self.imageAssetLocation_UpdateAsset, self.ui.PreviewImage_UpdateAsset,self.ui.screenShot_UpdateAsset)
            pass

#Image file Definitions!
    
    def UpdateImagePreviewBTN_UpdateAsset(self):
        imageFile = PA_Core.ImageBrowse()
        if(imageFile!=None):
            if(len(imageFile)!=0 ):
                self.imageAssetLocation_UpdateAsset = PA_Core.UpdateImage(imageFile[0], self.ui.PreviewImage_UpdateAsset,self.ui.screenShot_UpdateAsset)
                self.updatedImage = True
                print ("Updated Image")

    def UpdateImagePreviewWithClipboard_UpdateAsset(self):
        image = PA_Core.copyFromClipboard()
        try:#2 doesnt care, this is more for py3, so we can abandon this line when fully py3
            image = image.decode('UTF-8')
        except:
            pass

        if (image != "Failed to copy"):
            self.imageAssetLocation_UpdateAsset = PA_Core.UpdateImage(image, self.ui.PreviewImage_UpdateAsset,self.ui.screenShot_UpdateAsset)
            self.updatedImage = True
        else:
            cmds.confirmDialog(title='Unable to grab image from clipboard.', message='Unable to grab image from clipboard. Make sure you copied an image.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

#Tags
    def UpdateTags_ExportAssets(self):
        PA_Core.updateTagWithItem(self.ui.tags_UpdateAsset,self.ui.predefindedTags_ExportAssets)
        pass

#Create Asset Definitions!
    def createAsset(self):
        text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        
        if ( data == {}):
            cmds.confirmDialog(title='Please make sure an item is selected.', message='Please make sure an Item is selectable.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)
            data['asset_manager_version'] = PA_Core.currentManagerVersion

        if (data['asset_file_name'] == "" ):
            cmds.confirmDialog(title='Asset has no file name.', message='Please check for the assets file location.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        prompt =cmds.confirmDialog(title='Create Asset File', message='This will re-create a asset creation file from the published asset if we lost the original asset file. Should we do it!?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        elif prompt =='Yes':
            PA_Core.createAsset(data,text)

        
        

#Save file Definitions!
    def save_UpdateAsset(self):
        text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        
        if ( data == {}):
            cmds.confirmDialog(title='Please make sure an item is selected.', message='Please make sure an Item is selectable.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)
            data['asset_manager_version'] = PA_Core.currentManagerVersion

        #overwrite our settings with new stuff
        data["asset_file_location"] = self.ui.projectPathInput_UpdateAsset.text()
        
        data['id'] = self.ui.ID_ExistingAsset.text()
        data['asset_name'] = self.ui.newName_ExportExisting.text()
        safeNewImage = ""
        if sys.version_info>(3,0):#2 doesnt care, this is more for py3, so we can abandon this line when fully py3
            safeNewImage = self.imageAssetLocation_UpdateAsset.replace("\\","/")
        else:
            safeNewImage = str(self.imageAssetLocation_UpdateAsset.replace("\\","/").encode("utf-8"))

        #safeNewImage = str(self.imageAssetLocation_UpdateAsset.replace("\\","/").encode("utf-8"))
        if (safeNewImage != "" ):
            data['asset_image'] = safeNewImage

        if (data['asset_image'] == "" ):
            cmds.confirmDialog(title='An image is required.', message='An Image could not be found. Please make sure you added an image.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        data['new_asset_image'] = self.updatedImage
        if ( data['id'] == ""):
            data['new_asset_image'] = True
        
        data['clientname'] = self.ui.Client_ExistingAsset.text()
        data['asset_job_code'] = self.ui.JobCode_ExistingAsset.text()
        
        
        info = dict()
        info = PA_Settings_Default.createInformationDictionary(info,"assetModeled",self.ui.checkModeled_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetUV",self.ui.checkUV_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetTexture",self.ui.checkTexture_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetShaded",self.ui.checkShaded_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetRigged",self.ui.checkRig_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetSimmed",self.ui.checkSim_UpdateAsset.isChecked())
        data['asset_information'] = PA_Settings_Default.convertKeyValueToString (info)

        data['asset_description'] = self.ui.notes_UpdateAsset.toPlainText()
        data['asset_tags'] = self.ui.tags_UpdateAsset.text()
        
        returnValue = PA_Core.ExportData ( data , True )
        if returnValue != None:
            self.UpdateListOfAssets_UpdateAsset()

    def renameAsset(self):
        text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        
        if ( data == {}):
            cmds.confirmDialog(title='Please make sure an item is selected.', message='Please make sure an Item is selectable.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)
            data['asset_manager_version'] = PA_Core.currentManagerVersion

        #overwrite our settings with new stuff
        data["asset_file_location"] = self.ui.projectPathInput_UpdateAsset.text()
        
        data['id'] = self.ui.ID_ExistingAsset.text()
        data['asset_name'] = self.ui.newName_ExportExisting.text()
        
        safeNewImage = ""
        if sys.version_info>(3,0):#2 doesnt care, this is more for py3, so we can abandon this line when fully py3
            safeNewImage = self.imageAssetLocation_UpdateAsset.replace("\\","/")
        else:
            safeNewImage = str(self.imageAssetLocation_UpdateAsset.replace("\\","/").encode("utf-8"))

        #safeNewImage = str(self.imageAssetLocation_UpdateAsset.replace("\\","/").encode("utf-8"))
        if (safeNewImage != "" ):
            data['asset_image'] = safeNewImage

        if (data['asset_image'] == "" ):
            cmds.confirmDialog(title='An image is required.', message='An Image could not be found. Please make sure you added an image.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return
        
        data['new_asset_image'] = self.updatedImage
        if ( data['id'] == ""):
            data['new_asset_image'] = True
        
        data['clientname'] = self.ui.Client_ExistingAsset.text()
        data['asset_job_code'] = self.ui.JobCode_ExistingAsset.text()
        
        
        info = dict()
        info = PA_Settings_Default.createInformationDictionary(info,"assetModeled",self.ui.checkModeled_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetUV",self.ui.checkUV_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetTexture",self.ui.checkTexture_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetShaded",self.ui.checkShaded_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetRigged",self.ui.checkRig_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetSimmed",self.ui.checkSim_UpdateAsset.isChecked())
        data['asset_information'] = PA_Settings_Default.convertKeyValueToString (info)

        data['asset_description'] = self.ui.notes_UpdateAsset.toPlainText()
        data['asset_tags'] = self.ui.tags_UpdateAsset.text()

        data = PA_Core.renameFiles(data)

        if data != None:
            PA_Core.ExportData ( data , True )
            self.UpdateListOfAssets_UpdateAsset()



#OPEN file Definitions!
    def OpenScene_ExportAssets(self):
        text = self.ui.AssetList_UpdateAsset.currentText()

        #Check if Text is not blank.
        if text == "" or text == None:
            cmds.confirmDialog(title='Refresh Asset List', message='Please make sure a valid asset is selected. Click Update Asset List button to update the asset list.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)

        workPath = self.ui.projectPathInput_UpdateAsset.text()
        if self.ui.projectPathInput_UpdateAsset.text() != PA_Core.GetWorkspace():
            location = cmds.confirmDialog(title='Asset location not set to project.', message='You want to open a project that is not set to your project. Do you want to copy this asset to your current workspace so you can make a varient? Current Project: ' + PA_Core.GetWorkspace() , button=['Open Original', 'Copy Asset and Open', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
            if location == 'Open Original' :
                PA_Core.SetWorkspace(self.ui.projectPathInput_UpdateAsset.text())
                self.ui.projectPathInput_UpdateAsset.setText(PA_Core.GetWorkspace())
                workPath=PA_Core.GetWorkspace()
            elif location == 'Copy Asset and Open' :
                workPath=PA_Core.GetWorkspace()
                data = PA_Core.CopyAssetToCurrentProject(text,data,workPath,True,True)
                if data == None:
                    return
                
            elif location == 'Cancel' :
                return

        PA_Core.OpenScene(data)

    def saveNewVarient_UpdateAsset(self):
        pass
        """text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        
        if ( data == {}):
            cmds.confirmDialog(title='Please make sure an item is selected.', message='Please make sure an Item is selectable.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)
            data['asset_manager_version'] = PA_Core.currentManagerVersion

        #overwrite our settings with new stuff
        data["asset_file_location"] = self.ui.projectPathInput_UpdateAsset.text()

        #Ask which folder they want the file to be moved to.
        path = cmds.fileDialog2(dir=data["asset_file_location"],cap="Select the new WORKSPACE to move the file to!",fm=1)

        data["asset_file_location"] = path

        data['asset_name'] = self.ui.newName_ExportExisting.text()
        data['asset_image'] = str(self.imageAssetLocation.replace("\\","/").encode("utf-8"))
        data['new_asset_image'] = True
        
        data['id'] = ""

        prompt = cmds.promptDialog(title='Check Client Name', message='Is the client name below correct?',text=PA_Core.GetClientJobFromPath(data["asset_file_location"],"") , button=['OK', 'Cancel'],defaultButton='OK',cancelButton='Cancel',dismissString='Cancel')
        
        if prompt == 'Cancel':
            return
        
        data['clientname'] = cmds.promptDialog(query=True, text=True)

        prompt = cmds.promptDialog(title='Check Client Name', message='Is the client name below correct?',text=PA_Core.GetClientCodeFromPath(data["asset_file_location"],"") , button=['OK', 'Cancel'],defaultButton='OK',cancelButton='Cancel',dismissString='Cancel')
        
        if prompt == 'Cancel':
            return

        data['asset_job_code'] = cmds.promptDialog(query=True, text=True)
        
        info = dict()
        info = PA_Settings_Default.createInformationDictionary(info,"assetModeled",self.ui.checkModeled_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetUV",self.ui.checkUV_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetTexture",self.ui.checkTexture_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetShaded",self.ui.checkShaded_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetRigged",self.ui.checkRig_UpdateAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetSimmed",self.ui.checkSim_UpdateAsset.isChecked())
        data['asset_information'] = PA_Settings_Default.convertKeyValueToString (info)

        data['asset_description'] = self.ui.notes_UpdateAsset.toPlainText()
        data['asset_tags'] = self.ui.tags_UpdateAsset.text()
        
        PA_Core.ExportData ( data , False ,True )
        self.UpdateListOfAssets_UpdateAsset()"""

#Delete Asset?!?!?!?!
    def delete_UpdateAsset(self):
        text = self.ui.AssetList_UpdateAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_UpdateAsset.text())
        if ( data == {}):
            cmds.confirmDialog(title='Can\'t delete.', message='There is no object to delete.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)
            data['asset_manager_version'] = PA_Core.currentManagerVersion

        PA_Core.DeleteAsset(text , data , self.ui.projectPathInput_UpdateAsset.text())
        self.UpdateListOfAssets_UpdateAsset()
    

 # _  _                _               _      
 #| \| |_____ __ __   /_\   ______ ___| |_ ___
 #| .` / -_) V  V /  / _ \ (_-<_-</ -_)  _(_-<
 #|_|\_\___|\_/\_/  /_/ \_\/__/__/\___|\__/__/
                                             

    def create_connections_NewAssets(self):
        #Project Options
        self.ui.projectPathInput_NewAsset.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_NewAsset.returnPressed.connect(self.NameBox_NewAssets)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)

        self.ui.browseProjects_NewAsset.clicked.connect(self.BrowseProjectNameBox_NewAsset)
        self.ui.refresh_NewAsset.clicked.connect(self.setProjectNameBox_NewAsset)
        self.ui.CommonAssets_NewAsset.clicked.connect(self.CommonAssets_NameBox_NewAssets)

        #Object Options
        self.ui.objectName_NewAsset.setText (PA_Core.GetObjectName())
        self.ui.updateName_NewAssets.clicked.connect(self.UpdateObjectNameBox_NewAsset)

        #Image options
        self.ui.imageBrowseBTN_NewAsset.clicked.connect(self.UpdateImagePreviewBTN_NewAsset)
        self.ui.copyFromClipboard_NewAsset.clicked.connect(self.UpdateImagePreviewWithClipboard_NewAsset)

        #Tag Options
        self.ui.predefindedTags_NewAssets.activated.connect(self.UpdateTags_NewAssets)
        PA_Core.defaultTagList(self.ui.predefindedTags_NewAssets)

        #Save and Close Options
        self.ui.saveNewAssetBTN.clicked.connect(self.save_NewAsset)
        #self.ui.closeNewAssetBTN.clicked.connect(self.close)

#Project Definitions!
    def NameBox_NewAssets(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_NewAsset.text())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)

    def CommonAssets_NameBox_NewAssets(self):
        self.ui.projectPathInput_NewAsset.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)

    def setProjectNameBox_NewAsset(self):
        self.ui.projectPathInput_NewAsset.setText(PA_Core.AutoSetProject())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)

    def UpdateProjectNameBox_NewAsset(self):
        PA_Core.UpdateProjectNameBox ( self.ui.projectPathInput_NewAsset )
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)
        
    def BrowseProjectNameBox_NewAsset(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_NewAsset)
        PA_Settings_Default.setsettings(self.ui.projectPathInput_NewAsset, "string" , self.ui.projectPathInput_NewAsset.text() )
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)

#Object Definitions!
    def UpdateObjectNameBox_NewAsset(self):
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_NewAsset)
        PA_Core.UpdateObjectNameBox(self.ui.objectName_NewAsset, self.CurrentlySelectedObject)
        path = self.ui.projectPathInput_NewAsset.text()
        try:
            self.ui.ClientName_NewAsset.setText(PA_Core.GetClientJobFromPath(path,self.ui.ClientName_NewAsset.text()))
            self.ui.JobCode_NewAsset.setText(PA_Core.GetClientCodeFromPath(path,self.ui.JobCode_NewAsset.text()))
        except:
            cmds.confirmDialog(title='Failed to Update Client info', message='I failed to update client info based on your path.  Make sure your path settings are correct.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')


#Image file Definitions!
    def UpdateImagePreviewBTN_NewAsset(self):
        imageFile = PA_Core.ImageBrowse()
        if(imageFile!=None):
            if(len(imageFile)!=0 ):
                self.imageAssetLocation = PA_Core.UpdateImage(imageFile[0], self.ui.PreviewImage_NewAsset, self.ui.screenGroup_NewAsset)

    def UpdateImagePreviewWithClipboard_NewAsset(self):
        image = PA_Core.copyFromClipboard()
        try:#2 doesnt care, this is more for py3, so we can abandon this line when fully py3
            image = image.decode('UTF-8')
        except:
            pass

        if (image != "Failed to copy"):
            self.imageAssetLocation = PA_Core.UpdateImage(image, self.ui.PreviewImage_NewAsset, self.ui.screenGroup_NewAsset)
        else:
            cmds.confirmDialog(title='Unable to grab image from clipboard.', message='Unable to grab image from clipboard. Make sure you copied an image.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')

#Tags
    def UpdateTags_NewAssets(self):
        PA_Core.updateTagWithItem(self.ui.tags_NewAssets,self.ui.predefindedTags_NewAssets)
        pass
            
#Save file Definitions!
    def save_NewAsset(self):
        data = dict()
        data['asset_manager_version'] = PA_Core.currentManagerVersion
        data["asset_file_location"] = self.ui.projectPathInput_NewAsset.text()

        data['asset_name'] = self.ui.objectName_NewAsset.text()
        image = ""
        if sys.version_info>(3,0):#2 doesnt care, this is more for py3, so we can abandon this line when fully py3
            image = self.imageAssetLocation.replace("\\","/")
        else:
            image = str(self.imageAssetLocation.replace("\\","/").encode("utf-8"))

        data['asset_image'] = image
        data['new_asset_image'] = True # This is so the server knows its a new image.
        data['asset_child_id'] = ""
        data['asset_parent_id'] = ""
        data['id'] = "" # we are creating a new.
        data['clientname'] = self.ui.ClientName_NewAsset.text()
        data['asset_job_code'] = self.ui.JobCode_NewAsset.text()

        info = dict()
        info = PA_Settings_Default.createInformationDictionary(info,"assetModeled",self.ui.checkModeled_NewAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetUV",self.ui.checkUV_NewAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetTexture",self.ui.checkTexture_NewAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetShaded",self.ui.checkShaded_NewAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetRigged",self.ui.checkRig_NewAsset.isChecked())
        info = PA_Settings_Default.createInformationDictionary(info,"assetSimmed",self.ui.checkSim_NewAsset.isChecked())
        data['asset_information'] = PA_Settings_Default.convertKeyValueToString (info)

        data['asset_description'] = self.ui.notes_NewAssets.toPlainText()
        data['asset_tags'] = self.ui.tags_NewAssets.text()
        data['asset_manager_version'] = PA_Core.currentManagerVersion

        PA_Core.ExportData ( data , False )


#  ___ __  __ ___  ___  ___ _____     _   ___ ___ ___ _____ 
# |_ _|  \/  | _ \/ _ \| _ \_   _|   /_\ / __/ __| __|_   _|
#  | || |\/| |  _/ (_) |   / | |    / _ \\__ \__ \ _|  | |  
# |___|_|  |_|_|  \___/|_|_\ |_|   /_/ \_\___/___/___| |_|  

    def create_connections_ImportAsset(self):
        #Project Options
        
        self.ui.projectPathInput_ImportAsset.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_ImportAsset.returnPressed.connect(self.NameBox_ImportAsset)
        
        self.ui.browseProjects_ImportAsset.clicked.connect(self.BrowseProjectNameBox_ImportAsset)
        self.ui.refresh_importAssets.clicked.connect(self.setProjectNameBox_ImportAsset)
        self.ui.CommonAssets_ImportAsset.clicked.connect(self.CommonAssets_NameBox_ImportAsset)

        self.ui.UpdateAsset_ImportAsset.clicked.connect(self.UpdateListOfAssets_ImportAsset)
        self.ui.AssetList_ImportAsset.activated.connect(self.UpdateAssetInfo_ImportAsset)
        self.ui.version_ImportAssets.activated.connect(self.versionUpdate_UpdateAssets)
       
        #Refernce, Import and Close Options
        self.ui.OpenOrignalScene_ImportAssets.clicked.connect(self.OpenScene_ImportAssets)
        self.ui.Reference_ImportAsset.clicked.connect(self.ReferenceAssets)
        self.ui.Import_ImportAsset.clicked.connect(self.ImportAssets)
        #self.ui.close_ImportAsset.clicked.connect(self.close)

#Project Definitions!
    def NameBox_ImportAsset(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_ImportAsset.text())
        self.UpdateListOfAssets_ImportAsset()

    def CommonAssets_NameBox_ImportAsset(self):
        self.ui.projectPathInput_ImportAsset.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)
        self.UpdateListOfAssets_ImportAsset()

    def setProjectNameBox_ImportAsset(self):
        self.ui.projectPathInput_ImportAsset.setText(PA_Core.AutoSetProject())
        self.UpdateListOfAssets_ImportAsset()

    def UpdateProjectNameBox_ImportAsset(self):
        PA_Core.UpdateProjectNameBox ( self.ui.projectPathInput_ImportAsset )
        self.UpdateListOfAssets_ImportAsset()
        
    def BrowseProjectNameBox_ImportAsset(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_ImportAsset)
        self.UpdateListOfAssets_ImportAsset()

#Update Assets
    def UpdateListOfAssets_ImportAsset(self):
        data = PA_Core.UpdateAssetList(self.ui.AssetList_ImportAsset,self.ui.projectPathInput_ImportAsset,self.ui.version_ImportAssets)
        self.UpdateAssetInfoBoxes_ImportAssets(data)

    def UpdateAssetInfo_ImportAsset(self):
        text = self.ui.AssetList_ImportAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_ImportAsset.text(),self.ui.version_ImportAssets,True)
        self.UpdateAssetInfoBoxes_ImportAssets(data)

    def versionUpdate_UpdateAssets(self):
        text = self.ui.AssetList_ImportAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_ImportAsset.text(),self.ui.version_ImportAssets)
        self.UpdateAssetInfoBoxes_ImportAssets(data)

    def UpdateAssetInfoBoxes_ImportAssets(self,data):
        if data != None :
            if data != {}:        
                if not 'asset_manager_version' in data:
                    data = PA_Settings_Default.updateV1JsonToV2 (data)

                self.ui.ID_ImportAsset.setText(str(data['id']))
                self.ui.Client_ImportAsset.setText(data['clientname'])
                self.ui.JobCode_ImportAsset.setText(data['asset_job_code'])

                info = PA_Settings_Default.convertKeyValueToDict (data['asset_information'])

                self.ui.checkModeled_ImportAsset.setChecked(info['assetModeled'])
                self.ui.checkUV_ImportAsset.setChecked(info['assetUV'])
                self.ui.checkTexture_ImportAsset.setChecked(info['assetTexture'])
                self.ui.checkShaded_ImportAsset.setChecked(info['assetShaded'])
                self.ui.checkRig_ImportAsset.setChecked(info['assetRigged'])
                self.ui.checkSim_ImportAsset.setChecked(info['assetSimmed'])

                self.ui.notes_ImportAsset.setPlainText (data['asset_description'])
                self.ui.tags_ImportAsset.setText (data['asset_tags'])
                imageImported = PA_Core.FindImageLocation(data['asset_image'] , self.ui.projectPathInput_ImportAsset.text() )
                PA_Core.UpdateImage(imageImported, self.ui.PreviewImage_ImportAsset,self.ui.screenShot_ImportAssets)
        pass

#Export Options
    def OpenScene_ImportAssets(self):
        text = self.ui.AssetList_ImportAsset.currentText()

        #Check if Text is not blank.
        if text == "" or text == None:
            cmds.confirmDialog(title='Refresh Asset List', message='Please make sure a valid asset is selected. Click Update Asset List button to update the asset list.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_ImportAsset.text(),self.ui.version_ImportAssets)
        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)

        workPath = self.ui.projectPathInput_ImportAsset.text()
        if self.ui.projectPathInput_ImportAsset.text() != PA_Core.GetWorkspace():
            location = cmds.confirmDialog(title='Asset location not set to project.', message='You want to open a project that is not set to your project. Do you want to copy this asset to your current workspace so you can make a varient? Current Project: ' + PA_Core.GetWorkspace() , button=['Open Original', 'Copy Asset and Open', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
            if location == 'Open Original' :
                PA_Core.SetWorkspace(self.ui.projectPathInput_ImportAsset.text())
                self.ui.projectPathInput_ImportAsset.setText(PA_Core.GetWorkspace())
                workPath=PA_Core.GetWorkspace()
            elif location == 'Copy Asset and Open' :
                workPath=PA_Core.GetWorkspace()
                data = PA_Core.CopyAssetToCurrentProject(text,data,workPath,True,True)
                if data == None:
                    return
                
            elif location == 'Cancel' :
                return

        PA_Core.OpenScene(data)

    def ImportAssets (self):
        text = self.ui.AssetList_ImportAsset.currentText()

        #Check if Text is not blank.
        if text == "" or text == None:
            cmds.confirmDialog(title='Refresh Asset List', message='Please make sure a valid asset is selected. Click Update Asset List button to update the asset list.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_ImportAsset.text(),self.ui.version_ImportAssets)
        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)

        workPath = self.ui.projectPathInput_ImportAsset.text()
        if self.ui.projectPathInput_ImportAsset.text() != PA_Core.GetWorkspace():
            location = cmds.confirmDialog(title='Asset Project Location Wrong.', message='To Import an asset, it is prefered to have it be in your current workspace. Current Project: ' + PA_Core.GetWorkspace() +' What would you like to do?', button=['Set Workspace to Asset Path', 'Copy Asset to Workspace', 'Import Anyways', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
            if location == 'Set Workspace to Asset Path' :
                PA_Core.SetWorkspace(self.ui.projectPathInput_ImportAsset.text())
                self.ui.projectPathInput_ImportAsset.setText(PA_Core.GetWorkspace())
                workPath=PA_Core.GetWorkspace()
            elif location == 'Copy Asset to Workspace' :
                workPath=PA_Core.GetWorkspace()
                data = PA_Core.CopyAssetToCurrentProject(text,data,workPath,True,True)

                if data == None:
                    return
                
            elif location == 'Cancel' :
                return
            
        
        PA_Core.ImportAsset(text,data,workPath,False)
        

    def ReferenceAssets (self):
        text = self.ui.AssetList_ImportAsset.currentText()

        #Check if Text is not blank.
        if text == "" or text == None:
            cmds.confirmDialog(title='Refresh Asset List', message='Please make sure a valid asset is selected. Click Update Asset List button to update the asset list.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.projectPathInput_ImportAsset.text(),self.ui.version_ImportAssets)
        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)

        workPath = self.ui.projectPathInput_ImportAsset.text()
        if self.ui.projectPathInput_ImportAsset.text() != PA_Core.GetWorkspace():
            location = cmds.confirmDialog(title='Asset Project Location Wrong.', message='To Reference an asset, you must have it be in your current workspace. Current Project: ' + PA_Core.GetWorkspace() +' What would you like to do?', button=['Set Workspace to Asset Path', 'Copy Asset to Workspace', 'Cancel'], defaultButton='Cancel', cancelButton='Cancel', dismissString='Cancel')
            if location == 'Set Workspace to Asset Path' :
                PA_Core.SetWorkspace(self.ui.projectPathInput_ImportAsset.text())
                self.ui.projectPathInput_ImportAsset.setText(PA_Core.GetWorkspace())
                workPath=PA_Core.GetWorkspace()
            elif location == 'Copy Asset to Workspace' :
                workPath=PA_Core.GetWorkspace()
                data = PA_Core.CopyAssetToCurrentProject(text,data,workPath,True,True)
                if data == None:
                    return
                
            elif location == 'Cancel' :
                return

        PA_Core.ImportAsset(text,data,workPath,True)
        

#    _   _  _ ___ __  __   _ _____ ___ ___  _  _  
#   /_\ | \| |_ _|  \/  | /_\_   _|_ _/ _ \| \| | 
#  / _ \| .` || || |\/| |/ _ \| |  | | (_) | .` | 
# /_/ \_\_|\_|___|_|  |_/_/ \_\_| |___\___/|_|\_| 

    def create_connections_Animation(self):
        #Project Options
        self.ui.projectPathInput_Animation.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_Animation.returnPressed.connect(self.NameBox_Animation)
        
        self.ui.browseProjects_Animation.clicked.connect(self.BrowseProjectNameBox_Animation)
        self.ui.refresh_Animation.clicked.connect(self.setProjectNameBox_Animation)
        self.ui.CommonAssets_Animation.clicked.connect(self.CommonAssets_NameBox_Animation)

        #Refernce, Import and Close Options  - RemoveAnimation_Animation
        self.ui.OpenOriginalAnimation_Animation.clicked.connect(self.openOriginalAnimation_Animation)
        self.ui.NewAnimation_Animation.clicked.connect(self.NewAnimation_Animation) 
        self.ui.RemoveAnimation_Animation.clicked.connect(self.removeOriginalAnimation_Animation)      

        self.ui.UpdateAnimation_Animation.clicked.connect(self.UpdateListOfAnimations_Animation)

        self.ui.AnimationList_Animation.activated.connect(self.updateAnimationList)
        
        #self.ui.saveAnimation_NewAnimation.clicked.connect(self.saveAnimation_NewAnimation)
        self.ui.saveAnimation_Animation.clicked.connect(self.saveAnimation_Animation)
        self.ui.animationRadio_Animation.setChecked(True)
        
#Project Definitions!
    def NameBox_Animation(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_Animation.text())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Animation)

    def CommonAssets_NameBox_Animation(self):
        self.ui.projectPathInput_Animation.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Animation)

    def setProjectNameBox_Animation(self):
        self.ui.projectPathInput_Animation.setText(PA_Core.AutoSetProject())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Animation)

    def UpdateProjectNameBox_Animation(self):
        PA_Core.UpdateProjectNameBox (  self.ui.projectPathInput_Animation )
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Animation)
        
    def BrowseProjectNameBox_Animation(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_Animation)
        PA_Settings_Default.setsettings(self.ui.projectPathInput_Animation, "string" , self.ui.projectPathInput_Animation.text() )
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Animation)

#Animation List
    def UpdateListOfAnimations_Animation(self):
        data = PA_Core.UpdateAnimationList(self.ui.AnimationList_Animation,self.ui.projectPathInput_Animation)
        self.UpdateAnimationInfo_Animation(data)
        
    def updateAnimationList(self):
        text = self.ui.AnimationList_Animation.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Animation.text())
        self.UpdateAnimationInfo_Animation(data)

    def UpdateAnimationInfo_Animation(self,data):
        if data != None :
            if data != {}:
                if data['shotType'] == '~Previs':
                    self.ui.previsRadio_Animation.setChecked(True)
                
                if data['shotType'] == 'Animation':
                    self.ui.animationRadio_Animation.setChecked(True)

                self.ui.Shots_Animation.setPlainText (PA_Core.UpdateAnimationShots(data))
                self.ui.notes_Animation.setPlainText (PA_Core.UpdateAnimationNotes(data))
            else:
                self.ui.Shots_Animation.setPlainText ("")
                self.ui.notes_Animation.setPlainText ("")
        else:
            self.ui.Shots_Animation.setPlainText ("")
            self.ui.notes_Animation.setPlainText ("")
        pass

#Save Animation File
    def NewAnimation_Animation(self):
        PA_Core.NewFile()
        pass

    def saveAnimation_NewAnimation (self):
        PA_Core.saveAnimation(self.ui.projectPathInput_Animation,self.ui.animationRadio_Animation,self.ui.AnimationList_Animation,self.ui.notes_Animation.toPlainText(),True)
        self.UpdateListOfAnimations_Animation()
        pass

    def saveAnimation_Animation (self):
        isNew = self.ui.AnimationList_Animation.currentText()
        if isNew =="--New Animation File--":
            PA_Core.saveAnimation(self.ui.projectPathInput_Animation,self.ui.animationRadio_Animation,self.ui.AnimationList_Animation,self.ui.notes_Animation.toPlainText(),True)
        else:
            PA_Core.saveAnimation(self.ui.projectPathInput_Animation,self.ui.animationRadio_Animation,self.ui.AnimationList_Animation,self.ui.notes_Animation.toPlainText())
        self.UpdateListOfAnimations_Animation()
        pass
    
    def openOriginalAnimation_Animation(self):
        text = self.ui.AnimationList_Animation.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Animation.text())
        PA_Core.openOriginalAnimation(data)
        pass

    def removeOriginalAnimation_Animation(self):  
        text = self.ui.AnimationList_Animation.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Animation.text())
        PA_Core.RemoveAnimation(data,text,self.ui.projectPathInput_Animation.text())
        self.UpdateListOfAnimations_Animation()


#  ___ ___ _  _ ___  ___ ___ 
# | _ \ __| \| |   \| __| _ \
# |   / _|| .` | |) | _||   /
# |_|_\___|_|\_|___/|___|_|_\

    def create_connections_Render(self):
        #Project Options
        self.ui.projectPathInput_Render.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_Render.returnPressed.connect(self.NameBox_Render)
            
        self.ui.browseProjects_Render.clicked.connect(self.BrowseProjectNameBox_Render)
        self.ui.refresh_Render.clicked.connect(self.setProjectNameBox_Render)
        self.ui.CommonAssets_Render.clicked.connect(self.CommonAssets_NameBox_Render)

        self.ui.UpdateAnimation_Render.clicked.connect(self.UpdateListOfAnimations_Render)
        self.ui.AnimationList_Render.activated.connect(self.updateRenderList)

        #Refernce, Import and Close Options  - RemoveAnimation_Animation
        self.ui.ReferenceAnimation_Render.clicked.connect(self.referenceAnimation_Render)
        self.ui.OpenRenderFile_Render.clicked.connect(self.openRenderFile_Render)
        self.ui.removeReferences_Render.clicked.connect(self.removeReferencesBTN_Render)

        #Create Reference/Sim File
        self.ui.Create_Reference_Animation.clicked.connect(self.referenceAnimationSim_Render)
        

#Project Definitions!
    def NameBox_Render(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_Render.text())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Render)
        #self.UpdateAnimationInfo_Render()

    def CommonAssets_NameBox_Render(self):
        self.ui.projectPathInput_Render.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)

    def setProjectNameBox_Render(self):
        self.ui.projectPathInput_Render.setText(PA_Core.AutoSetProject())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Render)

    def UpdateProjectNameBox_Render(self):
        PA_Core.UpdateProjectNameBox ( self.ui.projectPathInput_Render )
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Render)
        
    def BrowseProjectNameBox_Render(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_Render)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_Render)

#Render List
    def UpdateListOfAnimations_Render(self):
        data = PA_Core.UpdateAnimationList(self.ui.AnimationList_Render,self.ui.projectPathInput_Render,True)
        self.UpdateAnimationInfo_Render(data)
        
    def updateRenderList(self):
        text = self.ui.AnimationList_Render.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Render.text())
        self.UpdateAnimationInfo_Render(data)

    def UpdateAnimationInfo_Render(self,data):
        if data != None :
            if data != {}:
                self.ui.notes_Render.setPlainText (PA_Core.UpdateAnimationNotes(data))
                self.ui.Shots_Render.setPlainText (PA_Core.UpdateAnimationShots(data))
        pass

    def referenceAnimation_Render(self):
        text = self.ui.AnimationList_Render.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Render.text())
        PA_Core.referenceAnimation(data,text,self.ui.projectPathInput_Render.text())
        self.UpdateListOfAnimations_Render()
        pass

    def referenceAnimationSim_Render(self):
        text = self.ui.AnimationList_Render.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Render.text())
        PA_Core.referenceAnimation(data,text,self.ui.projectPathInput_Render.text(),False)
        self.UpdateListOfAnimations_Render()
        pass

    def openRenderFile_Render(self):
        text = self.ui.AnimationList_Render.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Render.text())
        PA_Core.openRenderAnimationFile(data)

    def removeReferencesBTN_Render(self):
        text = self.ui.AnimationList_Render.currentText()
        data = PA_Core.GetAndReadUpdatedAnimationJson(text,self.ui.projectPathInput_Render.text())
        PA_Core.FinalizeRenderAnimationFile(data,text,self.ui.projectPathInput_Render.text())



#  _____                             __                   _                     _        
# |_   _|  _ _   __ _   _ _    ___  / _|  ___   _ _      /_\    ___  ___  ___  | |_   ___
#   | |   | '_| / _` | | ' \  (_-< |  _| / -_) | '_|    / _ \  (_-< (_-< / -_) |  _| (_-<
#   |_|   |_|   \__,_| |_||_| /__/ |_|   \___| |_|     /_/ \_\ /__/ /__/ \___|  \__| /__/

    def create_connections_TransferAsset(self):
        #Project Options
        self.ui.assetPathInput_transferAsset.setText (PA_Core.GetWorkspace())
        self.ui.assetPathInput_transferAsset.returnPressed.connect(self.NameBox_transferAsset)
        
        self.ui.browseProjectsAssetPath_transferAsset.clicked.connect(self.BrowseProjectNameBox1_transferAsset)
        self.ui.CommonAssetsAssetPath_transferAsset.clicked.connect(self.CommonAssets_NameBox1_transferAsset)

        self.ui.projectPathInput_transferAsset.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_transferAsset.returnPressed.connect(self.NameBox1_transferAsset)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferAsset)

        self.ui.browseProjects_transferAsset.clicked.connect(self.BrowseProjectNameBox_transferAsset)
        self.ui.refresh_transferAsset.clicked.connect(self.setProjectNameBox_transferAsset)
        self.ui.CommonAssets_transferAsset.clicked.connect(self.CommonAssets_NameBox_transferAsset)

        self.ui.UpdateAsset_transferAsset.clicked.connect(self.UpdateListOfAssets_transferAsset)
        self.ui.AssetList_transferAsset.activated.connect(self.UpdateAssetInfo_transferAsset)
       
        #Refernce, Import and Close Options
        self.ui.transferOriginal_transferAsset.clicked.connect(self.transferOriginal_transferAsset)
        self.ui.transferAssets_transferAsset.clicked.connect(self.transferAssets_transferAsset)
        self.ui.transferAll_transferAsset.clicked.connect(self.transferAll_transferAsset)
        #self.ui.close_transferAsset.clicked.connect(self.close)

    
#Project Definitions!
    def NameBox_transferAsset(self):
        #PA_Core.SetWorkspace(self.ui.assetPathInput_transferAsset.text())
        self.UpdateListOfAssets_transferAsset()
    
    def NameBox1_transferAsset(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_transferAsset.text())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferAsset)

    def CommonAssets_NameBox_transferAsset(self):
        self.ui.projectPathInput_transferAsset.setText(PA_Core.assetLocation)
        PA_Core.SetWorkspace(PA_Core.assetLocation)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferAsset)
        
    def CommonAssets_NameBox1_transferAsset(self):
        self.ui.assetPathInput_transferAsset.setText(PA_Core.assetLocation)
        #PA_Core.SetWorkspace(PA_Core.assetLocation)
        self.UpdateListOfAssets_transferAsset()

    def setProjectNameBox_transferAsset(self):
        self.ui.projectPathInput_transferAsset.setText(PA_Core.AutoSetProject())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferAsset)
        
    def BrowseProjectNameBox_transferAsset(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_transferAsset)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferAsset)
        
    def BrowseProjectNameBox1_transferAsset(self):
        PA_Core.BrowseProjectNameBox(self.ui.assetPathInput_transferAsset,False)
        self.UpdateListOfAssets_transferAsset()

#Update Assets
    def UpdateListOfAssets_transferAsset(self):
        data = PA_Core.UpdateAssetList(self.ui.AssetList_transferAsset,self.ui.assetPathInput_transferAsset)
        self.UpdateAssetInfoBoxes_transferAssets(data)

    def UpdateAssetInfo_transferAsset(self):
        text = self.ui.AssetList_transferAsset.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.assetPathInput_transferAsset.text())
        self.UpdateAssetInfoBoxes_transferAssets(data)

    def UpdateAssetInfoBoxes_transferAssets(self,data):
        if data != None :
            if data != {}:        
                if not 'asset_manager_version' in data:
                    data = PA_Settings_Default.updateV1JsonToV2 (data)

                info = PA_Settings_Default.convertKeyValueToDict (data['asset_information'])

                self.ui.checkModeled_transferAsset.setChecked(info['assetModeled'])
                self.ui.checkUV_transferAsset.setChecked(info['assetUV'])
                self.ui.checkTexture_transferAsset.setChecked(info['assetTexture'])
                self.ui.checkShaded_transferAsset.setChecked(info['assetShaded'])
                self.ui.checkRig_transferAsset.setChecked(info['assetRigged'])
                self.ui.checkSim_transferAsset.setChecked(info['assetSimmed'])

                self.ui.notes_transferAsset.setPlainText (data['asset_description'])
                imageImported = PA_Core.FindImageLocation(data['asset_image'] , self.ui.assetPathInput_transferAsset.text() )
                PA_Core.UpdateImage(imageImported, self.ui.PreviewImage_transferAsset,self.ui.screenShot_TransferAsset)
        pass


                                                            
############

    def transferOriginal_transferAsset(self):
        prompt =cmds.confirmDialog(title='Transfer Assets', message='This button is for when you are going to make a completely new asset using the original asset. It will be unrelated. Continue?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        elif prompt =='Yes':
            self.TransferAssets(True)
        pass

    def transferAssets_transferAsset(self):
        prompt =cmds.confirmDialog(title='Transfer Assets', message='This button is for when you are going to make no or minimal changes to an asset. Continue?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        elif prompt =='Yes':
            self.TransferAssets(False,True)
        pass
    
    def transferAll_transferAsset(self):
        prompt =cmds.confirmDialog(title='Transfer Assets', message='This button is for when you are going to change the original asset, update the asset but still have a link/connection to the old asset.  Continue?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        elif prompt =='Yes':
            self.TransferAssets(True,True)
        pass

    def TransferAssets(self,original=False,assets=False):
        text = self.ui.AssetList_transferAsset.currentText()

        #Check if Text is not blank.
        if text == "" or text == None:
            cmds.confirmDialog(title='Refresh Asset List', message='Please make sure a valid asset is selected. Click Update Asset List button to update the asset list.', button=['Ok'], defaultButton='Ok', cancelButton='Ok', dismissString='Ok')
            return

        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.assetPathInput_transferAsset.text(),self.ui.version_ImportAssets)
        if not 'asset_manager_version' in data:
            data = PA_Settings_Default.updateV1JsonToV2 (data)

        #workPath = self.ui.projectPathInput_transferAsset.text()

        workPath=PA_Core.GetWorkspace()
        data = PA_Core.CopyAssetToCurrentProject(text,data,workPath,original,assets)
        if data == None:
            return
        
        if original:
            prompt =cmds.confirmDialog(title='Transfer Assets', message='Files have been copied! Do you want to open the file?', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
            if prompt == 'No':
                return
            elif prompt =='Yes':
                PA_Core.OpenScene(data)
        




#  _____                             __                 ___                              
# |_   _|  _ _   __ _   _ _    ___  / _|  ___   _ _    / __|  __   ___   _ _    ___   ___
#   | |   | '_| / _` | | ' \  (_-< |  _| / -_) | '_|   \__ \ / _| / -_) | ' \  / -_) (_-<
#   |_|   |_|   \__,_| |_||_| /__/ |_|   \___| |_|     |___/ \__| \___| |_||_| \___| /__/

    def create_connections_transferProject(self):
        #Project Options
        self.ui.projectPathInput_transferProject.setText (PA_Core.GetWorkspace())
        self.ui.projectPathInput_transferProject.returnPressed.connect(self.NameBox_transferProject)

        self.ui.refresh_transferProject.clicked.connect(self.setProjectNameBox_transferProject)
        self.ui.browseProjects_transferProject.clicked.connect(self.BrowseProjectNameBox_transferProject)

        self.ui.newProjectPath_transferProject.setText ("")
        self.ui.browseProjectsNew_transferProject.clicked.connect(self.BrowseProjectNameBox1_transferProject)
        self.ui.newProjectPath_transferProject.returnPressed.connect(self.NameBox1_transferProject)
        
        #Refernce, Import and Close Options
        #self.ui.transferOriginal_transferProject.clicked.connect(self.transferOriginal_transferProject)
        #self.ui.transferProjects_transferProject.clicked.connect(self.transferProjects_transferProject)
        self.ui.transferAll_transferProject.clicked.connect(self.transferAll_transferProject)
        #self.ui.close_transferProject.clicked.connect(self.close)

        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferProject)
        PA_Core.checkWorkspaceIsValid(self.ui.newProjectPath_transferProject)

    
#Project Definitions!
    def NameBox_transferProject(self):
        PA_Core.SetWorkspace(self.ui.projectPathInput_transferProject.text())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferProject)

    def NameBox1_transferProject(self):
        PA_Core.SetWorkspace(self.ui.newProjectPath_transferProject.text())
        PA_Core.checkWorkspaceIsValid(self.ui.newProjectPath_transferProject)

    def setProjectNameBox_transferProject(self):
        self.ui.projectPathInput_transferProject.setText(PA_Core.AutoSetProject())
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferProject)
        
    def BrowseProjectNameBox_transferProject(self):
        PA_Core.BrowseProjectNameBox(self.ui.projectPathInput_transferProject)
        PA_Core.checkWorkspaceIsValid(self.ui.projectPathInput_transferProject)
        
    def BrowseProjectNameBox1_transferProject(self):
        PA_Core.BrowseProjectNameBox(self.ui.newProjectPath_transferProject)
        PA_Core.checkWorkspaceIsValid(self.ui.newProjectPath_transferProject)


#Update Assets
    def UpdateListOfAssets_transferProject(self):
        data = PA_Core.UpdateAssetList(self.ui.AssetList_transferProject,self.ui.assetPathInput_transferProject)

    def UpdateAssetInfo_transferProject(self):
        text = self.ui.AssetList_transferProject.currentText()
        data = PA_Core.GetAndReadUpdatedAssetJson(text,self.ui.assetPathInput_transferProject.text())
                                             
############

    
    
    def transferAll_transferProject(self):
        prompt =cmds.confirmDialog(title='Transfer Scenes', message='This button is for when you are going to transfer a whole animation up to the File that is open.', button=['Yes','No'], defaultButton='No', cancelButton='No', dismissString='No')
        if prompt == 'No':
            return
        elif prompt =='Yes':
            self.TransferShots(False,True)
        pass

    def TransferShots(self,optionA,optionB):
        origworkPath=PA_Core.GetWorkspace()
        workPath = self.ui.newProjectPath_transferProject

        PA_Core.CopyShotsToCurrentProject(origworkPath,workPath)



#  ___ _____ _   ___ _____ 
# / __|_   _/_\ | _ \_   _|
# \__ \ | |/ _ \|   / | |  
# |___/ |_/_/ \_\_|_\ |_|  
                          

def MeditechAssetManagerUIScript(restore=False,ev=False):
    global MeditechAssetManagerWindow
    global MAM_windowName
    global MAM_windowWorkspace

    if restore == True:
        # Grab the created workspace control with the following.
        restoredControl = omUI.MQtUtil.getCurrentParent()

    MeditechAssetManagerWindow = None 
    if MeditechAssetManagerWindow is None:
        # Create a custom mixin widget for the first time
        MeditechAssetManagerWindow = PublishAssetsDockable()
        MeditechAssetManagerWindow.setObjectName(MAM_windowName)  
    
    if restore == True :
        mixinPtr = omUI.MQtUtil.findControl(MeditechAssetManagerWindow.objectName())
        omUI.MQtUtil.addWidgetToMayaLayout(int(mixinPtr), int(restoredControl))
    else:
        # Create a workspace control for the mixin widget by passing all the needed parameters. See workspaceControl command documentation for all available flags.
        MeditechAssetManagerWindow.show(dockable=True, loadImmediately=False, height=700, width=400, uiScript='import PublishAssets\nPublishAssets.MeditechAssetManagerUIScript(restore=True)')
    
    
    return MeditechAssetManagerWindow

def main():
    global MAM_windowWorkspace
    global MeditechAssetManagerWindow

    #fixes workspace is not unique error. but wont crash maya upon startup.
    if cmds.workspaceControl(MAM_windowWorkspace, exists=True):
        try:
            cmds.workspaceControl(MAM_windowWorkspace, edit=True, close=True)
            cmds.deleteUI(MAM_windowWorkspace, control=True)
            MeditechAssetManagerWindow = None
        except:
            pass

    ui = MeditechAssetManagerUIScript()
    return ui

if __name__ == "__main__":
    main()


