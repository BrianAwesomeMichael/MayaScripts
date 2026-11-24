""" 11/3/26
Wraps Maya's existing collectionStaticSelectionWidget to provide a custom
right-click menu for Render Setup collections. This approach preserves
Autodesk's underlying collection functionality and is intended to remain
compatible across as many future Maya upgrades as possible.
"""

import maya.cmds as cmds
import maya.app.renderSetup.views.propertyEditor.collectionStaticSelectionWidget as staticSelectionWidget

try:
    from PySide2.QtCore import Qt
    from PySide2.QtWidgets import QMenu
except ImportError:
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMenu

SHOW_ORIGINAL_MENU_ITEMS = False

CollectionStaticSelectionWidget = staticSelectionWidget.CollectionStaticSelectionWidget

if not hasattr(CollectionStaticSelectionWidget, "_mayaOriginalRightClicked"):
    if hasattr(CollectionStaticSelectionWidget, "_originalRightClicked"):
        CollectionStaticSelectionWidget._mayaOriginalRightClicked = CollectionStaticSelectionWidget._originalRightClicked
    else:
        CollectionStaticSelectionWidget._mayaOriginalRightClicked = CollectionStaticSelectionWidget.rightClicked


def getSelectedCollectionEntries(self):
    selectedNames = set(cmds.ls(selection=True, long=True) or [])
    removeNames = []

    for item in self._items():
        itemName = item.text()
        resolvedNames = cmds.ls(itemName, long=True) or []

        if itemName in selectedNames or selectedNames.intersection(resolvedNames):
            removeNames.append(itemName)

    return removeNames


def removeSelectedSceneObjects(self):
    removeNames = getSelectedCollectionEntries(self)

    if removeNames:
        self._selector.staticSelection.remove(removeNames)


def selectAllInScene(self):
    validNames = [
        item.text() for item in self._items()
        if not self._selector.staticSelection.isMissing(item.text())
        and not self._selector.staticSelection.isFilteredOut(item.text())
    ]

    cmds.select(validNames, replace=True) if validNames else cmds.select(clear=True)


def sortReverseAlphabetically(self):
    self.setSortingEnabled(True)
    self.sortItems(Qt.DescendingOrder)


def clearListHighlighting(self):
    self.clearSelection()
    self.setCurrentRow(-1)


def emptyCollectionList(self):
    self._selector.staticSelection.remove(item.text() for item in self._items())


def rightClickedCustom(self, point):
    if SHOW_ORIGINAL_MENU_ITEMS:
        return self._mayaOriginalRightClicked(point)

    menu = QMenu(self)
    sceneSelection = cmds.ls(selection=True, long=True) or []

    if self.count() == 0:
        addSelectionAction = menu.addAction("Add Selection")
        addSelectionAction.setEnabled(bool(sceneSelection))
        addSelectionAction.triggered.connect(lambda checked=False: self.addEntry())

    else:
        addSelectedAction = menu.addAction("Add Selected")
        addSelectedAction.setEnabled(bool(sceneSelection))
        addSelectedAction.triggered.connect(lambda checked=False: self.addEntry())

        removeSelectedAction = menu.addAction("Remove Selected")
        removeSelectedAction.setEnabled(bool(sceneSelection))
        removeSelectedAction.triggered.connect(lambda checked=False: removeSelectedSceneObjects(self))

        menu.addAction("Select All").triggered.connect(
            lambda checked=False: selectAllInScene(self)
        )

        selectHighlightedAction = menu.addAction("Select Hilighted")
        selectHighlightedAction.setEnabled(bool(self.selectedItems()))
        selectHighlightedAction.triggered.connect(lambda checked=False: self.selectEntry())

        menu.addSeparator()

        removeHighlightedAction = menu.addAction("Remove Hilighted")
        removeHighlightedAction.setEnabled(bool(self.selectedItems()))
        removeHighlightedAction.triggered.connect(lambda checked=False: self.removeEntry())

        menu.addAction("Hilight All").triggered.connect(
            lambda checked=False: self.highlight({item.text() for item in self._items()})
        )

        menu.addAction("Clear Hilighting").triggered.connect(
            lambda checked=False: clearListHighlighting(self)
        )

        menu.addSeparator()

        menu.addAction("Sort Alphabetically").triggered.connect(
            lambda checked=False: self.setSortingEnabled(True)
        )

        menu.addAction("Sort Reverse-Alphabetically").triggered.connect(
            lambda checked=False: sortReverseAlphabetically(self)
        )
        
        menu.addSeparator()
        
        removeInvalidAction = menu.addAction("Remove Invalid")
        removeInvalidAction.triggered.connect(lambda checked=False: self.removeFilteredObjects())

        removeMissingAction = menu.addAction("Remove Missing")
        removeMissingAction.triggered.connect(lambda checked=False: self.removeMissingObjects())

        menu.addAction("Empty Collection").triggered.connect(
            lambda checked=False: emptyCollectionList(self)
        )

    menu.exec_(self.mapToGlobal(point))


CollectionStaticSelectionWidget.rightClicked = rightClickedCustom
