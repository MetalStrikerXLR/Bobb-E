from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class menuBarWidget(QWidget):

    # All initialization parameters go here
    def __init__(self, parent):
        super(menuBarWidget, self).__init__(parent)

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\menuBar.ui")
        uic.loadUi(UI_file, self)

        self.parent = parent

    def mouseDoubleClickEvent(self, e):
        if self.parent.isMaximized():
            self.parent.showNormal()
        else:
            self.parent.showMaximized()

        super().mouseDoubleClickEvent(e)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            if self.parent.press_control == 0:
                self.pos = e.pos()
                self.main_pos = self.parent.pos()
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.parent.cursor().shape() == Qt.ArrowCursor:
            if self.parent.isMaximized():
                self.parent.showNormal()

            try:
                self.last_pos = e.pos() - self.pos
                self.main_pos += self.last_pos
                self.parent.move(self.main_pos)
            except Exception as excep:
                print("Exception Occured (Can be Ignored):", excep)

        super(menuBarWidget, self).mouseMoveEvent(e)


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = menuBarWidget()
    window.show()
    sys.exit(appli.exec())
