from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class windowOverviewWidget(QWidget):

    # All initialization parameters go here
    def __init__(self,):
        super(windowOverviewWidget, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\windowOverview.ui")
        uic.loadUi(UI_file, self)


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = windowOverviewWidget()
    window.show()
    sys.exit(appli.exec())
