from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import Qt, QSize, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import *
from customWidgets.windowDesign import designerLineEditWidget, designerLabelWidget, designerOutputLabelWidget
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

        self.activeLogicBuilder = None
        self.addrCapWait = False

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
        self.backBtn_logicMenu.clicked.connect(lambda: self.openSubMenu(1, 1))

        self.itemBlock.clicked.connect(self.selectLogicItem)
        self.conditionBlock.textChanged.connect(lambda: self.activeLogicBuilder.updateLogicCriteria(self.conditionBlock))
        self.logicValBlock.textChanged.connect(lambda: self.activeLogicBuilder.updateLogicCriteria(self.logicValBlock))

    @pyqtSlot()
    def openSubMenu(self, grid_row, grid_col):
        self.stackedWidget.setCurrentIndex(1)

    def openLogicMenu(self, refLogicBuilder):
        self.stackedWidget.setCurrentIndex(2)
        self.activeLogicBuilder = refLogicBuilder
        self.updateLogicMenu()

    def goToHome(self):
        self.stackedWidget.setCurrentIndex(0)

    def openConfigMenu(self, title):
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

        itemName = self.activeLogicBuilder.logicItem['itemName']
        slideNum = self.activeLogicBuilder.logicItem['itemSlideNum']
        condition = self.activeLogicBuilder.condition
        conditionVal = self.activeLogicBuilder.conditionVal

        if itemName is not None and slideNum is not None:
            self.itemBlock.setText(str(itemName) + '\n' + str(slideNum))
        else:
            self.itemBlock.setText("Item")

        if condition is not None:
            self.conditionBlock.setText(str(condition))
        else:
            self.conditionBlock.setText("")

        if conditionVal is not None:
            self.logicValBlock.setText(str(conditionVal))
        else:
            self.logicValBlock.setText("")

    def selectLogicItem(self, recvObj=None, recvActiveSlide=None):

        if type(recvObj) is not designerLineEditWidget:
            if not self.addrCapWait:
                self.addrCapWait = True
                self.itemBlock.setStyleSheet("border: 3px solid rgb(0, 178, 80);background-color: rgb(236, 250, 220);")
                QApplication.setOverrideCursor(Qt.PointingHandCursor)
        else:
            if self.addrCapWait:

                self.activeLogicBuilder.logicItem['itemName'] = recvObj.placeholderText()
                self.activeLogicBuilder.logicItem['itemID'] = recvObj
                self.activeLogicBuilder.logicItem['itemSlideNum'] = recvActiveSlide.slideLabel.text()
                self.activeLogicBuilder.logicItem['itemSlideID'] = recvActiveSlide

                self.itemBlock.setText(str(recvObj.placeholderText()) + "\n" + str(recvActiveSlide.slideLabel.text()))
                self.activeLogicBuilder.updateLogicCriteria(self.itemBlock)

                self.setDefaultSS()
                self.addrCapWait = False
                QApplication.restoreOverrideCursor()

    def cancelSelectLogicItem(self):
        if self.addrCapWait:
            self.setDefaultSS()
            self.addrCapWait = False
            QApplication.restoreOverrideCursor()

    def setDefaultSS(self):
        self.itemBlock.setStyleSheet("border: 3px solid gray;background-color: rgb(236, 250, 220);")


if __name__ == "__main__":
    app = QApplication([])
    window = toolBoxWidget()
    window.show()
    sys.exit(app.exec())
