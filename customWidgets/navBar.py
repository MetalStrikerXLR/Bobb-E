from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

from customWidgets.subMenu import subMenuWidget

# Global Variables
p = Path(__file__).parents[0]


class navBarWidget(QWidget):

    # All initialization parameters go here
    def __init__(self,):
        super(navBarWidget, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\navBar.ui")
        uic.loadUi(UI_file, self)

        # Load Additional Icons
        self.mainScreensIcon = QIcon(os.path.join(Path(__file__).resolve().parent, f"icons\\nav_bar\\gui_tab\\Screens\\screen_purple.svg"))
        self.sectionsIcon = QIcon(os.path.join(Path(__file__).resolve().parent, f"icons\\nav_bar\\gui_tab\\Screens\\screen_blue.svg"))

        self.screenMenu = QMenu()
        self.dialogMenu = QMenu()
        self.entryMenu = QMenu()
        self.buttonMenu = QMenu()

        # Initialize and set Screens sub-menu
        self.screenMenuContent = subMenuWidget()

        self.screensAction = QWidgetAction(self.screenMenu)
        self.screensAction.setDefaultWidget(self.screenMenuContent)

        self.screenMenu.addAction(self.screensAction)
        self.addScreenBtn.setMenu(self.screenMenu)

        # Initialize and set Dialogs sub-menu
        self.dialogMenuContent = subMenuWidget()
        self.dialogMenuContent.removeDefaults()
        self.dialogMenuContent.addSubMenuItem_noIcon("Extern")
        self.dialogMenuContent.addSubMenuItem_noIcon("Intern")
        self.addOutputLabel = self.dialogMenuContent.addSubMenuItem_noIcon("Output")

        self.dialogAction = QWidgetAction(self.dialogMenu)
        self.dialogAction.setDefaultWidget(self.dialogMenuContent)
        self.addOutputLabel.clicked.connect(self.dialogAction.trigger)     # Auto hide Dialog Menu on Click

        self.dialogMenu.addAction(self.dialogAction)
        self.addDialogBtn.setMenu(self.dialogMenu)

        # Initialize and set Buttons sub-menu
        self.buttonsMenuContent = subMenuWidget()
        self.buttonsMenuContent.removeDefaults()
        self.addClickButton = self.buttonsMenuContent.addSubMenuItem_noIcon("Click Button")
        self.buttonsMenuContent.addSubMenuItem_noIcon("Checkbox")
        self.buttonsMenuContent.addSubMenuItem_noIcon("Radio Button")
        self.buttonsMenuContent.addSubMenuItem_noIcon("Switch Control")

        self.buttonsAction = QWidgetAction(self.buttonMenu)
        self.buttonsAction.setDefaultWidget(self.buttonsMenuContent)
        self.addClickButton.clicked.connect(self.buttonsAction.trigger)     # Auto hide Button Menu on Click

        self.buttonMenu.addAction(self.buttonsAction)
        self.addBtnsBtn.setMenu(self.buttonMenu)

        # Initialize and set Entry sub-menu
        self.entryMenuContent = subMenuWidget()
        self.entryMenuContent.removeDefaults()
        self.addSingleEntry = self.entryMenuContent.addSubMenuItem_noIcon("Single Entry")
        self.entryMenuContent.addSubMenuItem_noIcon("Tables")

        self.entryAction = QWidgetAction(self.entryMenu)
        self.entryAction.setDefaultWidget(self.entryMenuContent)
        self.addSingleEntry.clicked.connect(self.entryAction.trigger)     # Auto hide Entry Menu on Click

        self.entryMenu.addAction(self.entryAction)
        self.addEntryBtn.setMenu(self.entryMenu)


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = navBarWidget()
    window.show()
    sys.exit(appli.exec())
