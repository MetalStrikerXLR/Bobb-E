from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class subMenuWidget(QWidget):

    # All initialization parameters go here
    def __init__(self,):
        super(subMenuWidget, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\subMenu.ui")
        uic.loadUi(UI_file, self)

    def addSubMenuItem(self, nameText, iconLocation=None):

        newSubMenuItem = QToolButton()
        newSubMenuItem.setMinimumSize(130, 80)
        newSubMenuItem.setMaximumSize(130, 80)
        newSubMenuItem.setText(nameText)

        if iconLocation is not None:
            newSubMenuItem.setIcon(QIcon(iconLocation))
            newSubMenuItem.setIconSize(QSize(60, 60))
            newSubMenuItem.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)

        self.subMenuLayout.addWidget(newSubMenuItem)

        return newSubMenuItem

    def addSubMenuItem_noIcon(self, nameText):

        newSubMenuItem = QToolButton()
        newSubMenuItem.setMinimumSize(130, 60)
        newSubMenuItem.setMaximumSize(130, 60)
        newSubMenuItem.setText(nameText)

        self.subMenuLayout.addWidget(newSubMenuItem)

        return newSubMenuItem

    def removeDefaults(self):
        self.item1.hide()
        self.item2.hide()

    def hideMenu(self, e):
        print("Hello")

        super().mousePressEvent(e)


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = subMenuWidget()
    window.show()
    sys.exit(appli.exec())
