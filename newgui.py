from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

# Import Custom Widgets
from customWidgets.menuBar import menuBarWidget
from customWidgets.navBar import navBarWidget
from customWidgets.slidePreview import slidePreviewWidget
from customWidgets.windowOverview import windowOverviewWidget
from customWidgets.windowDesign import windowDesignWidget, designerButtonWidget, designerLineEditWidget, designStackManager, designerQMdiSubWin, designerLabelWidget, designerOutputLabelWidget
from customWidgets.toolBox import toolBoxWidget
from customWidgets.mapArea import mapAreaWidget
from customWidgets.exeDialog import exeDialog

import codeGen
import PyInstaller.__main__
import re
import os
import sys
import subprocess
from threading import Thread
import pprint
from pathlib import Path

p = Path(__file__).parents[0]

windowTitle = ''
windowSize = (0, 0)

zoomed_GUI = False
zoomed_Process = False
current_navBTNs = ""

mainMonitoringStack = []
mainRemovalStack = []

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)  # enable high-dpi scaling
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)  # use high-dpi icons


# ######################################  Add Screen Pop-Up #############################################

class addScreenPopUp(QWidget):
    window_closed = pyqtSignal()  # this signal is created for the window on window

    def __init__(self, parent=None):
        super(addScreenPopUp, self).__init__(parent)

        self.setWindowTitle("Root/Window Size")
        self.setFixedSize(QSize(400, 200))
        self.setAttribute(Qt.WA_DeleteOnClose)

        self.label = QLabel(self)
        self.label.setText("Name Of Window:")
        self.label.setFont(QFont("Arial font", 12))
        self.label.move(20, 20)

        self.titleEdit = QLineEdit(self)
        self.titleEdit.move(160, 16)
        self.titleEdit.resize(150, 32)
        self.titleEdit.setText("New Window")
        self.centralWidget = QWidget(self)

        # Radio button1
        self.radioButton1 = QRadioButton(self.centralWidget)
        self.radioButton1.setGeometry(QRect(180, 120, 95, 20))
        self.radioButton1.move(20, 80)
        self.radioButton1.setChecked(True)
        # adding signal and slot
        # self.radioButton_male.toggled.connect(self)

        # creating label for the radiobutton 1
        self.label1 = QLabel(self)
        self.label1.setText("Automatic resizing to fit on user's window size")
        self.label1.setFont(QFont("Arial font", 12))
        self.label1.move(40, 80)

        # Radio button 2
        self.radioButton2 = QRadioButton(self.centralWidget)
        self.radioButton2.setGeometry(QRect(180, 150, 95, 20))
        self.radioButton2.move(20, 120)

        # adding signal and slot
        # self.radioButton_female.toggled.connect(self)

        # creating label for the radiobutton 2
        self.label2 = QLabel(self)
        self.label2.setText("Width:")
        self.label2.setFont(QFont("Arial font", 12))
        self.label2.move(40, 120)

        self.widthEdit = QLineEdit(self)
        self.widthEdit.move(95, 115)
        self.widthEdit.resize(60, 32)
        self.widthEdit.setText("200")

        # creating second label  for the radiobutton 2
        self.label3 = QLabel(self)
        self.label3.setText("Height:")
        self.label3.setFont(QFont("Arial font", 12))
        self.label3.move(170, 120)

        self.heightEdit = QLineEdit(self)
        self.heightEdit.move(235, 115)
        self.heightEdit.resize(60, 32)
        self.heightEdit.setText("100")

        # creating push buttons for the pop-up
        self.ok_button = QPushButton('Ok', self)
        self.ok_button.setToolTip('OK')
        self.ok_button.move(230, 170)
        self.ok_button.clicked.connect(self.ok_func)

        # creating push buttons for the pop-up
        self.cancel_button = QPushButton('Cancel', self)
        self.cancel_button.setToolTip('OK')
        self.cancel_button.move(320, 170)
        self.cancel_button.clicked.connect(self.cancel_func)

    @pyqtSlot()
    def cancel_func(self):
        self.close()

    def ok_func(self):
        global windowTitle, windowSize

        if self.radioButton2.isChecked():
            windowTitle = self.titleEdit.text()
            windowSize = (int(self.widthEdit.text()), int(self.heightEdit.text()))
        else:
            windowTitle = self.titleEdit.text()
            windowSize = None

        self.close()
        self.window_closed.emit()

    def keyPressEvent(self, QKeyEvent):

        if QKeyEvent.key() == Qt.Key_Enter or QKeyEvent.key() == Qt.Key_Return:
            self.ok_func()

        if QKeyEvent.key() == Qt.Key_Escape:
            self.cancel_func()


class expandProcessDesigner(QWidget):
    def __init__(self, GUIL, GUIW):
        super().__init__()
        self.GUILayout = GUIL
        self.GUIWidget = GUIW
        self.setLayout(self.GUILayout)

        self.setWindowTitle("GUI")
        self.setMinimumSize(700, 700)

    def closeEvent(self, *args, **kwargs):
        global zoomed_GUI
        super(expandProcessDesigner, self).closeEvent(*args, **kwargs)
        try:
            zoomed_GUI = False
            self.GUIWidget.setLayout(self.GUILayout)
        except Exception as e:
            print(e)


class expandProcessMapping(QWidget):
    def __init__(self, processL, processW):
        super().__init__()
        self.ProcessLayout = processL
        self.ProcessWidget = processW
        self.setLayout(self.ProcessLayout)

        self.setWindowTitle("Process window")
        self.setMinimumSize(700, 700)

    def closeEvent(self, *args, **kwargs):
        global zoomed_Process
        super(expandProcessMapping, self).closeEvent(*args, **kwargs)
        try:
            zoomed_Process = False
            self.ProcessWidget.setLayout(self.ProcessLayout)
        except Exception as e:
            print(e)


class codeViewerPopUp(QWidget):
    window_closed = pyqtSignal()  # this signal is created for the window on window

    def __init__(self, parent=None):
        super(codeViewerPopUp, self).__init__(parent)

        self.setWindowTitle("Code")
        self.setFixedSize(QSize(500, 600))

        self.textViewer = QPlainTextEdit(self)
        self.textViewer.setReadOnly(True)

        self.layout = QVBoxLayout()
        self.layout.addWidget(self.textViewer)
        self.setLayout(self.layout)


class compilerThread(QThread):
    threadComplete = pyqtSignal()

    def __init__(self, saveLoc, name, genCode):
        super(compilerThread, self).__init__()

        self.saveLocation = saveLoc
        self.saveName = name
        self.generatedCode = genCode

    def run(self):

        if not os.path.exists(self.saveLocation):
            os.makedirs(self.saveLocation)

        f = open(self.saveLocation + "/" + self.saveName + ".py", "w")
        f.write(self.generatedCode)
        f.close()

        PyInstaller.__main__.run([
            self.saveLocation + "/" + self.saveName + ".py",
            '--onefile',
            '--distpath', self.saveLocation + '/dist',
            '--workpath', self.saveLocation + '/build',
            '--specpath', self.saveLocation + '/spec',
            '--windowed'
        ])

        if os.path.exists(self.saveLocation + "/" + self.saveName + ".py"):
            os.remove(self.saveLocation + "/" + self.saveName + ".py")

        self.threadComplete.emit()


# #####################################
# ######## Instruktion 002 ############
# #####################################

class mainWindow(QMainWindow):

    unFocusTextEdit = pyqtSignal()

    def __init__(self):
        super(mainWindow, self).__init__()

        # Initialize Flags and variables
        self.COLLAPSE_STATE = 0
        self.activeSlide = None
        self.activeMDI = [None, None, None]  # MDI Holder, MDI Area, StackManager
        self.activeSubWindow = None
        self.changedWidget = None
        self.changedWidget2 = None
        self.buttonID = 0
        self.outputID = 0
        self.labelID = 0
        self.singleEntryID = 0
        self.slideStack = []
        self.press_control = 0
        self.buildInstructions = {}
        self.codeViewer = codeViewerPopUp()

        self.collapseIcon = os.path.join(Path(__file__).resolve().parent,
                                         f"customWidgets\\icons\\window_designer\\back_white.svg")
        self.uncollapseIcon = os.path.join(Path(__file__).resolve().parent,
                                           f"customWidgets\\icons\\window_designer\\forward_white.svg")
        self.addSlideIcon = os.path.join(Path(__file__).resolve().parent,
                                         f"customWidgets\\icons\\window_overview\\add_blue.svg")

        # Set Window to Frameless
        self.setWindowFlags(Qt.FramelessWindowHint)

        # Create main widget to hold Menu Bar and Nav Bar
        self.mainW = QWidget()
        self.mainW.setObjectName('MainWindow')
        self.mainW.setStyleSheet("#MainWindow{background-color:white;}")

        self.mainL = QVBoxLayout()
        self.mainL.setContentsMargins(0, 0, 0, 0)

        # Create body widget to hold Window Overview, Window Designer, Mapping Area and the Tool Box
        self.bodyW = QWidget()
        self.bodyL = QHBoxLayout()

        # #########################################  Menu Bar ################################################

        # Load Menu Bar Widget and add to Main Vertical Layout
        self.menuBar = menuBarWidget(self)
        self.mainL.addWidget(self.menuBar)

        # Connect Menu Bar buttons to slots
        self.menuBar.minimizeBtn.clicked.connect(self.showMinimized)
        self.menuBar.maximizeBtn.clicked.connect(self.setWindowSize)
        self.menuBar.closeBtn.clicked.connect(self.close)

        # ######################################  Navigation Bar #############################################

        # Load Menu Bar Widget and add to Main Vertical Layout
        self.navBar = navBarWidget()
        self.mainL.addWidget(self.navBar)

        # Connect Nav Bar buttons to slots
        self.navBar.addSlideBtn.clicked.connect(self.addSlide)
        self.navBar.deleteSlideBtn.clicked.connect(self.deleteSlide)
        self.navBar.screenMenuContent.item1.clicked.connect(self.getScreenInfo)
        self.navBar.addClickButton.clicked.connect(self.addButtonToSubWin)
        self.navBar.addSingleEntry.clicked.connect(self.addSingleEntryToSubWin)
        self.navBar.addTextBtn.clicked.connect(self.addLabelToSubWin)
        self.navBar.addOutputLabel.clicked.connect(self.addOutputLabelToSubWin)
        self.navBar.playBtn.clicked.connect(self.runCode)
        self.navBar.playAllBtn.clicked.connect(self.runCodeMulti)
        self.navBar.viewCodeBtn.clicked.connect(self.viewCode)
        self.navBar.exitBtn.clicked.connect(self.displaySaveDialog)

        # #################################  Main Body - Window Overview ####################################

        self.windowOverview = windowOverviewWidget()

        self.mainSlide = slidePreviewWidget()
        self.slideStack.append(self.mainSlide)
        self.activeSlide = self.mainSlide
        self.activeSlide.activeState = True
        self.activeSlide.slidePreview.setStyleSheet("border: 2px solid rgb(0, 178, 80);background-color: rgb(220, 225, 244);")

        self.mainSlide.slideLabel.setText(str(self.slideStack.index(self.mainSlide) + 1) + "- New Slide")
        self.mainSlide.newSlideBtn.setIcon(QIcon(self.addSlideIcon))

        self.windowOverview.slideContainerLayout.addWidget(self.mainSlide)

        self.bodyL.addWidget(self.windowOverview)

        # Connect Window Overview buttons to slot
        self.mainSlide.slidePreview.clicked.connect(lambda: self.mappingArea.slideAddrCapture(self.mainSlide))
        self.mainSlide.slidePreview.clicked.connect(lambda: self.mappingArea.commandSlideLink(self.mainSlide))

        # #################################  Main Body - Window Design ####################################

        self.expandDesignerWidget = QWidget()
        self.expandDesignerLayout = QVBoxLayout()
        self.expandDesignerLayout.setAlignment(Qt.AlignTop)
        self.expandDesignerLayout.setContentsMargins(0, 0, 0, 0)

        # Load Window Designer Widget and add to Expandable Widget Layout
        self.windowDesigner = windowDesignWidget(self.buildInstructions)
        self.expandDesignerLayout.addWidget(self.windowDesigner)
        self.expandDesignerWidget.setLayout(self.expandDesignerLayout)
        self.activeMDI[0] = self.windowDesigner.mainHolderMDI
        self.activeMDI[1] = self.windowDesigner.designAreaMDI1
        self.activeMDI[2] = self.windowDesigner.defaultStackManager

        self.windowDesigner.slideLabel.setText(self.activeSlide.slideLabel.text())
        self.windowDesigner.slideLabel.setStyleSheet("QLabel{ font-size:10pt; font-weight:700; color:#ffffff;}")

        # Add MDI Area to Window Blueprint
        self.buildInstructions[self.activeSlide] = {}

        # Add Expandable Widget to Body layout
        self.bodyL.addWidget(self.expandDesignerWidget)

        # Connect Window Designer buttons to slots
        self.windowDesigner.collapseBtn.clicked.connect(self.collapseOverview)
        self.windowDesigner.expandBtn.clicked.connect(self.expandDesigner)
        self.windowDesigner.undoBtn.clicked.connect(self.undoHandler)
        self.windowDesigner.redoBtn.clicked.connect(self.redoHandler)

        # Connection based on both Window Overview and Designer
        self.mainSlide.slidePreview.clicked.connect(
            lambda: self.selectSlide(self.mainSlide, self.windowDesigner.mainHolderMDI,
                                     self.windowDesigner.designAreaMDI1, self.windowDesigner.defaultStackManager))

        # #################################  Main Body - Mapping Area ####################################

        self.expandMappingWidget = QWidget()
        self.expandMappingLayout = QVBoxLayout()
        self.expandMappingLayout.setAlignment(Qt.AlignTop)
        self.expandMappingLayout.setContentsMargins(0, 0, 0, 0)

        # Load Mapping Area Widget and add to Expandable Widget Layout
        self.mappingArea = mapAreaWidget()
        self.expandMappingLayout.addWidget(self.mappingArea)
        self.expandMappingWidget.setLayout(self.expandMappingLayout)

        # Add Expandable Widget to Body layout
        self.bodyL.addWidget(self.expandMappingWidget)

        # Connect Mapping Area buttons to slots
        self.mappingArea.expandBtn.clicked.connect(self.expandMappingArea)
        self.mappingArea.undoBtn.clicked.connect(self.undoHandler)
        self.mappingArea.redoBtn.clicked.connect(self.redoHandler)

        # #################################  Main Body - Tool Box ####################################

        # Create a QFrame to hold the Toolboxes
        self.toolBoxFrame = QFrame()

        # Define a vertical layout
        self.toolBoxLayout = QVBoxLayout()
        self.toolBoxLayout.setContentsMargins(0, 0, 0, 0)
        self.toolBoxLayout.setAlignment(Qt.AlignHCenter | Qt.AlignTop)

        # Create and initialize the Command ToolBox Widget
        self.commandToolBox = toolBoxWidget()

        # Create and initialize the Interactions ToolBox Widget
        self.interactionsToolBox = toolBoxWidget("interactions")
        self.interactionsToolBox.setTitle("Interactions")

        # Add created Widget to the vertical layout
        self.toolBoxLayout.addWidget(self.commandToolBox)
        self.toolBoxLayout.addWidget(self.interactionsToolBox)

        # Assign the layout to QFrame and add the QFrame to the main body layout
        self.toolBoxFrame.setLayout(self.toolBoxLayout)
        self.bodyL.addWidget(self.toolBoxFrame)

        # Connect Tool Box buttons to slots
        self.commandToolBox.btn11.clicked.connect(lambda: self.commandToolBox.openSubMenu(1, 1))
        # self.commandToolBox.btn11_11.clicked.connect(self.mappingArea.createPlaceHolder)
        self.commandToolBox.btn11_11.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_11))
        self.commandToolBox.btn11_11.clicked.connect(self.updateMonitoringStack)

        self.commandToolBox.btn11_12.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_12))
        self.commandToolBox.btn11_12.clicked.connect(self.updateMonitoringStack)

        self.commandToolBox.btn11_13.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_13))
        self.commandToolBox.btn11_13.clicked.connect(self.updateMonitoringStack)

        self.commandToolBox.btn11_14.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_14))
        self.commandToolBox.btn11_14.clicked.connect(self.updateMonitoringStack)

        self.commandToolBox.btn11_21.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_21))
        self.commandToolBox.btn11_21.clicked.connect(self.updateMonitoringStack)

        self.commandToolBox.btn11_22.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn11_22))
        self.commandToolBox.btn11_22.clicked.connect(self.updateMonitoringStack)

        # self.commandToolBox.btn12.clicked.connect(self.mappingArea.createSplitter)
        self.commandToolBox.btn12.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.commandToolBox.btn12))
        self.commandToolBox.btn12.clicked.connect(self.updateMonitoringStack)

        self.interactionsToolBox.btn11.clicked.connect(lambda: self.mappingArea.toolBoxEventMonitor(self.interactionsToolBox.btn11))
        self.interactionsToolBox.btn11.clicked.connect(self.updateMonitoringStack)

        self.mappingArea.startSlideCrated.connect(self.updateMonitoringStack)
        self.mappingArea.actionAssigned.connect(self.updateMonitoringStack)

        self.mappingArea.defineCriteria.connect(self.commandToolBox.openLogicMenu)
        self.mappingArea.openSubMenu.connect(lambda: self.commandToolBox.openSubMenu(1, 1))

        self.mappingArea.updateMainStack.connect(self.updateMonitoringStack)

        self.saveExeDialog = exeDialog()
        self.saveExeDialog.saveLocationObtained.connect(self.executeCompile)

        self.compileInfoBox = QMessageBox()
        self.compileInfoBox.setIcon(QMessageBox.Information)
        self.compileInfoBox.setWindowFlags(Qt.CustomizeWindowHint | Qt.WindowTitleHint)
        self.compileInfoBox.addButton(QMessageBox.Ok)
        self.compileInfoBox.button(QMessageBox.Ok).hide()

        self.compileInfoBox.setText("Compilation in progress, this may take some time....")
        self.compileInfoBox.setInformativeText("This Info Message will automatically close when compilation is completed.")
        self.compileInfoBox.setWindowTitle("Please Wait...")

        # -----------------end of main body---------------

        self.bodyW.setLayout(self.bodyL)
        self.mainL.addWidget(self.bodyW)
        self.mainW.setLayout(self.mainL)
        self.setCentralWidget(self.mainW)

    def displaySaveDialog(self):
        if len(self.activeMDI[1].subWindowList()) > 0 and self.activeMDI[1].subWindowList()[-1].isVisible() is True:
            self.saveExeDialog.show()
        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("No Main Screen to Compile. Please create a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def executeCompile(self, saveLocation, saveName):
        # generatedCode = self.updateBuildInstructions()
        generatedCode = self.updateBuildInstructionsMulti()
        self.compileInfoBox.show()

        self.thread = compilerThread(saveLocation, saveName, generatedCode)
        self.thread.threadComplete.connect(self.closeCompileInfoBox)
        self.thread.start()

    def closeCompileInfoBox(self):
        self.compileInfoBox.hide()

    def viewCode(self):
        if len(self.activeMDI[1].subWindowList()) > 0 and self.activeMDI[1].subWindowList()[-1].isVisible() is True:
            # To display current Slide Code
            # generatedCode = self.updateBuildInstructions()
            #
            # self.codeViewer.textViewer.setPlainText(generatedCode)
            # self.codeViewer.show()

            generatedCode = self.updateBuildInstructionsMulti()

            self.codeViewer.textViewer.setPlainText(generatedCode)
            self.codeViewer.show()
        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("No Code Available. Please create a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def runCode(self):

        if len(self.activeMDI[1].subWindowList()) > 0 and self.activeMDI[1].subWindowList()[-1].isVisible() is True:
            tempProcess = Thread(target=self.viewDesignedWindow)
            tempProcess.start()
        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("No Main Screen to display. Please create a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def runCodeMulti(self):

        if len(self.slideStack) > 0:
            # if len(self.activeMDI[1].subWindowList()) > 0 and self.activeMDI[1].subWindowList()[-1].isVisible() is True:
            tempProcess = Thread(target=self.viewAllDesignedWindow)
            tempProcess.start()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("No Main Screen to display. Please create a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def viewDesignedWindow(self):
        generatedCode = self.updateBuildInstructions()
        subprocess.call([sys.executable, '-c', generatedCode])

    def viewAllDesignedWindow(self):
        generatedCode = self.updateBuildInstructionsMulti()
        subprocess.call([sys.executable, '-c', generatedCode])

    def updateBuildInstructions(self):
        # Get updated value of Objects and generate code

        for widgetObject in self.buildInstructions[self.activeSlide]:
            if type(widgetObject) == designerQMdiSubWin:
                self.buildInstructions[self.activeSlide][widgetObject]['title'] = widgetObject.windowTitle()
                self.buildInstructions[self.activeSlide][widgetObject]['geometry'] = widgetObject.geometry()

            if type(widgetObject) == designerButtonWidget:
                self.buildInstructions[self.activeSlide][widgetObject]['text'] = widgetObject.text()
                self.buildInstructions[self.activeSlide][widgetObject]['geometry'] = widgetObject.geometry()

            if type(widgetObject) == designerLineEditWidget:
                self.buildInstructions[self.activeSlide][widgetObject]['text'] = widgetObject.text()
                self.buildInstructions[self.activeSlide][widgetObject]['geometry'] = widgetObject.geometry()

            if type(widgetObject) == designerLabelWidget:
                self.buildInstructions[self.activeSlide][widgetObject]['text'] = widgetObject.text()
                self.buildInstructions[self.activeSlide][widgetObject]['geometry'] = widgetObject.geometry()

            if type(widgetObject) == designerOutputLabelWidget:
                self.buildInstructions[self.activeSlide][widgetObject]['text'] = widgetObject.text()
                self.buildInstructions[self.activeSlide][widgetObject]['geometry'] = widgetObject.geometry()

        # print("----------------------------------------------------")
        # pp = pprint.PrettyPrinter(depth=3)
        # pp.pprint(self.buildInstructions)
        # print("----------------------------------------------------")

        codeText = codeGen.generateCode(self.buildInstructions, self.activeSlide)
        return codeText

    def updateBuildInstructionsMulti(self):
        # Get updated value of Objects and generate code
        for windowToUpdate in self.buildInstructions:
            for widgetObject in self.buildInstructions[windowToUpdate]:

                if type(widgetObject) == designerQMdiSubWin:
                    self.buildInstructions[windowToUpdate][widgetObject]['title'] = widgetObject.windowTitle()
                    self.buildInstructions[windowToUpdate][widgetObject]['geometry'] = widgetObject.geometry()
                    # self.buildInstructions[windowToUpdate][widgetObject]['visible'] = widgetObject.isVisible()

                if type(widgetObject) == designerButtonWidget:
                    self.buildInstructions[windowToUpdate][widgetObject]['text'] = widgetObject.text()
                    self.buildInstructions[windowToUpdate][widgetObject]['geometry'] = widgetObject.geometry()

                if type(widgetObject) == designerLineEditWidget:
                    self.buildInstructions[windowToUpdate][widgetObject]['text'] = widgetObject.text()
                    self.buildInstructions[windowToUpdate][widgetObject]['geometry'] = widgetObject.geometry()

                if type(widgetObject) == designerLabelWidget:
                    self.buildInstructions[windowToUpdate][widgetObject]['text'] = widgetObject.text()
                    self.buildInstructions[windowToUpdate][widgetObject]['geometry'] = widgetObject.geometry()

                if type(widgetObject) == designerOutputLabelWidget:
                    self.buildInstructions[windowToUpdate][widgetObject]['text'] = widgetObject.text()
                    self.buildInstructions[windowToUpdate][widgetObject]['geometry'] = widgetObject.geometry()

        # print("----------------------------------------------------")
        # pp = pprint.PrettyPrinter(depth=3)
        # pp.pprint(self.buildInstructions)
        # print("----------------------------------------------------")

        codeGen.clearHierarchyMap()
        codeGen.generateHierarchyMap(self.mappingArea.startObject)
        # codeGen.viewHierarchyMap()
        codeTextMulti = codeGen.generateCodeMulti(self.buildInstructions, self.mappingArea.parentSlide, self.slideStack)
        return codeTextMulti

    def setWindowSize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def collapseOverview(self):

        if self.COLLAPSE_STATE == 0:
            self.windowOverview.hide()
            self.COLLAPSE_STATE = 1
            self.windowDesigner.collapseBtn.setIcon(QIcon(self.uncollapseIcon))
        else:
            self.windowOverview.show()
            self.COLLAPSE_STATE = 0
            self.windowDesigner.collapseBtn.setIcon(QIcon(self.collapseIcon))

    def expandMappingArea(self):
        global zoomed_Process

        if not zoomed_Process:
            self.expandedMappingArea = expandProcessMapping(self.expandMappingLayout, self.expandMappingWidget)
            self.expandedMappingArea.show()
            zoomed_Process = True

    def expandDesigner(self):
        global zoomed_GUI

        if not zoomed_GUI:
            self.expandedDesigner = expandProcessDesigner(self.expandDesignerLayout, self.expandDesignerWidget)
            self.expandedDesigner.show()
            zoomed_GUI = True

    def undoHandler(self):
        global mainMonitoringStack
        global mainRemovalStack

        if len(mainMonitoringStack) > 0:
            if mainMonitoringStack[-1] == "Design":
                self.activeMDI[2].undoItem()
                mainRemovalStack.append(mainMonitoringStack.pop(-1))

            elif mainMonitoringStack[-1] == "Map":
                self.mappingArea.undoItem()
                mainRemovalStack.append(mainMonitoringStack.pop(-1))

    def redoHandler(self):
        global mainMonitoringStack
        global mainRemovalStack

        if len(mainRemovalStack) > 0:
            if mainRemovalStack[-1] == "Design":
                self.activeMDI[2].redoItem()
                mainMonitoringStack.append(mainRemovalStack.pop(-1))

            elif mainRemovalStack[-1] == "Map":
                self.mappingArea.redoItem()
                mainMonitoringStack.append(mainRemovalStack.pop(-1))

    def updateMonitoringStack(self):
        mainMonitoringStack.append("Map")
        mainRemovalStack.clear()

    def addSlide(self):

        # Create new Slide Preview Widget and set initial Parameters

        # Set active state of previous slide to False
        if self.activeSlide is not None:
            self.activeSlide.activeState = False
            self.activeSlide.slidePreview.setStyleSheet(
                "border: 2px solid rgb(217, 217, 217);background-color: rgb(220, 225, 244);")

        newSlide = slidePreviewWidget()
        self.activeSlide = newSlide

        newHolderWidget = QWidget()
        newHolderWidgetLayout = QVBoxLayout()
        newHolderWidgetLayout.setContentsMargins(0, 0, 0, 0)

        newStackPageMDI = QMdiArea()
        newStackPageMDI.setStyleSheet('QMdiArea{border: 2px solid rgb(217, 217, 217);}')
        newStackPageMDI.setBackground(QBrush(QColor(220, 225, 244)))
        newStackPageMDI.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        newStackPageMDI.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.activeMDI[1] = newStackPageMDI

        newHolderWidgetLayout.addWidget(newStackPageMDI)
        newHolderWidget.setLayout(newHolderWidgetLayout)
        self.activeMDI[0] = newHolderWidget

        newDesignStackManager = designStackManager(self.buildInstructions)
        self.activeMDI[2] = newDesignStackManager

        self.slideStack.append(newSlide)
        slideHeading = str(self.slideStack.index(newSlide) + 1) + "- New Slide"
        newSlide.slideLabel.setText(slideHeading)
        newSlide.newSlideBtn.setIcon(QIcon(self.addSlideIcon))

        # Add Slide Preview widget to Layout
        self.windowOverview.slideContainerLayout.addWidget(newSlide)
        self.windowDesigner.stackedWidget.addWidget(newHolderWidget)

        # Create Entry into Window Blueprint
        self.buildInstructions[self.activeSlide] = {}

        newSlide.slidePreview.clicked.connect(lambda: self.selectSlide(newSlide, newHolderWidget, newStackPageMDI, newDesignStackManager))
        newSlide.slidePreview.clicked.connect(lambda: self.mappingArea.slideAddrCapture(newSlide))
        newSlide.slidePreview.clicked.connect(lambda: self.mappingArea.commandSlideLink(newSlide))
        self.selectSlide(newSlide, newHolderWidget, newStackPageMDI, newDesignStackManager)

    def deleteSlide(self):

        if self.activeSlide is not None:

            # Remove from Window Blueprint
            self.buildInstructions.pop(self.activeSlide)

            if self.mappingArea.parentSlide == self.activeSlide:
                self.mappingArea.setDefaultSelectButton()

            self.mappingArea.deletePlaceholderPreview(self.activeSlide)

            # Should actually be removed but that is not working properly...
            self.activeSlide.hide()
            self.activeMDI[0].hide()
            # self.windowOverview.slideContainerLayout.removeWidget(self.activeSlide)
            self.slideStack.remove(self.activeSlide)

            if self.windowDesigner.stackedWidget.currentWidget() == self.activeMDI[0]:
                self.windowDesigner.slideLabel.setText("Slide Deleted")
                self.windowDesigner.slideLabel.setStyleSheet("QLabel{ font-size:10pt; font-weight:700; color:#ffffff;}")

            # Remove Entry from Window Blueprint:
            self.buildInstructions.pop(self.activeSlide, None)

            if len(self.slideStack) > 0:
                self.activeSlide = self.slideStack[-1]
            else:
                self.activeSlide = None
                self.activeMDI[0] = None
                self.activeMDI[1] = None
                self.activeMDI[2] = None

            self.updateSlideNum()

    def selectSlide(self, clickedSlide, linkedMDIPage, linkedMDIArea, linkedMDIStackManager):

        # Set active state of previous slide to False
        if self.activeSlide is not None:
            self.activeSlide.activeState = False
            self.activeSlide.slidePreview.setStyleSheet("border: 2px solid rgb(217, 217, 217);background-color: rgb(220, 225, 244);")

        # Set new slide as active slide
        self.activeSlide = clickedSlide
        self.activeMDI[0] = linkedMDIPage
        self.activeMDI[1] = linkedMDIArea
        self.activeMDI[2] = linkedMDIStackManager

        # Set Green Border on active
        self.activeSlide.activeState = True
        self.activeSlide.slidePreview.setStyleSheet("border: 2px solid rgb(0, 178, 80);background-color: rgb(220, 225, 244);")

        if linkedMDIArea.subWindowList():
            self.activeSubWindow = linkedMDIArea.subWindowList()[-1]
        else:
            self.activeSubWindow = None

        # print(self.windowDesigner.stackedWidget.indexOf(linkedMDIPage))
        self.windowDesigner.stackedWidget.setCurrentWidget(self.activeMDI[0])
        self.windowDesigner.slideLabel.setText(self.activeSlide.slideLabel.text())
        self.windowDesigner.slideLabel.setStyleSheet("QLabel{ font-size:10pt; font-weight:700; color:#ffffff;}")
        self.updateSlidePreview()

    def updateSlideNum(self):
        i = 1
        for slide in self.slideStack:
            updatedLabel = re.sub('[0-9]*-', str(i) + '-', slide.slideLabel.text())
            slide.slideLabel.setText(updatedLabel)
            i += 1

    def getScreenInfo(self):

        global windowTitle, windowSize

        self.windowConfigPopUp = addScreenPopUp()
        self.windowConfigPopUp.show()
        self.windowConfigPopUp.window_closed.connect(
            lambda: self.addMainScreen(self.activeMDI[1], self.activeMDI[2], windowTitle, windowSize))

    def addMainScreen(self, targetMDI, targetStackManager, title, size):

        if not targetMDI.subWindowList() or targetMDI.subWindowList()[-1].isVisible() is False:

            subWindow = designerQMdiSubWin(targetMDI, self.buildInstructions)
            targetMDI.addSubWindow(subWindow)

            subWindow.setWindowTitle(title)

            if size is not None:
                subWindow.resize(size[0], size[1])
                subWindow.setMinimumSize(size[0], size[1])
                sizePolicy = "Fixed"
            else:
                subWindow.showMaximized()
                sizePolicy = "Maximized"

            slideHeading = str(self.slideStack.index(self.activeSlide) + 1) + "- " + title
            self.activeSlide.slideLabel.setText(slideHeading)
            self.windowDesigner.slideLabel.setText(self.activeSlide.slideLabel.text())
            self.activeSubWindow = subWindow

            subWindow.show()

            targetStackManager.purgeRemovedItems()
            targetStackManager.addToStack(subWindow)
            mainMonitoringStack.append("Design")

            # Connect subWindow signals
            subWindow.MdiSubWin_closed.connect(self.updateSlidePreview)
            subWindow.MdiSubWin_closed.connect(lambda: self.mappingArea.deletePlaceholderPreview(self.activeSlide))
            subWindow.MdiSubWin_resized.connect(self.updateSlidePreview)
            subWindow.MdiSubWin_hidden.connect(self.updateSlidePreview)
            subWindow.MdiSubWin_visible.connect(self.updateSlidePreview)
            subWindow.MdiSubWin_clicked.connect(self.emitSignals)

            # Add the New Sub-Screen in Window Blueprint
            self.buildInstructions[self.activeSlide] = {}
            self.buildInstructions[self.activeSlide][subWindow] = {"title": subWindow.windowTitle(), "geometry": subWindow.geometry(), "size-policy": sizePolicy, "visible": True}
            self.updateSlidePreview()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("A Main Screen already exists in current slide.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def addButtonToSubWin(self):
        if self.activeSubWindow is not None:

            if self.activeSubWindow.isVisible():
                newButton = designerButtonWidget(self.activeSubWindow)
                newButton.id = self.buttonID
                newButton.installEventFilter(newButton)
                newButton.setText('Button' + str(self.buttonID))
                newButton.setGeometry(QRect(50, 50, 60, 60))
                newButton.show()

                self.activeMDI[2].addToStack(newButton)
                mainMonitoringStack.append("Design")

                # Add the New Button in Window Build Instructions
                self.buildInstructions[self.activeSlide][newButton] = {"ID": self.buttonID, "text": newButton.text(), "geometry": newButton.geometry(), "visible": True, "actionStartNode": None}

                # Connect Signals
                newButton.Button_placed.connect(self.updateSlidePreview)
                newButton.Button_hidden.connect(self.updateSlidePreview)
                newButton.Button_visible.connect(self.updateSlidePreview)
                newButton.clicked.connect(lambda: self.mappingArea.commandSlideLink([newButton, self.activeSlide, self.buildInstructions]))

                self.updateSlidePreview()
                self.buttonID += 1

            else:
                infoBox = QMessageBox()
                infoBox.setIcon(QMessageBox.Information)

                infoBox.setText("Please add a Main Screen first.")
                infoBox.setWindowTitle("Info")
                infoBox.setStandardButtons(QMessageBox.Ok)

                infoBox.exec_()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("Please add a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def addSingleEntryToSubWin(self):
        if self.activeSubWindow is not None:

            if self.activeSubWindow.isVisible():
                newEntry = designerLineEditWidget(self.activeSubWindow)
                newEntry.id = self.singleEntryID
                newEntry.setPlaceholderText('SingleEntry' + str(self.singleEntryID))
                newEntry.installEventFilter(newEntry)
                newEntry.setGeometry(QRect(50, 50, 100, 20))
                newEntry.show()

                self.activeMDI[2].addToStack(newEntry)
                mainMonitoringStack.append("Design")

                # Connect Signals
                newEntry.LineEdit_placed.connect(self.updateSlidePreview)
                newEntry.LineEdit_hidden.connect(self.updateSlidePreview)
                newEntry.LineEdit_visible.connect(self.updateSlidePreview)
                newEntry.LineEdit_clicked.connect(lambda: self.commandToolBox.selectLogicItem(newEntry, self.activeSlide))

                # Add the New Line Edit in Window Blueprint
                self.buildInstructions[self.activeSlide][newEntry] = {"ID": self.singleEntryID, "text": newEntry.text(), "geometry": newEntry.geometry(), "visible": True}
                self.updateSlidePreview()
                self.singleEntryID += 1

            else:
                infoBox = QMessageBox()
                infoBox.setIcon(QMessageBox.Information)

                infoBox.setText("Please add a Main Screen first.")
                infoBox.setWindowTitle("Info")
                infoBox.setStandardButtons(QMessageBox.Ok)

                infoBox.exec_()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("Please add a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def addLabelToSubWin(self):
        if self.activeSubWindow is not None:

            if self.activeSubWindow.isVisible():
                newLabel = designerLabelWidget(self.activeSubWindow)
                newLabel.id = self.labelID
                newLabel.installEventFilter(newLabel)
                newLabel.setText('Text label' + str(self.labelID))
                newLabel.adjustSize()
                newLabel.move(50, 50)
                newLabel.show()

                self.activeMDI[2].addToStack(newLabel)
                mainMonitoringStack.append("Design")

                # Connect Signals
                newLabel.Label_placed.connect(self.updateSlidePreview)
                newLabel.Label_hidden.connect(self.updateSlidePreview)
                newLabel.Label_visible.connect(self.updateSlidePreview)
                newLabel.Label_moved.connect(lambda: self.highLightlabel(newLabel))
                newLabel.Label_placed.connect(lambda: self.checkOutputIntersection(newLabel))
                self.unFocusTextEdit.connect(newLabel.changeLabelText)

                # Add the New Label in Window Blueprint
                self.buildInstructions[self.activeSlide][newLabel] = {"ID": self.labelID, "text": newLabel.text(), "geometry": newLabel.geometry(), "visible": True}
                self.updateSlidePreview()
                self.labelID += 1

            else:
                infoBox = QMessageBox()
                infoBox.setIcon(QMessageBox.Information)

                infoBox.setText("Please add a Main Screen first.")
                infoBox.setWindowTitle("Info")
                infoBox.setStandardButtons(QMessageBox.Ok)

                infoBox.exec_()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("Please add a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def addOutputLabelToSubWin(self):
        if self.activeSubWindow is not None:

            if self.activeSubWindow.isVisible():
                newOutLabel = designerOutputLabelWidget(self.activeSubWindow)
                newOutLabel.id = self.outputID
                newOutLabel.installEventFilter(newOutLabel)
                newOutLabel.setText('[Output'+str(self.outputID)+']')
                newOutLabel.adjustSize()
                newOutLabel.move(50,50)
                newOutLabel.show()

                self.activeMDI[2].addToStack(newOutLabel)
                mainMonitoringStack.append("Design")

                # Connect Signals
                newOutLabel.OutputLabel_placed.connect(self.updateSlidePreview)
                newOutLabel.OutputLabel_hidden.connect(self.updateSlidePreview)
                newOutLabel.OutputLabel_visible.connect(self.updateSlidePreview)
                newOutLabel.OutputLabel_moved.connect(self.highLightlabel)
                newOutLabel.OutputLabel_placed.connect(lambda: self.checkOutputIntersection(newOutLabel))
                newOutLabel.OutputLabel_clicked.connect(lambda: self.mappingArea.enableThenOutputEdit(newOutLabel, self.activeSlide))
                newOutLabel.OutputLabel_clicked.connect(lambda: self.mappingArea.enableElseOutputEdit(newOutLabel, self.activeSlide))
                newOutLabel.OutputLabel_logicDefined.connect(self.mappingArea.assignThenOutput)
                newOutLabel.OutputLabel_logicDefined.connect(self.mappingArea.assignElseOutput)

                # Add the New Output Label in Window Blueprint
                self.buildInstructions[self.activeSlide][newOutLabel] = {"ID": self.outputID, "text": newOutLabel.text(), "geometry": newOutLabel.geometry(), "visible": True}
                self.updateSlidePreview()
                self.outputID += 1

            else:
                infoBox = QMessageBox()
                infoBox.setIcon(QMessageBox.Information)

                infoBox.setText("Please add a Main Screen first.")
                infoBox.setWindowTitle("Info")
                infoBox.setStandardButtons(QMessageBox.Ok)

                infoBox.exec_()

        else:
            infoBox = QMessageBox()
            infoBox.setIcon(QMessageBox.Information)

            infoBox.setText("Please add a Main Screen first.")
            infoBox.setWindowTitle("Info")
            infoBox.setStandardButtons(QMessageBox.Ok)

            infoBox.exec_()

    def updateSlidePreview(self):
        if len(self.activeMDI[1].subWindowList()) > 0 and self.activeMDI[1].subWindowList()[-1].isVisible() is True:
            pix = QPixmap(self.activeMDI[1].subWindowList()[-1].size())
            self.activeMDI[1].subWindowList()[-1].render(pix)
            self.activeSlide.slidePreview.setIcon(QIcon(pix))

            if self.mappingArea.activeSlide is not None and type(self.mappingArea.activeSlide) is not QToolButton and self.mappingArea.parentSlide == self.activeSlide:
                self.mappingArea.activeSlide.slidePreview.setIcon(QIcon(pix))
        else:
            if self.mappingArea.activeSlide is not None and type(self.mappingArea.activeSlide) is not QToolButton and self.mappingArea.parentSlide == self.activeSlide:
                self.mappingArea.activeSlide.slidePreview.setIcon(QIcon())

            self.activeSlide.slidePreview.setIcon(QIcon())

    def checkOutputIntersection(self, activeOutLabel):
        pos = QCursor.pos()
        widget = qApp.widgetAt(pos)

        if type(widget) == designerLabelWidget and widget != activeOutLabel:
            targetWidget = widget
        else:
            widget.setAttribute(Qt.WA_TransparentForMouseEvents)
            targetWidget = qApp.widgetAt(pos)

        if type(targetWidget) == designerLabelWidget:

            if type(activeOutLabel) == designerLabelWidget:
                if activeOutLabel.adjacentLinkedWith is not None:
                    prevLinkedWidget = activeOutLabel.adjacentLinkedWith
                    prevLinkedWidget.delinkWidget(activeOutLabel)
                    activeOutLabel.adjacentLinkedWith = None

                targetWidget.linkWidget(activeOutLabel)
                activeOutLabel.adjacentLinkedWith = targetWidget

            else:
                if activeOutLabel.linkedWith is not None:
                    prevLinkedWidget = activeOutLabel.linkedWith
                    prevLinkedWidget.delinkWidget(activeOutLabel)
                    activeOutLabel.linkedWith = None

                targetWidget.linkWidget(activeOutLabel)
                activeOutLabel.linkedWith = targetWidget

        if widget == activeOutLabel:
            if type(targetWidget) != designerLabelWidget:
                if type(activeOutLabel) == designerLabelWidget:
                    print(activeOutLabel.adjacentLinkedWith)
                    if activeOutLabel.adjacentLinkedWith is not None:
                        prevLinkedWidget = activeOutLabel.adjacentLinkedWith
                        prevLinkedWidget.delinkWidget(activeOutLabel)
                        activeOutLabel.adjacentLinkedWith = None

                else:
                    if activeOutLabel.linkedWith is not None:
                        prevLinkedWidget = activeOutLabel.linkedWith
                        prevLinkedWidget.delinkWidget(activeOutLabel)
                        activeOutLabel.linkedWith = None

            widget.setAttribute(Qt.WA_TransparentForMouseEvents, False)

    def highLightlabel(self, *args):
        # This function can be reduced/improved
        if len(args) > 0:
            if type(args[0]) == designerLabelWidget:
                pos = QCursor.pos()
                widget = qApp.widgetAt(pos)

                if widget != args[0]:
                    targetWidget = widget
                else:
                    widget.setAttribute(Qt.WA_TransparentForMouseEvents)
                    targetWidget = qApp.widgetAt(pos)

                if type(targetWidget) == designerLabelWidget:
                    targetWidget.setStyleSheet("border :1px solid red; border-style: dashed;")
                    targetWidget.adjustSize()
                    self.changedWidget2 = targetWidget

                if type(targetWidget) != designerLabelWidget:
                    if self.changedWidget2 is not None:
                        self.changedWidget2.setDefaultSS()
                        self.changedWidget2 = None

                if widget == args[0]:
                    widget.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        else:
            pos = QCursor.pos()
            widget = qApp.widgetAt(pos)

            if type(widget) == designerLabelWidget:
                targetWidget = widget
            else:
                widget.setAttribute(Qt.WA_TransparentForMouseEvents)
                targetWidget = qApp.widgetAt(pos)

            if type(targetWidget) == designerLabelWidget:
                targetWidget.setStyleSheet("border :1px solid red; border-style: dashed;")
                targetWidget.adjustSize()
                self.changedWidget = targetWidget

            if type(targetWidget) != designerLabelWidget:
                if self.changedWidget is not None:
                    self.changedWidget.setDefaultSS()
                    self.changedWidget = None

            if type(widget) != designerLabelWidget:
                widget.setAttribute(Qt.WA_TransparentForMouseEvents, False)

    def eventFilter(self, obj, e):

        if e.type() == e.KeyPress:
            if e.key() == Qt.Key_Escape:
                self.mappingArea.cancelSlideAddrCapture()
                self.mappingArea.cancelCommandWait()
                self.mappingArea.cancelOutputCapture()
                self.commandToolBox.cancelSelectLogicItem()

        # hoverMoveEvent
        if e.type() == 129:
            if self.press_control == 0:
                self.pos_control(e)  # cursor position control for cursor shape setup

        # mousePressEvent
        if e.type() == 2:
            self.press_control = 1
            self.origin = self.mapToGlobal(e.pos())
            self.ori_geo = self.geometry()
            self.emitSignals()

        # mouseReleaseEvent
        if e.type() == 3:
            self.press_control = 0
            self.pos_control(e)

        # mouseMoveEvent
        if e.type() == 5:
            if self.cursor().shape() != Qt.ArrowCursor:
                self.resizing(self.origin, e, self.ori_geo, self.value)

        return super().eventFilter(obj, e)

    def pos_control(self, e):

        rect = self.rect()
        top_left = rect.topLeft()
        top_right = rect.topRight()
        bottom_left = rect.bottomLeft()
        bottom_right = rect.bottomRight()
        pos = e.pos()

        # top catch
        if pos in QRect(QPoint(top_left.x() + 5, top_left.y()), QPoint(top_right.x() - 5, top_right.y() + 5)):
            self.setCursor(Qt.SizeVerCursor)
            self.value = 1

        # bottom catch
        elif pos in QRect(QPoint(bottom_left.x() + 5, bottom_left.y()),
                          QPoint(bottom_right.x() - 5, bottom_right.y() - 5)):
            self.setCursor(Qt.SizeVerCursor)
            self.value = 2

        # right catch
        elif pos in QRect(QPoint(top_right.x() - 5, top_right.y() + 5), QPoint(bottom_right.x(), bottom_right.y() - 5)):
            self.setCursor(Qt.SizeHorCursor)
            self.value = 3

        # left catch
        elif pos in QRect(QPoint(top_left.x() + 5, top_left.y() + 5), QPoint(bottom_left.x(), bottom_left.y() - 5)):
            self.setCursor(Qt.SizeHorCursor)
            self.value = 4

        # top_right catch
        elif pos in QRect(QPoint(top_right.x(), top_right.y()), QPoint(top_right.x() - 5, top_right.y() + 5)):
            self.setCursor(Qt.SizeBDiagCursor)
            self.value = 5

        # bottom_left catch
        elif pos in QRect(QPoint(bottom_left.x(), bottom_left.y()), QPoint(bottom_left.x() + 5, bottom_left.y() - 5)):
            self.setCursor(Qt.SizeBDiagCursor)
            self.value = 6

        # top_left catch
        elif pos in QRect(QPoint(top_left.x(), top_left.y()), QPoint(top_left.x() + 5, top_left.y() + 5)):
            self.setCursor(Qt.SizeFDiagCursor)
            self.value = 7

        # bottom_right catch
        elif pos in QRect(QPoint(bottom_right.x(), bottom_right.y()),
                          QPoint(bottom_right.x() - 5, bottom_right.y() - 5)):
            self.setCursor(Qt.SizeFDiagCursor)
            self.value = 8

        # default
        else:
            self.setCursor(Qt.ArrowCursor)

    def resizing(self, ori, e, geo, value):
        # top_resize
        if self.value == 1:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first -= last.y()
            Y = geo.y()
            Y += last.y()

            if first > self.minimumHeight():
                self.setGeometry(geo.x(), Y, geo.width(), first)

                # bottom_resize
        if self.value == 2:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first += last.y()
            self.resize(geo.width(), first)

        # right_resize
        if self.value == 3:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first += last.x()
            self.resize(first, geo.height())

        # left_resize
        if self.value == 4:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first -= last.x()
            X = geo.x()
            X += last.x()

            if first > self.minimumWidth():
                self.setGeometry(X, geo.y(), first, geo.height())

        # top_right_resize
        if self.value == 5:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_Y = geo.y()
            first_width += last.x()
            first_height -= last.y()
            first_Y += last.y()

            if first_height > self.minimumHeight():
                self.setGeometry(geo.x(), first_Y, first_width, first_height)

        # bottom_right_resize
        if self.value == 6:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_X = geo.x()
            first_width -= last.x()
            first_height += last.y()
            first_X += last.x()

            if first_width > self.minimumWidth():
                self.setGeometry(first_X, geo.y(), first_width, first_height)

        # top_left_resize
        if self.value == 7:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_X = geo.x()
            first_Y = geo.y()
            first_width -= last.x()
            first_height -= last.y()
            first_X += last.x()
            first_Y += last.y()

            if first_height > self.minimumHeight() and first_width > self.minimumWidth():
                self.setGeometry(first_X, first_Y, first_width, first_height)

        # bottom_right_resize
        if self.value == 8:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_width += last.x()
            first_height += last.y()

            self.setGeometry(geo.x(), geo.y(), first_width, first_height)

    def emitSignals(self):
        self.unFocusTextEdit.emit()

    # ###########################################
    # ######## Instruktion 002 - End ############
    # ###########################################


app = QApplication(sys.argv)
window = mainWindow()
window.installEventFilter(window)
window.showMaximized()
app.exec_()
