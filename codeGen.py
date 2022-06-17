from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *

# Import Custom Widgets
from customWidgets.menuBar import menuBarWidget
from customWidgets.navBar import navBarWidget
from customWidgets.slidePreview import slidePreviewWidget
from customWidgets.windowOverview import windowOverviewWidget
from customWidgets.windowDesign import windowDesignWidget, designerButtonWidget, designerLineEditWidget, \
    designStackManager, designerQMdiSubWin, designerLabelWidget, designerOutputLabelWidget
from customWidgets.mapArea import startSlideHolder, placeHolderWidget, splitterWidget, logicBuilderWidget, CustomPixMap
from customWidgets.toolBox import toolBoxWidget
from customWidgets.mapArea import mapAreaWidget

import os
import sys
import subprocess
import pprint
from pathlib import Path

p = Path(__file__).parents[0]

codeImports = '''import PyQt5
from PyQt5 import uic
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)  # enable high-dpi scaling
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)  # use high-dpi icons

windowList = []
'''

codeClassDef = '''
class customWindow(QMainWindow):

    # All initialization parameters go here
    def __init__(self,):
        super(customWindow, self).__init__()
        windowList.append(self)
'''

codeExecutor = '''

# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    appli.setAttribute(Qt.AA_EnableHighDpiScaling)
    window = customWindow()
    window.show()
    sys.exit(appli.exec())

'''

hierarchyMap = {}


# generates Hierarchy Map for element and their links with each other in the Mapping Area (Recursive Check)
def generateHierarchyMap(parentObject):
    global hierarchyMap
    if parentObject is not None:

        if type(parentObject) is not splitterWidget and type(parentObject) is not logicBuilderWidget:
            # Ignore top CP for Starting Slide Holder and Start from Bottom CP
            initiatorCP = parentObject.controls[1]
            hierarchyMap[parentObject] = []

            for line in initiatorCP.lines:
                startCP, endCP = line.controlPoints()

                if startCP is not initiatorCP:
                    hierarchyMap[parentObject].append(startCP.parentObject)
                    generateHierarchyMap(startCP.parentObject)

                if endCP is not initiatorCP:
                    hierarchyMap[parentObject].append(endCP.parentObject)
                    generateHierarchyMap(endCP.parentObject)
        else:
            hierarchyMap[parentObject] = []

            for PH, CP in zip(parentObject.placeholdersList, parentObject.controls[1:]):
                initiatorCP = CP
                hierarchyMap[parentObject].append(PH)
                hierarchyMap[PH] = []

                for line in initiatorCP.lines:
                    startCP, endCP = line.controlPoints()

                    if startCP is not initiatorCP:
                        hierarchyMap[PH].append(startCP.parentObject)
                        generateHierarchyMap(startCP.parentObject)

                    if endCP is not initiatorCP:
                        hierarchyMap[PH].append(endCP.parentObject)
                        generateHierarchyMap(endCP.parentObject)

        return True
    else:
        return False


def clearHierarchyMap():
    global hierarchyMap
    hierarchyMap.clear()


def viewHierarchyMap():
    print("----------------------------------------------------")
    pp = pprint.PrettyPrinter(depth=3)
    pp.pprint(hierarchyMap)
    print("----------------------------------------------------")
    # print(hierarchyMap)


# Code Generator for Single Window View - Not Shown in Code View Window
def generateCode(buildInstructions, definedStartSlide):
    btnNum = 0
    lineEditNum = 0
    labelNum = 0
    OutLabelNum = 0
    codeElements = ''''''
    maximizedPolicy = False

    for widgetObject in buildInstructions[definedStartSlide]:
        if type(widgetObject) == designerQMdiSubWin:

            WinTitle = buildInstructions[definedStartSlide][widgetObject]['title']
            WinGeometry = buildInstructions[definedStartSlide][widgetObject]['geometry']
            WinSizePolicy = buildInstructions[definedStartSlide][widgetObject]['size-policy']

            codeElements += '''
        self.setWindowTitle("''' + WinTitle + '''")
        self.resize(QSize(''' + str(WinGeometry.width()) + ', ' + str(WinGeometry.height()) + '''))'''

            if WinSizePolicy == "Fixed":
                codeElements += '''
        self.setMinimumSize(QSize(''' + str(WinGeometry.width()) + ', ' + str(WinGeometry.height()) + '''))
        '''
            else:
                maximizedPolicy = True

        if type(widgetObject) == designerButtonWidget:
            if buildInstructions[definedStartSlide][widgetObject]['visible']:
                BtnText = buildInstructions[definedStartSlide][widgetObject]['text']
                BtnGeometry = buildInstructions[definedStartSlide][widgetObject]['geometry']

                codeElements += '''
        self.Btn''' + str(btnNum) + ''' = QToolButton(self)
        self.Btn''' + str(btnNum) + '''.setText("''' + BtnText + '''")
        self.Btn''' + str(btnNum) + '''.setGeometry(''' + str(BtnGeometry) + ''')'''

                btnNum += 1

        if type(widgetObject) == designerLineEditWidget:
            if buildInstructions[definedStartSlide][widgetObject]['visible']:
                EditText = buildInstructions[definedStartSlide][widgetObject]['text']
                EditGeometry = buildInstructions[definedStartSlide][widgetObject]['geometry']

                codeElements += '''
        self.entryEdit''' + str(lineEditNum) + ''' = QLineEdit(self)
        self.entryEdit''' + str(lineEditNum) + '''.setText("''' + EditText + '''")
        self.entryEdit''' + str(lineEditNum) + '''.setGeometry(''' + str(EditGeometry) + ''')'''

                lineEditNum += 1

        if type(widgetObject) == designerLabelWidget:
            if buildInstructions[definedStartSlide][widgetObject]['visible']:
                LabelText = buildInstructions[definedStartSlide][widgetObject]['text']
                LabelGeometry = buildInstructions[definedStartSlide][widgetObject]['geometry']

                codeElements += '''
        self.label''' + str(labelNum) + ''' = QLabel(self)
        self.label''' + str(labelNum) + '''.setText("''' + LabelText + '''")
        self.label''' + str(labelNum) + '''.setGeometry(''' + str(LabelGeometry) + ''')'''

                labelNum += 1

        if type(widgetObject) == designerOutputLabelWidget:
            if buildInstructions[definedStartSlide][widgetObject]['visible']:
                OutLabelText = buildInstructions[definedStartSlide][widgetObject]['text']
                OutLabelGeometry = buildInstructions[definedStartSlide][widgetObject]['geometry']

                codeElements += '''
        self.OutLabel''' + str(OutLabelNum) + ''' = QLabel(self)
        self.OutLabel''' + str(OutLabelNum) + '''.setText("''' + OutLabelText + '''")
        self.OutLabel''' + str(OutLabelNum) + '''.setGeometry(''' + str(OutLabelGeometry) + ''')'''

                OutLabelNum += 1

        codeElements += '''
        '''
    if maximizedPolicy:
        codeElements += '''
        self.showMaximized()
        '''

    codeElements += '''
        '''

    generatedCode = codeImports + codeClassDef + codeElements + codeExecutor
    return generatedCode


# Code Generator for Complete Application - Shown in Code View Window
def generateCodeMulti(buildInstructions, definedStartSlide, slideStack):
    codeExecutorMulti = '''

# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    appli.setAttribute(Qt.AA_EnableHighDpiScaling)
    window = customWindow()
    window.show()
    sys.exit(appli.exec())

'''
    # Initial counters for widgets
    btnNum = 0
    lineEditNum = 0
    labelNum = 0
    OutLabelNum = 0
    winNum = 0

    # Dynamic Code Fields initialization
    codeElements = ''''''
    allWindowCreateCMD = ''''''
    allWindowShowCMD = ''''''
    singleWindowCreateCMD = ''''''
    allWindowInitializeCMD = ''''''
    singleWindowShowCMD = ''''''

    # Windows/Slide Reference List
    windowReferenceList = {}

    # Preprocessor that detects the number of total windows in the application and stores the reference
    for _ in buildInstructions:
        winClassName = "customWindow" + str(winNum)
        winObjectName = "win" + str(winNum)
        windowReferenceList[winNum] = [winClassName, winObjectName]
        winNum += 1

    # Dynamic Code Generation starts here for each window
    winNum = 0
    for idx, window in enumerate(buildInstructions):

        maximizedPolicy = False
        winObjName = "customWindow" + str(winNum)
        codeElements += codeClassDef.replace("customWindow", winObjName)

        if len(buildInstructions[window]) > 0:
            allWindowCreateCMD += "win" + str(winNum) + " = " + winObjName + '()\n    '
            allWindowInitializeCMD += "win" + str(winNum) + '.initialize()\n    '
            allWindowShowCMD += "win" + str(winNum) + ".show()" + '\n    '

            # Create and Add Reference Objects for other windows to Start Window Class + Generate Single Run Command
            if window == definedStartSlide:

                isVisible = True
                for element in buildInstructions[window]:
                    if type(element) == designerQMdiSubWin:
                        isVisible = buildInstructions[window][element]['visible']
                        break

                #         for winID in windowReferenceList:
                #             if winID is not idx:
                #                 codeElements += '''
                # self.''' + windowReferenceList[winID][1] + ''' = ''' + windowReferenceList[winID][0] + '''()'''
                #
                #         for winID in windowReferenceList:
                #             if winID is not idx:
                #                 codeElements += '''
                # self.''' + windowReferenceList[winID][1] + '''.initialize()'''

                # Generate Call for Start Window Class
                if isVisible:
                    singleWindowCreateCMD = "win" + str(winNum) + " = " + winObjName + '()\n    '
                    singleWindowCreateCMD += "win" + str(winNum) + '.initialize()\n    '
                    singleWindowShowCMD = "win" + str(winNum) + ".show()" + '\n    '
        else:
            allWindowCreateCMD += "win" + str(winNum) + " = " + winObjName + '()\n    '

            # Create and Add Reference Objects for other windows to Start Window Class + Generate Single Run Command
            if window == definedStartSlide:

                isVisible = True
                for element in buildInstructions[window]:
                    if type(element) == designerQMdiSubWin:
                        isVisible = buildInstructions[window][element]['visible']
                        break

        #         for winID in windowReferenceList:
        #             if winID is not idx:
        #                 codeElements += '''
        # self.''' + windowReferenceList[winID][1] + ''' = ''' + windowReferenceList[winID][0] + '''()'''
        #
        #         for winID in windowReferenceList:
        #             if winID is not idx:
        #                 codeElements += '''
        # self.''' + windowReferenceList[winID][1] + '''.initialize()'''

                # Generate Call for Start Window Class
                if isVisible:
                    singleWindowCreateCMD = "win" + str(winNum) + " = " + winObjName + '()\n    '
                    singleWindowCreateCMD += "win" + str(winNum) + '.initialize()\n    '
                    singleWindowShowCMD = "win" + str(winNum) + ".show()" + '\n    '

        winNum += 1

        codeElements += '''
    def initialize(self):
        self.initialized= True'''

        # Generate Widget Code for all the widgets in the current window being processed
        for widgetObject in buildInstructions[window]:

            # Set Window Parameters
            if type(widgetObject) == designerQMdiSubWin:
                if buildInstructions[window][widgetObject]['visible']:
                    WinTitle = buildInstructions[window][widgetObject]['title']
                    WinGeometry = buildInstructions[window][widgetObject]['geometry']
                    WinSizePolicy = buildInstructions[window][widgetObject]['size-policy']

                    codeElements += '''
        self.setWindowTitle("''' + WinTitle + '''")
        self.setGeometry(''' + str(WinGeometry) + ''')'''

                    if WinSizePolicy == "Fixed":
                        codeElements += '''
        self.setMinimumSize(QSize(''' + str(WinGeometry.width()) + ', ' + str(WinGeometry.height()) + '''))'''
                    else:
                        maximizedPolicy = True

            # Create button Widgets
            if type(widgetObject) == designerButtonWidget:
                if buildInstructions[window][widgetObject]['visible']:
                    BtnText = buildInstructions[window][widgetObject]['text']
                    BtnGeometry = buildInstructions[window][widgetObject]['geometry']

                    codeElements += '''
        self.Btn''' + str(btnNum) + ''' = QToolButton(self)
        self.Btn''' + str(btnNum) + '''.setText("''' + BtnText + '''")
        self.Btn''' + str(btnNum) + '''.setGeometry(''' + str(BtnGeometry) + ''')'''

                    # First Check if the button has some action assigned to it
                    if buildInstructions[window][widgetObject]['actionStartNode'] is not None:
                        # If so, get addresses of all PlaceHolders that use this button
                        for startNodeAddr in buildInstructions[window][widgetObject]['actionStartNode']:
                            # Check if Placeholder is part of Hierarchy (Is part of main link)
                            if startNodeAddr in hierarchyMap:
                                # If so, generate connections for all sub-elements that depend on this button
                                for element in hierarchyMap[startNodeAddr]:
                                    # Check Element Type First
                                    if type(element) == splitterWidget:
                                        for subElement in hierarchyMap[element]:
                                            # Define connections based on the purpose of element
                                            if subElement.purpose == "Open" and subElement.linkedSlide is not None:
                                                idx = slideStack.index(subElement.linkedSlide)
                                                codeElements += '''
        self.Btn''' + str(btnNum) + '''.clicked.connect(windowList[''' + str(idx) + '''].show)'''

                                            if subElement.purpose == "Close" and subElement.linkedSlide is not None:
                                                idx = slideStack.index(subElement.linkedSlide)
                                                codeElements += '''
        self.Btn''' + str(btnNum) + '''.clicked.connect(windowList[''' + str(idx) + '''].hide)'''

                                    elif type(element) == placeHolderWidget:
                                        # Define connections based on the purpose of element
                                        if element.purpose == "Open" and element.linkedSlide is not None:
                                            idx = slideStack.index(element.linkedSlide)
                                            codeElements += '''
        self.Btn''' + str(btnNum) + '''.clicked.connect(windowList[''' + str(idx) + '''].show)'''

                                        if element.purpose == "Close" and element.linkedSlide is not None:
                                            idx = slideStack.index(element.linkedSlide)
                                            codeElements += '''
        self.Btn''' + str(btnNum) + '''.clicked.connect(windowList[''' + str(idx) + '''].hide)'''

                                    else:
                                        print("NIL")

                    btnNum += 1

            # Create Line Edit Widget
            if type(widgetObject) == designerLineEditWidget:
                if buildInstructions[window][widgetObject]['visible']:
                    EditText = buildInstructions[window][widgetObject]['text']
                    EditGeometry = buildInstructions[window][widgetObject]['geometry']

                    codeElements += '''
        self.entryEdit''' + str(lineEditNum) + ''' = QLineEdit(self)
        self.entryEdit''' + str(lineEditNum) + '''.setText("''' + EditText + '''")
        self.entryEdit''' + str(lineEditNum) + '''.setGeometry(''' + str(EditGeometry) + ''')'''

                    lineEditNum += 1

            # Create label Widget
            if type(widgetObject) == designerLabelWidget:
                if buildInstructions[window][widgetObject]['visible']:
                    LabelText = buildInstructions[window][widgetObject]['text']
                    LabelGeometry = buildInstructions[window][widgetObject]['geometry']

                    codeElements += '''
        self.label''' + str(labelNum) + ''' = QLabel(self)
        self.label''' + str(labelNum) + '''.setText("''' + LabelText + '''")
        self.label''' + str(labelNum) + '''.setGeometry(''' + str(LabelGeometry) + ''')'''

                    labelNum += 1

            # Create Output Label Widget
            if type(widgetObject) == designerOutputLabelWidget:
                if buildInstructions[window][widgetObject]['visible']:
                    OutLabelText = buildInstructions[window][widgetObject]['text']
                    OutLabelGeometry = buildInstructions[window][widgetObject]['geometry']

                    codeElements += '''
        self.OutLabel''' + str(OutLabelNum) + ''' = QLabel(self)
        self.OutLabel''' + str(OutLabelNum) + '''.setText("''' + OutLabelText + '''")
        self.OutLabel''' + str(OutLabelNum) + '''.setGeometry(''' + str(OutLabelGeometry) + ''')'''

                    OutLabelNum += 1

            codeElements += '''
        '''

        if window == definedStartSlide or definedStartSlide is None:
            if maximizedPolicy:
                codeElements += '''
        self.showMaximized()
        '''

        codeElements += '''
        '''

    # Check if Start window is defined or not and execute application accordingly
    if definedStartSlide is None:
        codeExecutorMulti = codeExecutorMulti.replace("window = customWindow()", allWindowCreateCMD + allWindowInitializeCMD)
        codeExecutorMulti = codeExecutorMulti.replace("window.show()", allWindowShowCMD)
    else:
        codeExecutorMulti = codeExecutorMulti.replace("window = customWindow()",  allWindowCreateCMD + allWindowInitializeCMD)
        codeExecutorMulti = codeExecutorMulti.replace("window.show()", singleWindowShowCMD)

    # Compile and return all Generated Code
    generatedCode = codeImports + codeElements + codeExecutorMulti
    return generatedCode
