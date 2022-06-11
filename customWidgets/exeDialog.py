from PyQt5 import uic
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class exeDialog(QDialog):
    saveLocationObtained = pyqtSignal(str, str)

    # All initialization parameters go here
    def __init__(self, ):
        super(exeDialog, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\exeDialog.ui")
        uic.loadUi(UI_file, self)

        self.saveEdit.setText(str(Path(__file__).parents[1]))
        self.nameEdit.setText("MyGUI")

        self.buttonBox.accepted.connect(self.ok_func)
        self.browseBtn.clicked.connect(self.getSaveLocation)

    def getSaveLocation(self):
        # Open File Save Dialog
        options = QFileDialog.Options()
        options |= QFileDialog.DontUseNativeDialog | QFileDialog.DontUseNativeDialog
        browsedLocation = QFileDialog.getExistingDirectory(self, "Select Save File Location",
                                                           str(Path(__file__).parents[1]),
                                                           options=options)

        # Check if selected directory is valid
        if len(browsedLocation) > 0 and browsedLocation is not None:
            self.saveEdit.setText(browsedLocation)

    def ok_func(self):
        saveLocation = self.saveEdit.text()
        saveName = self.nameEdit.text()
        self.saveLocationObtained.emit(saveLocation + "/" + saveName, saveName)


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = exeDialog()
    window.show()
    sys.exit(appli.exec())
