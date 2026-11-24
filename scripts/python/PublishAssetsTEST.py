##OS IMPORTS
import os

##QT IMPORTS
from PySide2.QtWidgets import *
from PySide2.QtCore import *
from PySide2.QtGui import *
from PySide2 import QtUiTools

##Maya Imports
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin
import maya.OpenMayaUI as omui
import maya.cmds as cmds
from maya import mel as mel

assetManagerWindowName = 'AssetManager'
assetManagerwindowWorkspace = assetManagerWindowName + 'WorkspaceControl'

'''
##CHECK AND DELETE Our Workspace (prevents None Window error)
if cmds.workspaceControl(assetManagerwindowWorkspace, exists=True):
    try:
        cmds.workspaceControl(assetManagerwindowWorkspace, edit=True, close=True)
        cmds.deleteUI(assetManagerwindowWorkspace, control=True)
        assetManagerWindow = None
    except:
        pass

'''

if not 'assetManagerWindow' in globals():
    assetManagerWindow = None

class PublishAssetsDockableWidget(MayaQWidgetDockableMixin, QWidget):
    def __init__(self, parent=None):
        super(PublishAssetsDockableWidget, self).__init__(parent=parent)

        path = os.path.dirname(os.path.abspath(__file__)) + '/PA_Assets/PublishAssets.ui'
        ui_file = QFile(path)
        ui_file.open(QFile.ReadOnly)

        loader = QtUiTools.QUiLoader()
        self.ui = loader.load(ui_file, parentWidget=self)

        #print ("Window Created.")
        ui_file.close()
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.ui)
        self.setLayout(main_layout)
        self.setWindowTitle('Asset Manager')


def AssetManagerUIScript(restore=False):
    global assetManagerWindow
    global assetManagerWindowName

    if restore == True:
        # Grab the created workspace control with the following.
        restoredControl = omui.MQtUtil.getCurrentParent()
    
    if assetManagerWindow is None:
        # Create a custom mixin widget for the first time
        assetManagerWindow = PublishAssetsDockableWidget()     
        assetManagerWindow.setObjectName(assetManagerWindowName)
    
    if restore == True:
        # Add custom mixin widget to the workspace control
        mixinPtr = omui.MQtUtil.findControl(assetManagerWindow.objectName())
        omui.MQtUtil.addWidgetToMayaLayout(int(mixinPtr), int(restoredControl))
    else:
        # Create a workspace control for the mixin widget by passing all the needed parameters. See workspaceControl command documentation for all available flags.
        assetManagerWindow.show(dockable=True, height=600, width=50, uiScript='import PublishAssetsTEST\nPublishAssetsTEST.AssetManagerUIScript(restore=True)')
    
    return assetManagerWindow


def main():
    ui = AssetManagerUIScript()
    return ui


if __name__ == '__main__':
    main()

