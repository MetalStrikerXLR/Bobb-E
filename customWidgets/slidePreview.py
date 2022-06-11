from PyQt5 import uic
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class slidePreviewWidget(QWidget):

    # All initialization parameters go here
    def __init__(self,):
        super(slidePreviewWidget, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\slidePreview.ui")
        uic.loadUi(UI_file, self)

        self.activeState = False

    def enterEvent(self, *args, **kwargs):
        self.slidePreview.setStyleSheet("border: 2px solid rgb(0, 178, 80);background-color: rgb(220, 225, 244);")
        self.adjustSize()

    def leaveEvent(self, *args, **kwargs):

        if self.activeState:
            self.slidePreview.setStyleSheet("border: 2px solid rgb(0, 178, 80);background-color: rgb(220, 225, 244);")
            self.adjustSize()
        else:
            self.slidePreview.setStyleSheet("border: 2px solid rgb(217, 217, 217);background-color: rgb(220, 225, 244);")
            self.adjustSize()


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = slidePreviewWidget()
    window.show()
    sys.exit(appli.exec())
