# Copyright 1517 Autodesk, Inc. All rights reserved.
#
# Use of this software is subject to the terms of the Autodesk license
# agreement provided at the time of installation or download, or which
# otherwise accompanies this software in either electronic or hard copy form.

#from builtins import int
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
from maya import OpenMayaUI as omui
from maya import cmds as cmds
from maya import mel as mel
#OS imports
import os
import sys


# 2024 uses PySide2, 2026 uses PySide6
try:
    from PySide6.QtCore import *
    from PySide6.QtGui import *
    from PySide6.QtWidgets import *
except ImportError:
    from PySide2.QtCore import *
    from PySide2.QtGui import *
    from PySide2.QtWidgets import *

#commands
import BM_CreateRenderSetupLayers
if sys.version_info>(3,0):
    import imp
    imp.reload(BM_CreateRenderSetupLayers)
else:
    reload(BM_CreateRenderSetupLayers)



windowName = 'renderSetupTools'
windowWorkspace = windowName + 'WorkspaceControl'

if not 'renderSetupToolsWindow' in globals():
    renderSetupToolsWindow = None

class RenderSetupDockableWidget(MayaQWidgetDockableMixin, QWidget):
    def __init__(self, parent=None):
        super(RenderSetupDockableWidget, self).__init__(parent=parent)
        path = os.path.dirname(os.path.abspath(__file__))

        self.defaultLabel = QLabel()
        self.defaultLabel.setText("Defaults")
        self.defaultLabel.setAlignment(Qt.AlignCenter)

        # Redshift LAYERS
        self.defaultBTN = QPushButton()
        self.defaultBTN.clicked.connect(self.defaultBTNClicked)
        self.defaultBTN.setIcon(QIcon(path+"/icons/Gear.png"))
        self.defaultBTN.setIconSize(QSize(15,15))
        self.defaultBTN.setToolTip("Set Render Settings to default.")

        # Depth LAYERS
        self.depthBTN = QPushButton()
        self.depthBTN.clicked.connect(self.depthBTNClicked)
        self.depthBTN.setIcon(QIcon(path+"/icons/depth.png"))
        self.depthBTN.setIconSize(QSize(15,15))
        self.depthBTN.setToolTip("Adds Depth AOV if none exists.")

        # PLAYBLAST LAYERS
        self.playblastBTN = QPushButton()
        self.playblastBTN.clicked.connect(self.playblastBTNClicked)
        self.playblastBTN.setIcon(QIcon(path+"/icons/play-button.png"))
        self.playblastBTN.setIconSize(QSize(15,15))
        self.playblastBTN.setToolTip("Adds playblast override for farm rendering.")

        self.layersLabel = QLabel()
        self.layersLabel.setText("Organize")
        self.layersLabel.setAlignment(Qt.AlignCenter)

        # RENAME LAYERS
        self.renameBTN = QPushButton()
        self.renameBTN.clicked.connect(self.renameBTNClicked)
        self.renameBTN.setIcon(QIcon(path+"/icons/rename.png"))
        self.renameBTN.setIconSize(QSize(15,15))
        self.renameBTN.setToolTip("Add or Rename the prefix of selected layers.")

        # SORT LAYERS
        self.sortBTN = QPushButton()
        self.sortBTN.clicked.connect(self.sortBTNClicked)
        self.sortBTN.setIcon(QIcon(path+"/icons/sort.png"))
        self.sortBTN.setIconSize(QSize(15,15))
        self.sortBTN.setToolTip("Reorder layers")

        self.layersCreation = QLabel()
        self.layersCreation.setText("Create")
        self.layersCreation.setAlignment(Qt.AlignCenter)

        #Beauty
        self.BeautyBTN = QPushButton()
        self.BeautyBTN.clicked.connect(self.BeautyBTNClicked)
        self.BeautyBTN.setIcon(QIcon(path+"/icons/beautyPass.png"))
        self.BeautyBTN.setIconSize(QSize(15,15))
        self.BeautyBTN.setToolTip("Create Beauty Pass")

        # Diffuse
        self.DiffuseBTN = QPushButton()
        self.DiffuseBTN.clicked.connect(self.DiffuseBTNClicked)
        self.DiffuseBTN.setIcon(QIcon(path+"/icons/diffusePass.png"))
        self.DiffuseBTN.setIconSize(QSize(15,15))
        self.DiffuseBTN.setToolTip("Create Diffuse Pass")

        # AO
        self.AOBTN = QPushButton()
        self.AOBTN.clicked.connect(self.AOBTNClicked)
        self.AOBTN.setIcon(QIcon(path+"/icons/AO_Pass.png"))
        self.AOBTN.setIconSize(QSize(15,15))
        self.AOBTN.setToolTip("Create AO Pass")

        # Fresnel
        self.FresnelBTN = QPushButton()
        self.FresnelBTN.clicked.connect(self.FresnelBTNClicked)
        self.FresnelBTN.setIcon(QIcon(path+"/icons/FresnelPass.png"))
        self.FresnelBTN.setIconSize(QSize(15,15))
        self.FresnelBTN.setToolTip("Create Fresnel Pass")

        # Reflect
        self.ReflectBTN = QPushButton()
        self.ReflectBTN.clicked.connect(self.ReflectBTNClicked)
        self.ReflectBTN.setIcon(QIcon(path+"/icons/ReflectionPass.png"))
        self.ReflectBTN.setIconSize(QSize(15,15))
        self.ReflectBTN.setToolTip("Create Reflect Pass")

        # SSS
        self.SSSBTN = QPushButton()
        self.SSSBTN.clicked.connect(self.SSSBTNClicked)
        self.SSSBTN.setIcon(QIcon(path+"/icons/SSS_PAss.png"))
        self.SSSBTN.setIconSize(QSize(15,15))
        self.SSSBTN.setToolTip("Create SSS Pass")

        # Matte
        self.MatteBTN = QPushButton()
        self.MatteBTN.clicked.connect(self.MatteBTNClicked)
        self.MatteBTN.setIcon(QIcon(path+"/icons/MattePass.png"))
        self.MatteBTN.setIconSize(QSize(15,15))
        self.MatteBTN.setToolTip("Create Matte Pass")

        # UV
        self.UVBTN = QPushButton()
        self.UVBTN.clicked.connect(self.UVBTNClicked)
        self.UVBTN.setIcon(QIcon(path+"/icons/UVPass.png"))
        self.UVBTN.setIconSize(QSize(15,15))
        self.UVBTN.setToolTip("Create UV Pass")

        #TRANSFORM LABEl
        self.transformLabels = QLabel()
        self.transformLabels.setText("Objects")
        self.transformLabels.setAlignment(Qt.AlignCenter)

        #Visiblity
        self.visiblityBTN = QPushButton()
        self.visiblityBTN.clicked.connect(self.visiblityBTNClicked)
        self.visiblityBTN.setIcon(QIcon(path+"/icons/invisible.png"))
        self.visiblityBTN.setIconSize(QSize(15,15))
        self.visiblityBTN.setToolTip("Transform visibilty override.")

        #Visiblity
        self.lightsBTN = QPushButton()
        self.lightsBTN.clicked.connect(self.lightsBTNClicked)
        self.lightsBTN.setIcon(QIcon(path+"/icons/lightGroup.png"))
        self.lightsBTN.setIconSize(QSize(15,15))
        self.lightsBTN.setToolTip("Light Groups")

        self.layersLabel1 = QLabel()
        self.layersLabel1.setText("Shapes")
        self.layersLabel1.setAlignment(Qt.AlignCenter)

        #primary Visiblity
        self.primaryVisiblityBTN = QPushButton()
        self.primaryVisiblityBTN.clicked.connect(self.primaryVisiblityBTNClicked)
        self.primaryVisiblityBTN.setIcon(QIcon(path+"/icons/primaryVisiblity.png"))
        self.primaryVisiblityBTN.setIconSize(QSize(15,15))
        self.primaryVisiblityBTN.setToolTip("Shape visibilty override.")

        #castShadows
        self.castShadowsBTN = QPushButton()
        self.castShadowsBTN.clicked.connect(self.castShadowsBTNClicked)
        self.castShadowsBTN.setIcon(QIcon(path+"/icons/castShadow.png"))
        self.castShadowsBTN.setIconSize(QSize(15,15))
        self.castShadowsBTN.setToolTip("Cast Shadows override")

        #receiveShadows
        self.receiveShadowsBTN = QPushButton()
        self.receiveShadowsBTN.clicked.connect(self.receiveShadowsBTNClicked)
        self.receiveShadowsBTN.setIcon(QIcon(path+"/icons/recieveShadow.png"))
        self.receiveShadowsBTN.setIconSize(QSize(15,15))
        self.receiveShadowsBTN.setToolTip("Recieve Shadows Override")

        #visibleInReflections
        self.visibleInReflectionsBTN = QPushButton()
        self.visibleInReflectionsBTN.clicked.connect(self.visibleInReflectionsBTNClicked)
        self.visibleInReflectionsBTN.setIcon(QIcon(path+"/icons/reflection.png"))
        self.visibleInReflectionsBTN.setIconSize(QSize(15,15))
        self.visibleInReflectionsBTN.setToolTip("Reflections Override")

        #visibleInRefractions
        self.visibleInRefractionsBTN = QPushButton()
        self.visibleInRefractionsBTN.clicked.connect(self.visibleInRefractionsBTNClicked)
        self.visibleInRefractionsBTN.setIcon(QIcon(path+"/icons/refraction.png"))
        self.visibleInRefractionsBTN.setIconSize(QSize(15,15))
        self.visibleInRefractionsBTN.setToolTip("Refractions Override")

        #doubleSided
        self.doubleSidedBTN = QPushButton()
        self.doubleSidedBTN.clicked.connect(self.doubleSidedBTNClicked)
        self.doubleSidedBTN.setIcon(QIcon(path+"/icons/doublesided.png"))
        self.doubleSidedBTN.setIconSize(QSize(15,15))
        self.doubleSidedBTN.setToolTip("Double Sided Override")

        #opposite
        self.oppositeBTN = QPushButton()
        self.oppositeBTN.clicked.connect(self.oppositeBTNClicked)
        self.oppositeBTN.setIcon(QIcon(path+"/icons/opposite.png"))
        self.oppositeBTN.setIconSize(QSize(15,15))
        self.oppositeBTN.setToolTip("Opposite Override")

        #smoothShading
        self.smoothShadingBTN = QPushButton()
        self.smoothShadingBTN.clicked.connect(self.smoothShadingBTNClicked)
        self.smoothShadingBTN.setIcon(QIcon(path+"/icons/smooth.png"))
        self.smoothShadingBTN.setIconSize(QSize(15,15))
        self.smoothShadingBTN.setToolTip("Smoothing Override")

        #motionBlur
        self.motionBlurBTN = QPushButton()
        self.motionBlurBTN.clicked.connect(self.motionBlurBTNClicked)
        self.motionBlurBTN.setIcon(QIcon(path+"/icons/blur.png"))
        self.motionBlurBTN.setIconSize(QSize(15,15))
        self.motionBlurBTN.setToolTip("Motion Blur Override")


        layout = QVBoxLayout()
        layout.setSpacing(3)
        layout.addWidget(self.defaultLabel)
        layout.addWidget(self.defaultBTN)
        layout.addWidget(self.depthBTN)
        layout.addWidget(self.playblastBTN)
        layout.addWidget(self.layersLabel)
        layout.addWidget(self.renameBTN)
        layout.addWidget(self.sortBTN)
        #
        layout.addWidget(self.layersCreation)
        layersLayout1 = QHBoxLayout()
        layersLayout1.setSpacing(3)
        layersLayout2 = QHBoxLayout()
        layersLayout2.setSpacing(3)
        layersLayout3 = QHBoxLayout()
        layersLayout3.setSpacing(3)
        layersLayout4 = QHBoxLayout()
        layersLayout4.setSpacing(3)
        layersLayout1.addWidget(self.BeautyBTN)
        layersLayout1.addWidget(self.DiffuseBTN)
        layersLayout2.addWidget(self.AOBTN)
        layersLayout2.addWidget(self.FresnelBTN)
        layersLayout3.addWidget(self.ReflectBTN)
        layersLayout3.addWidget(self.SSSBTN)
        layersLayout4.addWidget(self.MatteBTN)
        layersLayout4.addWidget(self.UVBTN)
        layout.addLayout(layersLayout1)
        layout.addLayout(layersLayout2)
        layout.addLayout(layersLayout3)
        layout.addLayout(layersLayout4) 
        #
        layout.addWidget(self.transformLabels)
        layout.addWidget(self.visiblityBTN)
        layout.addWidget(self.lightsBTN)
        layout.addWidget(self.layersLabel1) 
        #
        gridlayout1 = QHBoxLayout()
        gridlayout1.setSpacing(3)
        gridlayout2 = QHBoxLayout()
        gridlayout2.setSpacing(3)
        gridlayout3 = QHBoxLayout()
        gridlayout3.setSpacing(3)
        gridlayout4 = QHBoxLayout()
        gridlayout4.setSpacing(3)
        gridlayout5 = QHBoxLayout()
        gridlayout5.setSpacing(3)
        gridlayout1.addWidget(self.primaryVisiblityBTN)
        gridlayout2.addWidget(self.castShadowsBTN)
        gridlayout2.addWidget(self.receiveShadowsBTN)
        gridlayout3.addWidget(self.visibleInReflectionsBTN)
        gridlayout3.addWidget(self.visibleInRefractionsBTN)
        gridlayout4.addWidget(self.doubleSidedBTN)
        gridlayout4.addWidget(self.oppositeBTN)
        gridlayout5.addWidget(self.smoothShadingBTN)
        gridlayout5.addWidget(self.motionBlurBTN)
        layout.addLayout(gridlayout1)
        layout.addLayout(gridlayout2)
        layout.addLayout(gridlayout3)
        layout.addLayout(gridlayout4)
        layout.addLayout(gridlayout5)
        layout.addStretch()
        self.setLayout(layout)
        self.setWindowTitle('Tools')

    def defaultBTNClicked (self):
        mel.eval("source brianUtilities.mel ; setupVrayMeditechDefaults ;")
        pass

    def depthBTNClicked (self):
        BM_CreateRenderSetupLayers.createDepthAOV()
        pass

    def renameBTNClicked (self):
        BM_CreateRenderSetupLayers.RenameRenderLayers()
        pass

    def playblastBTNClicked(self):
        BM_CreateRenderSetupLayers.createPlayblastOverrides()
        pass

    def sortBTNClicked (self):
        BM_CreateRenderSetupLayers.sortRenderLayers()
        pass

    def BeautyBTNClicked (self):
        BM_CreateRenderSetupLayers.createBeautyLayer()
        pass
    
    def DiffuseBTNClicked (self):
        BM_CreateRenderSetupLayers.createDiffuseLayer()
        pass

    def AOBTNClicked (self):
        BM_CreateRenderSetupLayers.createAOLayer()
        pass

    def FresnelBTNClicked (self):
        BM_CreateRenderSetupLayers.createFresnelLayer()
        pass

    def ReflectBTNClicked (self):
        BM_CreateRenderSetupLayers.createReflectLayer()
        pass

    def SSSBTNClicked (self):
        BM_CreateRenderSetupLayers.createSSSLayer()
        pass

    def MatteBTNClicked (self):
        BM_CreateRenderSetupLayers.createMatteLayer()
        pass

    def UVBTNClicked (self):
        BM_CreateRenderSetupLayers.createUVLayer()
        pass

    def visiblityBTNClicked (self):
        BM_CreateRenderSetupLayers.createTransformOverrides('TransformOverrides','visibility',0)
        pass

    def lightsBTNClicked (self):
        BM_CreateRenderSetupLayers.createLightOverrides()
        pass

    def primaryVisiblityBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','primaryVisibility',0)
        pass
    
    def castShadowsBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','castsShadows',0)
        pass

    def receiveShadowsBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','receiveShadows',0)
        pass

    def visibleInReflectionsBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','visibleInReflections',0)
        pass

    def visibleInRefractionsBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','visibleInRefractions',0)
        pass

    def doubleSidedBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','doubleSided',0)
        pass

    def oppositeBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','opposite',0)
        pass

    def smoothShadingBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','smoothShading',0)
        pass

    def motionBlurBTNClicked (self):
        BM_CreateRenderSetupLayers.createShapeOverrides('ShapeOverrides','motionBlur',0)
        pass
    
   

def renderSetupToolsUIScript(restore=False):
    global renderSetupToolsWindow
    global windowName

    if restore == True:
        #print("IM Restoring FIRST")
        # Grab the created workspace control with the following.
        restoredControl = omui.MQtUtil.getCurrentParent()
    
    if renderSetupToolsWindow is None:
        # Create a custom mixin widget for the first time
        #print("IM Creating WINDOW")
        renderSetupToolsWindow = RenderSetupDockableWidget()     
        renderSetupToolsWindow.setObjectName(windowName)
    
    if restore == True:
        #print("IM RESTORING")
        # Add custom mixin widget to the workspace control
        mixinPtr = omui.MQtUtil.findControl(renderSetupToolsWindow.objectName())
        omui.MQtUtil.addWidgetToMayaLayout(int(mixinPtr), int(restoredControl))
    else:
        #print("IM NOT RESTORING")
        # Create a workspace control for the mixin widget by passing all the needed parameters. See workspaceControl command documentation for all available flags.
        renderSetupToolsWindow.show(dockable=True, height=600, width=50, uiScript='import renderSetupWidget\nrenderSetupWidget.renderSetupToolsUIScript(restore=True)')
        try:
            cmds.workspaceControl('renderSetupToolsWorkspaceControl', e=True, dtp=["MayaRenderSetupWindowWorkspaceControl", "left",0], wp="preferred", mw=80)
        except:
            print("Can't attach tools to RenderSetup window.  Check if that window exists.")
    
    
    return renderSetupToolsWindow


def main():
    global renderSetupToolsWindow
    global windowWorkspace

    #fixes workspace is not unique error. but wont crash maya upon startup.
    if cmds.workspaceControl(windowWorkspace, exists=True):
        try:
            cmds.workspaceControl(windowWorkspace, edit=True, close=True)
            cmds.deleteUI(windowWorkspace, control=True)
            renderSetupToolsWindow = None
        except:
            pass

    ui = renderSetupToolsUIScript()
    return ui


if __name__ == '__main__':
    main()

