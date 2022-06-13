from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

p = Path(__file__).parents[0]


class toolBoxWidget(QWidget):
    def __init__(self, configuration='command'):
        super(toolBoxWidget, self).__init__()

        # Load Widget UI File
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\toolBox.ui")
        uic.loadUi(UI_file, self)

        if configuration == "interactions":
            self.setIcon(self.btn11, f"icons\\toolBox2\\icon10.svg")
            self.btn11.setObjectName("mouseBtn")
            self.setIcon(self.btn12, f"icons\\toolBox2\\icon11.svg")
            self.btn12.setObjectName("handBtn")
            self.setIcon(self.btn21, f"icons\\toolBox2\\icon12.svg")
            self.btn21.setObjectName("keyboardBtn")
            self.setIcon(self.btn22, f"icons\\toolBox2\\icon13.svg")
            self.btn22.setObjectName("microphoneBtn")
            self.setIcon(self.btn31, f"icons\\toolBox2\\icon14.svg")
            self.btn31.setObjectName("cameraBtn")
            self.setIcon(self.ph32, f"icons\\toolBox2\\icon15.svg")
            self.ph32.setObjectName("commentBtn")

        if configuration == "command":
            self.setIcon(self.btn11, f"icons\\toolBox1\\icon5.svg")
            self.btn11.setObjectName("commandBtn")
            self.setIcon(self.btn12, f"icons\\toolBox1\\icon6.svg")
            self.btn12.setObjectName("splitBtn")
            self.setIcon(self.btn21, f"icons\\toolBox1\\icon7.svg")
            self.btn21.setObjectName("logicBtn")
            self.setIcon(self.btn22, f"icons\\toolBox1\\icon8.svg")
            self.btn22.setObjectName("shareBtn")
            self.setIcon(self.btn31, f"icons\\toolBox1\\icon9.svg")
            self.btn31.setObjectName("calculusBtn")

        # Link signals and slots
        self.configBtn.clicked.connect(lambda: self.configMenu("Interactions"))
        self.backBtn11.clicked.connect(self.goToHome)
        self.btn11_12.clicked.connect(self.openLogicMenu)
        self.backBtn_logicMenu.clicked.connect(self.goToHome)

    @pyqtSlot()
    def openSubMenu(self, grid_row, grid_col):
        self.stackedWidget.setCurrentIndex(1)

    def openLogicMenu(self):
        self.stackedWidget.setCurrentIndex(2)

    def goToHome(self):
        self.stackedWidget.setCurrentIndex(0)

    def configMenu(self, title):
        pass

    def setTitle(self, title):
        self.headingLabel.setText(title)
        self.headingLabel.setFont(QFont("Arial font", 10))
        self.headingLabel.setStyleSheet("QLabel { color : white; font-weight: 700; }")

    def setIcon(self, item, icon_dir):

        if type(item) != QtWidgets.QLabel:
                icon_file = os.path.join(Path(__file__).resolve().parent, icon_dir)
                item.setIcon(QIcon(icon_file))
                item.setIconSize(QSize(200, 200))
                # self.btn11.setGeometry(QRect(1030, 500, 161, 61))
        else:
            placHolder = item.objectName()
            newBtn = QtWidgets.QToolButton()
            newBtn.setObjectName(placHolder.replace('ph', 'btn'))

            containing_layout = item.parent().layout()
            containing_layout.replaceWidget(item, newBtn)

            icon_file = os.path.join(Path(__file__).resolve().parent, icon_dir)
            newBtn.setIcon(QIcon(icon_file))
            newBtn.setIconSize(QSize(200, 200))
            newBtn.setAutoRaise(True)

            # Link Created button to subMenu
            # newBtn.clicked.connect(lambda: self.openSubMenu(1, 1))

    def addBtn(self, grid_row, grid_col):
        pass

    def updateLogicMenu(self):
        pass



if __name__ == "__main__":
    app = QApplication([])
    window = toolBoxWidget()
    window.show()
    sys.exit(app.exec())
