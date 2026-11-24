#import PA_Core


##QT IMPORTS

class PA_NewAsset_UI():
    def SetupCheckboxes(self):
        print("I am Ready")
        ##self.ui.useCurrrentProject.stateChanged.connect(self.UpdateProjectNameBox)
        self.ui.useCurrrentProject_NewAsset.clicked.connect(self.UpdateProjectNameBox)
        self.ui.updateName_NewAssets.clicked.connect(self.saveNewAsset)

    def SetupButtons(self):
        pass

    def UpdateProjectNameBox(self):
        print("I have been clicked!")
        self.ui.projectPathInput.text = "I am Awesome!"

    def saveNewAsset(self):
        print ("Asset Saved!")

    def __init__(self, OurUI):
        self.ui = OurUI
        self.SetupCheckboxes()
        self.SetupButtons()

