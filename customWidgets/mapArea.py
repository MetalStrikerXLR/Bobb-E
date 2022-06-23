from PyQt5 import uic
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

from PyQt5.QtWidgets import QGraphicsItem

from customWidgets.windowDesign import designerLineEditWidget, designerLabelWidget, designerOutputLabelWidget
from customWidgets.slidePreview import slidePreviewWidget
from customWidgets.logicBuilderBase import logicBuilderBase

p = Path(__file__).parents[0]

removedStackList = []
mainStackList = []
imgList = []
removedLineStack = []
# lines = []

TOGGLE_FLAG = 0
UNDO_TRACKER = 0
REDO_TRACKER = 0
CONN_START = 0
CURRENT_SELECTED = []


class Connection(QGraphicsLineItem):
    def __init__(self, start, p2):
        super().__init__()
        self.start = start  # Starting ControlPoint coordinates
        self.end = None
        self._line = QLineF(start.scenePos(), p2)

        self.linePen = QPen(Qt.black, 2)
        self.setPen(self.linePen)
        self.setLine(self._line)
        self.setZValue(self.zValue() - 1)

        self.setCursor(Qt.ForbiddenCursor)
        self.setAcceptHoverEvents(True)

    def controlPoints(self):
        return self.start, self.end

    def setP2(self, p2):
        self._line.setP2(p2)
        self.setLine(self._line)

    def setStart(self, start):
        self.start = start
        self.updateLine()

    def setEnd(self, end):
        self.end = end
        self.updateLine(end)

    def updateLine(self, source):
        if source == self.start:
            self._line.setP1(source.scenePos())
        else:
            self._line.setP2(source.scenePos())
        self.setLine(self._line)

    def mousePressEvent(self, event):
        # self.hide() -> Need to remove reference as well
        pass


class ControlPoint(QGraphicsEllipseItem):
    def __init__(self, parent, posID):
        super().__init__(-5, -5, 10, 10, parent)

        self.posID = posID
        self.parentObject = parent
        self.lines = []
        self.setCursor(Qt.CrossCursor)

        # this flag **must** be set after creating self.lines!
        self.setFlags(self.ItemSendsScenePositionChanges)

    def parentObject(self):
        return self.parentObject

    def addLine(self, lineItem):
        for existing in self.lines:
            if existing.controlPoints() == lineItem.controlPoints():
                # another line with the same control points already exists
                return False

        self.lines.append(lineItem)
        return True

    def removeLine(self, lineItem):
        for existing in self.lines:
            if existing.controlPoints() == lineItem.controlPoints():
                self.scene().removeItem(existing)
                self.lines.remove(existing)
                return True
        return False

    def itemChange(self, change, value):
        for line in self.lines:
            line.updateLine(self)
        return super().itemChange(change, value)


class placeHolderWidget(QGraphicsWidget):

    def __init__(self, posID=None, parentWidget=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.posID = posID
        self.parentWidget = parentWidget
        self.purpose = None
        self.shiftState = False
        self.linkedBtn = None
        self.linkedSlide = None

        self.setFlag(self.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self.isHovered = False
        self.isClicked = False
        self.setGeometry(QRectF(0, 0, 68, 68))

        # Create placeholder button
        self.imgDir = os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\cogGray.svg")
        self.displayImage = QPixmap.fromImage(QImage(self.imgDir))

        self.holderFrame = QFrame()
        self.holderFrame.setStyleSheet("QFrame{background: transparent; border: none}")
        self.holdingLayout = QVBoxLayout()

        self.holdingLayout.setAlignment(Qt.AlignLeft)
        self.plBtn = QToolButton()
        self.plBtn.setMinimumWidth(40)
        self.plBtn.setMinimumHeight(40)
        self.plBtn.setIcon(QIcon(self.displayImage))
        self.plBtn.setIconSize(QSize(40, 40))

        # Set Mouse Click Button Information (Not visible by default)
        self.infoLinkedBtn = QLabel()
        self.infoLinkedBtn.setAlignment(Qt.AlignLeft)
        self.infoLinkedBtn.setStyleSheet("color:green; font-size:10px; font-weight:bold;")
        self.infoLinkedSlide = QLabel()
        self.infoLinkedSlide.setAlignment(Qt.AlignLeft)
        self.infoLinkedSlide.setStyleSheet("color:green; font-size:10px; font-weight:bold;")

        # Set Slide Preview for Open and Close actions (Not visible and added by default)
        self.windowView = slidePreviewWidget()
        self.windowView.slidePreview.setText("No Selected Window")
        self.windowView.slidePreview.setStyleSheet("")
        self.windowView.newSlideBtn.hide()
        self.windowView.slideLabel.setText("-")
        self.windowView.slideLabel.setAlignment(Qt.AlignCenter)
        self.windowView.extraText.setText("")
        self.windowView.extraText.setAlignment(Qt.AlignCenter)
        # windowView.extraText.setStyleSheet("border: 2px solid rgb(217, 217, 217);background-color: rgb(220, 225, 244);")

        self.holdingLayout.addWidget(self.plBtn)
        self.holdingLayout.addWidget(self.infoLinkedBtn)
        self.holdingLayout.addWidget(self.infoLinkedSlide)
        self.holderFrame.setLayout(self.holdingLayout)

        # Create a proxy to house the actual widget
        self.proxy = QGraphicsProxyWidget(self)
        self.proxy.setWidget(self.holderFrame)

        # List of attached/created control points
        self.controls = []

        if self.posID is None:
            # Default Pen and Brush Colors
            pen = QPen(Qt.red, 2)
            brush = QBrush(QColor(214, 13, 36))

            # Create and color the control points
            cpTop = ControlPoint(self, 0)
            cpBottom = ControlPoint(self, 1)

            cpTop.setPen(pen)
            cpTop.setBrush(brush)
            cpBottom.setPen(pen)
            cpBottom.setBrush(brush)

            cpTop.setX(32.5)
            cpTop.setY(-15)
            cpBottom.setX(32.5)
            cpBottom.setY(80)

            self.controls.append(cpTop)
            self.controls.append(cpBottom)

        self.update()

    def setMouseAction(self):
        # Change Icon and set button purpose
        actionImgDir = os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\mouse.svg")
        actionImg = QPixmap.fromImage(QImage(actionImgDir))
        self.plBtn.setIcon(QIcon(actionImg))
        self.plBtn.setIconSize(QSize(40, 40))
        self.purpose = "MouseAction"

        # Make Text Visible and set updated width and height
        self.infoLinkedBtn.setText("No Button")
        self.infoLinkedSlide.setText("No Slide")

        # Shift bottom control points
        if self.posID is None:
            self.controls[1].setY(self.holderFrame.height() + 15)

        if self.posID is not None and type(self.parentWidget) == splitterWidget:
            self.parentWidget.controls[self.posID + 1].setY(self.y() + self.holderFrame.height() + 15)

        if self.posID is not None and type(self.parentWidget) == logicBuilderWidget:
            self.parentWidget.controls[self.posID + 1].setY(self.y() + self.holderFrame.height() + 15)

    def setOpenAction(self):
        # Hide existing Elements
        self.plBtn.hide()
        self.infoLinkedBtn.hide()
        self.infoLinkedSlide.hide()
        self.purpose = "Open"

        # Add Slide Preview item
        self.windowView.extraText.setText("Window Open Action")
        self.holdingLayout.addWidget(self.windowView)

        # Add Icon
        actionImgDir = os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\folder_green.png")
        actionImg = QPixmap.fromImage(QImage(actionImgDir))
        actionImgItem = QGraphicsPixmapItem(actionImg, self)
        actionImgItem.moveBy(15, 30)

        self.shiftState = True

    def setCloseAction(self):
        # Hide existing Elements
        self.plBtn.hide()
        self.infoLinkedBtn.hide()
        self.infoLinkedSlide.hide()
        self.purpose = "Close"

        # Add Slide Preview item
        self.windowView.extraText.setText("Window Close Action")
        self.holdingLayout.addWidget(self.windowView)

        # Add Icon
        actionImgDir = os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\cross_red.png")
        actionImg = QPixmap.fromImage(QImage(actionImgDir))
        actionImgItem = QGraphicsPixmapItem(actionImg, self)
        actionImgItem.moveBy(60, 53)

        self.shiftState = True

    def shiftCP(self):
        if self.shiftState:
            # Shift control points
            if self.posID is None:
                xOffset = self.holderFrame.width() / 2

                # Top CP
                self.controls[0].setX(xOffset)

                # Bottom CP
                if self.purpose == "Close":
                    # deletedCP = self.controls.pop(1)
                    deletedCP = self.controls[1]
                    self.controls[1].setX(xOffset)
                    self.controls[1].setY(self.holderFrame.height() + 15)
                    deletedCP.hide()
                    linkedCPs = []
                    linkedLines = []

                    for line in deletedCP.lines:
                        startCP, endCP = line.controlPoints()
                        linkedLines.append(line)
                        linkedCPs.append(startCP)
                        linkedCPs.append(endCP)

                    for line in linkedLines:
                        for CP in linkedCPs:
                            CP.removeLine(line)

                else:
                    self.controls[1].setX(xOffset)
                    self.controls[1].setY(self.holderFrame.height() + 15)

                self.moveBy(-58, 0)

            if self.posID is not None and (
                    type(self.parentWidget) == splitterWidget or type(self.parentWidget) == logicBuilderWidget):
                xOffset = self.holderFrame.width() / 2

                if self.purpose == "Close":
                    # deletedCP = self.parentWidget.controls.pop(self.posID + 1)
                    deletedCP = self.parentWidget.controls[self.posID + 1]
                    self.parentWidget.controls[self.posID + 1].setX(xOffset)
                    self.parentWidget.controls[self.posID + 1].setY(self.holderFrame.height() + 15)
                    deletedCP.hide()
                    linkedCPs = []
                    linkedLines = []

                    for line in deletedCP.lines:
                        startCP, endCP = line.controlPoints()
                        linkedLines.append(line)
                        linkedCPs.append(startCP)
                        linkedCPs.append(endCP)

                    for line in linkedLines:
                        for CP in linkedCPs:
                            CP.removeLine(line)

                else:
                    self.parentWidget.controls[self.posID + 1].setY(self.y() + self.holderFrame.height() + 15)

                self.moveBy(-58, 0)

            self.shiftState = False

    def hoverEnterEvent(self, event):
        self.isHovered = True
        self.update()
        super(placeHolderWidget, self).hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.isHovered = False
        self.update()
        super(placeHolderWidget, self).hoverLeaveEvent(event)

    def paint(self, painter, option, widget=None):

        if self.purpose is None:
            self.setMinimumWidth(68)
            self.setMinimumHeight(68)
        else:
            self.setMinimumWidth(self.holderFrame.width())
            self.setMinimumHeight(self.holderFrame.height())
            self.shiftCP()

        if self.isHovered and self.posID is None or self.isClicked:
            painter.save()
            pen = QPen(QColor("red"))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRect(self.boundingRect())
            painter.restore()
        else:
            painter.save()
            pen = QPen(QColor("transparent"))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRect(self.boundingRect())
            painter.restore()

        super().paint(painter, option, widget)


class splitterWidget(QGraphicsPixmapItem):

    def __init__(self, parentWidget=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.controls = []  # List of attached/created control points
        self.lineStartPoints = []
        self.designLineItems = []
        self.placeholdersList = []

        # Default Pen and Brush Colors for CPs
        self.penHover = QPen(Qt.red, 2)
        self.brushHover = QBrush(QColor(214, 13, 36))
        self.penTransparent = QPen(Qt.white, 2)
        self.brushTransparent = QBrush(QColor(255, 255, 255))

        # Default Pen for Lines
        self.penLine = QPen(QColor("Black"))
        self.penLine.setWidth(2)

        # Default Flags
        self.parentWidget = parentWidget
        self.setFlag(self.ItemIsMovable)
        self.setFlag(self.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self.isDragged = False

        # Internal parameters
        self.line = None
        self.numCP = 2  # default Value of 2
        self.centerX = 25 / 2
        self.centerY = 25 / 2

        # Setup fixed Lines
        self.topLine = QLineF(self.centerX, self.centerY - 25 / 2, self.centerX, self.centerY - 30)
        self.leftLine = QLineF(self.centerX - 25 / 2, self.centerY, self.centerX - 50, self.centerY)
        self.rightLine = QLineF(self.centerX + 25 / 2, self.centerY, self.centerX + 50, self.centerY)
        self.topLineItem = QGraphicsLineItem(self.topLine, self)
        self.leftLineItem = QGraphicsLineItem(self.leftLine, self)
        self.rightLineItem = QGraphicsLineItem(self.rightLine, self)
        self.topLineItem.setPen(self.penLine)
        self.leftLineItem.setPen(self.penLine)
        self.rightLineItem.setPen(self.penLine)

        # Create and color the Top control point
        CP = ControlPoint(self, 0)
        self.controls.append(CP)
        CP.setPen(self.penHover)
        CP.setBrush(self.brushHover)
        CP.setX(self.centerX)
        CP.setY(self.centerY - 30)

        # Create The first two bottom placeholder buttons
        totalLength = 250 * (self.numCP - 1)
        distLength = totalLength / 2

        # Draw Lines First
        startPoint = self.centerX - distLength
        for CP in range(self.numCP):
            self.lineStartPoints.append(startPoint)
            startPoint += 250

        self.redrawLines()

        # Draw CP + PH after lines
        startPoint = self.centerX - distLength
        for posID, CP in enumerate(range(self.numCP)):
            newCP = ControlPoint(self, posID + 1)
            newCP.setPen(self.penHover)
            newCP.setBrush(self.brushHover)
            newCP.setX(startPoint)
            newCP.setY(self.centerY + 90)
            newCP.setZValue(newCP.zValue() + 1)
            self.controls.append(newCP)

            placeholder = placeHolderWidget(posID, self, self)
            # placeholder.setFlag(self.ItemIsMovable)
            placeholder.controls.append(self.controls[0])
            placeholder.controls.append(newCP)
            placeholder.setX(startPoint - 32.5)
            placeholder.setY(self.centerY + 20)
            self.placeholdersList.append(placeholder)

            startPoint += 250

        self.placeholdersList[0].plBtn.clicked.connect(
            lambda: self.parentWidget.commandWaitTrigger(self.placeholdersList[0]))
        self.placeholdersList[1].plBtn.clicked.connect(
            lambda: self.parentWidget.commandWaitTrigger(self.placeholdersList[1]))

    def createCP(self):
        totalLength = 250 * (self.numCP - 1)
        distLength = totalLength / 2

        # Draw Lines First
        startPoint = self.centerX - distLength
        for CP in range(self.numCP):
            self.lineStartPoints.append(startPoint)
            startPoint += 250

        self.redrawLines()

        # Draw CP after lines
        startPoint = self.centerX - distLength
        for posID, CP in enumerate(range(self.numCP)):
            try:
                if self.controls[CP + 1] and self.placeholdersList[CP].purpose is None:
                    self.controls[CP + 1].setX(startPoint)
                    self.controls[CP + 1].setY(self.centerY + 90)

                    self.placeholdersList[CP].setX(startPoint - 32.5)
                    self.placeholdersList[CP].setY(self.centerY + 20)

                    startPoint += 250
                else:
                    self.controls[CP + 1].setX(startPoint)
                    self.controls[CP + 1].setY(self.centerY + self.placeholdersList[CP].boundingRect().height() + 35)

                    self.placeholdersList[CP].setX(startPoint - self.placeholdersList[CP].boundingRect().width() / 2)
                    self.placeholdersList[CP].setY(self.centerY + 20)

                    startPoint += 250

            except Exception as exp:

                newCP = ControlPoint(self, posID + 1)
                newCP.setPen(self.penHover)
                newCP.setBrush(self.brushHover)
                newCP.setX(startPoint)
                newCP.setY(self.centerY + 90)
                newCP.setZValue(newCP.zValue() + 1)
                self.controls.append(newCP)

                placeholder = placeHolderWidget(posID, self, self)
                placeholder.controls.append(self.controls[0])
                placeholder.controls.append(newCP)
                placeholder.setX(startPoint - 32.5)
                placeholder.setY(self.centerY + 20)
                self.placeholdersList.append(placeholder)

                placeholder.plBtn.clicked.connect(lambda: self.parentWidget.commandWaitTrigger(placeholder))

                startPoint += 250

                # Increase Left Screen Space
                self.parentWidget.map1Scene.setSceneRect(QRectF(self.parentWidget.map1Scene.sceneRect().x() - 250,
                                                                self.parentWidget.map1Scene.sceneRect().y(),
                                                                self.parentWidget.map1Scene.sceneRect().width() + 250,
                                                                self.parentWidget.map1Scene.sceneRect().height()))

                # Increase Right Screen Space
                self.parentWidget.map1Scene.setSceneRect(QRectF(self.parentWidget.map1Scene.sceneRect().x(),
                                                                self.parentWidget.map1Scene.sceneRect().y(),
                                                                self.parentWidget.map1Scene.sceneRect().width() + 250,
                                                                self.parentWidget.map1Scene.sceneRect().height()))

    def redrawLines(self):

        for line in self.designLineItems:
            line.hide()

        self.designLineItems.clear()

        for startPoint in self.lineStartPoints:
            if startPoint == 12.5:
                # Adjust line in center
                line = QLineF(startPoint, self.centerY + 30, startPoint, self.centerY + 25 / 2)
                lineItem = QGraphicsLineItem(line, self)
                lineItem.setPen(self.penLine)
                self.designLineItems.append(lineItem)
            else:
                line = QLineF(startPoint, self.centerY + 30, startPoint, self.centerY)
                lineItem = QGraphicsLineItem(line, self)
                lineItem.setPen(self.penLine)
                self.designLineItems.append(lineItem)

        self.leftLine.setP2(QPointF(self.lineStartPoints[0], self.centerY))
        self.leftLineItem.setLine(self.leftLine)
        self.rightLine.setP2(QPointF(self.lineStartPoints[-1], self.centerY))
        self.rightLineItem.setLine(self.rightLine)

        self.lineStartPoints.clear()

    def mousePressEvent(self, event):
        self.isDragged = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        self.isDragged = True
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if not self.isDragged:
            self.numCP += 1
            self.createCP()
        super().mouseReleaseEvent(event)


class logicBuilderWidget(QGraphicsWidget):
    """
    main widget for logic building. Takes the logicBuilderBase Widget and modifies it for the Mapping Area
    (Adds ControlPoints and Design Lines)
    """

    def __init__(self, parentWidget=None, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Create a proxy to house the baseWidget
        self.parentPlaceHolder = None
        self.proxy = QGraphicsProxyWidget(self)
        self.baseWidget = logicBuilderBase()
        self.proxy.setWidget(self.baseWidget)
        self.actionUnderProcess = None

        # Logic Criteria Elements
        self.logicItem = {'itemName': None, 'itemID': None, 'itemSlideNum': None, 'itemSlideID': None}
        self.condition = None
        self.conditionVal = None
        self.definedCriteria = None

        # Then Output Elements
        self.thenAction = None
        self.thenActionRef = {'itemName': None, 'itemID': None, 'itemSlideNum': None, 'itemSlideID': None}
        self.thenActionVal = None

        # Else Output Elements
        self.elseAction = None
        self.elseActionRef = {'itemName': None, 'itemID': None, 'itemSlideNum': None, 'itemSlideID': None}
        self.elseActionVal = None

        # Default Flags
        self.parentWidget = parentWidget
        self.setFlag(self.ItemIsMovable)
        self.setFlag(self.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self.isDragged = False
        self.isHovered = False

        # Default Pen and Brush Colors for CPs and Decoration  Lines
        self.penHover = QPen(Qt.red, 2)
        self.brushHover = QBrush(QColor(214, 13, 36))
        self.penLine = QPen(QColor("Black"), 2)

        # Internal parameters
        self.centerX = self.baseWidget.width() / 2
        self.centerY = (self.baseWidget.height() / 2) + 30
        self.controls = []
        self.placeholdersList = []

        self.drawDecoratorLines()
        self.drawControlPoints()
        self.drawPlaceHolders()

    def updateLogicCriteria(self, recvObj):

        if recvObj.objectName() == "itemBlock":
            pass

        if recvObj.objectName() == "conditionBlock":
            if recvObj.text() != "":
                self.condition = recvObj.text()
            else:
                self.condition = None

        if recvObj.objectName() == "logicValBlock":
            if recvObj.text() != "":
                self.conditionVal = recvObj.text()
            else:
                self.conditionVal = None

        self.definedCriteria = str(self.logicItem['itemName']) + '\n ' + str(self.condition) + ' ' + str(
            self.conditionVal)
        self.baseWidget.criteriaBtn.setText(self.definedCriteria)

    def drawDecoratorLines(self):

        topLine = QLineF(self.centerX, self.centerY, self.centerX, self.centerY - 33)
        leftLine = QLineF(self.centerX, self.centerY, self.centerX - 65, self.centerY)
        rightLine = QLineF(self.centerX, self.centerY, self.centerX + 65, self.centerY)
        bottomLine1 = QLineF(self.centerX - 65, self.centerY, self.centerX - 65, self.centerY + 15)
        bottomLine2 = QLineF(self.centerX + 65, self.centerY, self.centerX + 65, self.centerY + 15)

        thenPHLine1 = QLineF(self.centerX - 152, self.centerY + 40, self.centerX - 215, self.centerY + 40)
        thenPHLine2 = QLineF(self.centerX - 215, self.centerY + 40, self.centerX - 215, self.centerY + 130)
        elsePHLine1 = QLineF(self.centerX + 152, self.centerY + 40, self.centerX + 215, self.centerY + 40)
        elsePHLine2 = QLineF(self.centerX + 215, self.centerY + 40, self.centerX + 215, self.centerY + 130)

        topLineItem = QGraphicsLineItem(topLine, self)
        leftLineItem = QGraphicsLineItem(leftLine, self)
        rightLineItem = QGraphicsLineItem(rightLine, self)
        bottomLineItem1 = QGraphicsLineItem(bottomLine1, self)
        bottomLineItem2 = QGraphicsLineItem(bottomLine2, self)
        thenPHLineItem1 = QGraphicsLineItem(thenPHLine1, self)
        thenPHLineItem2 = QGraphicsLineItem(thenPHLine2, self)
        elsePHLineItem1 = QGraphicsLineItem(elsePHLine1, self)
        elsePHLineItem2 = QGraphicsLineItem(elsePHLine2, self)

        topLineItem.setPen(self.penLine)
        leftLineItem.setPen(self.penLine)
        rightLineItem.setPen(self.penLine)
        bottomLineItem1.setPen(self.penLine)
        bottomLineItem2.setPen(self.penLine)
        thenPHLineItem1.setPen(self.penLine)
        thenPHLineItem2.setPen(self.penLine)
        elsePHLineItem1.setPen(self.penLine)
        elsePHLineItem2.setPen(self.penLine)

    def drawControlPoints(self):

        CP_Top = ControlPoint(self, 0)
        CP_Bot1 = ControlPoint(self, 1)
        CP_Bot2 = ControlPoint(self, 2)

        self.controls.append(CP_Top)
        self.controls.append(CP_Bot1)
        self.controls.append(CP_Bot2)

        CP_Top.setPen(self.penHover)
        CP_Top.setBrush(self.brushHover)
        CP_Bot1.setPen(self.penHover)
        CP_Bot1.setBrush(self.brushHover)
        CP_Bot2.setPen(self.penHover)
        CP_Bot2.setBrush(self.brushHover)

        CP_Top.setX(self.centerX)
        CP_Top.setY(-20)
        CP_Bot1.setX(self.centerX - 217)
        CP_Bot1.setY(self.centerY + 180)
        CP_Bot2.setX(self.centerX + 217)
        CP_Bot2.setY(self.centerY + 180)
        CP_Bot1.setZValue(CP_Bot1.zValue() + 1)
        CP_Bot2.setZValue(CP_Bot2.zValue() + 1)

    def drawPlaceHolders(self):

        PH_Bot1 = placeHolderWidget(0, self, self)  # Then Placeholder
        PH_Bot2 = placeHolderWidget(1, self, self)  # Else Placeholder

        # placeholder.setFlag(self.ItemIsMovable)
        PH_Bot1.controls.append(self.controls[0])
        PH_Bot1.controls.append(self.controls[1])
        PH_Bot2.controls.append(self.controls[0])
        PH_Bot2.controls.append(self.controls[2])

        PH_Bot1.setX(self.centerX - 250)
        PH_Bot1.setY(self.centerY + 100)
        PH_Bot2.setX(self.centerX + 184)
        PH_Bot2.setY(self.centerY + 100)

        self.placeholdersList.append(PH_Bot1)
        self.placeholdersList.append(PH_Bot2)

        PH_Bot1.plBtn.clicked.connect(lambda: self.parentWidget.commandWaitTrigger(PH_Bot1))
        PH_Bot2.plBtn.clicked.connect(lambda: self.parentWidget.commandWaitTrigger(PH_Bot2))

    def checkLogicAssigned(self):
        if self.condition is not None and self.conditionVal is not None and self.logicItem['itemID'] is not None:
            return True
        else:
            return False

    def checkThenAssigned(self):
        if self.thenActionVal is not None and self.thenActionRef['itemID'] is not None:
            return True
        else:
            return False

    def checkElseAssigned(self):
        if self.elseActionVal is not None and self.elseActionRef['itemID'] is not None:
            return True
        else:
            return False

    def checkConditionType(self):
        try:
            float(self.conditionVal)
            return "float"
        except ValueError:
            return "str"

    def hoverEnterEvent(self, event):
        self.isHovered = True
        self.update()
        super(logicBuilderWidget, self).hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.isHovered = False
        self.update()
        super(logicBuilderWidget, self).hoverLeaveEvent(event)

    def paint(self, painter, option, widget=None):

        self.setMinimumWidth(self.baseWidget.width())
        self.setMinimumHeight(self.baseWidget.height())

        super().paint(painter, option, widget)


class CustomPixMap(QGraphicsPixmapItem):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Default Pen and Brush Colors
        self.penHover = QPen(Qt.red, 2)
        self.brushHover = QBrush(QColor(214, 13, 36))
        self.penTransparent = QPen(Qt.white, 2)
        self.brushTransparent = QBrush(QColor(255, 255, 255))

        # Default Flags
        self.setFlag(self.ItemIsMovable)
        self.setFlag(self.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self._is_hovered = False

        # Internal parameters
        self.line = None
        self.diagLen = int((self.boundingRect().width() ** 2 + self.boundingRect().height() ** 2) ** (1 / 2))

        self.topCP = False
        self.bottomCP = False
        self.leftCP = False
        self.rightCP = False
        self.topLeftCP = False
        self.topRightCP = False
        self.bottomLeftCP = True
        self.bottomRightCP = False

        # List of attached/created control points
        self.controls = []

        # Will check which points to create and create them
        for posID, create in enumerate((self.topCP, self.bottomCP, self.leftCP, self.rightCP, self.topLeftCP,
                                        self.topRightCP, self.bottomLeftCP, self.bottomRightCP)):
            if create:
                # Create and color the control point
                control = ControlPoint(self, posID)
                self.controls.append(control)
                control.setPen(self.penHover)
                control.setBrush(self.brushHover)

                # Set control point position based on posID
                if posID == 0:
                    xDistance = self.boundingRect().width() / 2
                    yDistance = self.boundingRect().y()
                    yCorrectionFactor = int(self.diagLen * 0.1)

                    control.setX(xDistance)
                    control.setY(yDistance - yCorrectionFactor)

                if posID == 1:
                    xDistance = self.boundingRect().width() / 2
                    yDistance = self.boundingRect().height()
                    yCorrectionFactor = int(self.diagLen * 0.1)

                    control.setX(xDistance)
                    control.setY(yDistance + yCorrectionFactor)

                if posID == 2:
                    xDistance = self.boundingRect().x()
                    yDistance = self.boundingRect().height() / 2
                    xCorrectionFactor = int(self.diagLen * 0.1)

                    control.setX(xDistance - xCorrectionFactor)
                    control.setY(yDistance)

                if posID == 3:
                    xDistance = self.boundingRect().width()
                    yDistance = self.boundingRect().height() / 2
                    xCorrectionFactor = int(self.diagLen * 0.1)

                    control.setX(xDistance + xCorrectionFactor)
                    control.setY(yDistance)

                if posID == 4:
                    pass

                if posID == 5:
                    pass

                if posID == 6:
                    xDistance = self.boundingRect().x()
                    yDistance = self.boundingRect().height()
                    xCorrectionFactor = int(self.diagLen * 0.1)
                    yCorrectionFactor = int(self.diagLen * 0.1)

                    control.setX(xDistance - xCorrectionFactor)
                    control.setY(yDistance + yCorrectionFactor)

                if posID == 7:
                    pass


class startSlideHolder(QGraphicsWidget):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Default Pen and Brush Colors
        self.penHover = QPen(Qt.red, 2)
        self.brushHover = QBrush(QColor(214, 13, 36))
        self.penTransparent = QPen(Qt.white, 2)
        self.brushTransparent = QBrush(QColor(255, 255, 255))

        # Default Flags
        self.setFlag(self.ItemIsMovable)
        self.setFlag(self.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self._is_hovered = False
        self.isClicked = False

        # Internal parameters
        self.line = None

        self.topCP = True
        self.bottomCP = True
        self.leftCP = False
        self.rightCP = False
        self.topLeftCP = False
        self.topRightCP = False
        self.bottomLeftCP = False
        self.bottomRightCP = False

        # List of attached/created control points
        self.controls = []

        # Will check which points to create and create them
        for posID, create in enumerate((self.topCP, self.bottomCP, self.leftCP, self.rightCP, self.topLeftCP,
                                        self.topRightCP, self.bottomLeftCP, self.bottomRightCP)):

            if create:
                # Create and color the control point
                control = ControlPoint(self, posID)
                self.controls.append(control)
                control.setPen(self.penHover)
                control.setBrush(self.brushHover)

    def updatePositionCP(self):

        diagLen = int((self.boundingRect().width() ** 2 + self.boundingRect().height() ** 2) ** (1 / 2))

        for CP in self.controls:
            posID = CP.posID

            # Set control point position based on posID
            if posID == 0:
                xDistance = self.boundingRect().width() / 2
                yDistance = self.boundingRect().y()
                yCorrectionFactor = int(diagLen * 0.05)

                CP.setX(xDistance)
                CP.setY(yDistance - yCorrectionFactor)

            if posID == 1:
                xDistance = self.boundingRect().width() / 2
                yDistance = self.boundingRect().height()
                yCorrectionFactor = int(diagLen * 0.05)

                CP.setX(xDistance)
                CP.setY(yDistance + yCorrectionFactor)

            if posID == 2:
                xDistance = self.boundingRect().x()
                yDistance = self.boundingRect().height() / 2
                xCorrectionFactor = int(diagLen * 0.1)

                CP.setX(xDistance - xCorrectionFactor)
                CP.setY(yDistance)

            if posID == 3:
                xDistance = self.boundingRect().width()
                yDistance = self.boundingRect().height() / 2
                xCorrectionFactor = int(diagLen * 0.1)

                CP.setX(xDistance + xCorrectionFactor)
                CP.setY(yDistance)

            if posID == 4:
                pass

            if posID == 5:
                pass

            if posID == 6:
                xDistance = self.boundingRect().x()
                yDistance = self.boundingRect().height()
                xCorrectionFactor = int(diagLen * 0.1)
                yCorrectionFactor = int(diagLen * 0.1)

                CP.setX(xDistance - xCorrectionFactor)
                CP.setY(yDistance + yCorrectionFactor)

            if posID == 7:
                pass

    def resizeEvent(self, event):
        self.updatePositionCP()
        super(startSlideHolder, self).resizeEvent(event)

    def hoverEnterEvent(self, event):
        self._is_hovered = True
        self.update()
        super(startSlideHolder, self).hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._is_hovered = False
        self.update()
        super(startSlideHolder, self).hoverLeaveEvent(event)

    def paint(self, painter, option, widget=None):

        if self._is_hovered or self.isClicked:
            painter.save()
            pen = QPen(QColor("red"))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRect(self.boundingRect())
            painter.restore()
        else:
            painter.save()
            pen = QPen(QColor("transparent"))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRect(self.boundingRect())
            painter.restore()

        super().paint(painter, option, widget)


class modedGraphicsScene(QGraphicsScene):
    startButtonOn = pyqtSignal()
    startButtonOff = pyqtSignal()

    def __init__(self, x, y, width, height, parent=None):
        QGraphicsScene.__init__(self, parent)
        self.rectPen = QPen(Qt.transparent, 2)
        self.rectItem = self.addRect(QRectF(x, y, width - 1, height + 100), self.rectPen)

        self.parentView = parent
        self.startItem = None
        self.newConnection = None
        self.notDragged = False
        self.dragStarted = False

    def controlPointAt(self, pos):
        mask = QPainterPath()
        mask.setFillRule(Qt.WindingFill)
        for item in self.items(pos):
            if mask.contains(pos):
                # ignore objects hidden by others
                return
            if isinstance(item, ControlPoint):
                return item
            if not isinstance(item, Connection):
                mask.addPath(item.shape().translated(item.scenePos()))

    def mousePressEvent(self, event):
        self.notDragged = True
        self.dragStarted = True

        # Detect New Line add
        if event.button() == Qt.LeftButton:
            item = self.controlPointAt(event.scenePos())
            if item:
                self.startItem = item
                self.newConnection = Connection(item, event.scenePos())
                self.addItem(self.newConnection)

            deleteLine = True
            itemsUnderClick = self.items(event.scenePos())
            for item in itemsUnderClick:
                if type(item) == ControlPoint:
                    deleteLine = False

            if deleteLine is True:
                for item in itemsUnderClick:
                    if type(item) == Connection:
                        startCP, endCP = item.controlPoints()

                        if startCP is not None:
                            startCP.removeLine(item)

                        if endCP is not None:
                            endCP.removeLine(item)

        super(modedGraphicsScene, self).mousePressEvent(event)

    def mouseMoveEvent(self, event):
        global sceneBeingUpdated
        self.notDragged = False
        sceneBeingUpdated = False
        if self.newConnection:
            item = self.controlPointAt(event.scenePos())
            if item and item != self.startItem and self.startItem.posID != item.posID:
                p2 = item.scenePos()
            else:
                p2 = event.scenePos()
            self.newConnection.setP2(p2)
            return

        if self.dragStarted:

            if event.scenePos().x() < self.sceneRect().x() + 100:
                self.setSceneRect(QRectF(self.sceneRect().x() - 200,
                                         self.sceneRect().y(),
                                         self.sceneRect().width() + 200,
                                         self.sceneRect().height()))

            if event.scenePos().y() < self.sceneRect().y() + 100:
                self.setSceneRect(QRectF(self.sceneRect().x(),
                                         self.sceneRect().y() - 200,
                                         self.sceneRect().width(),
                                         self.sceneRect().height() + 200))

            if event.scenePos().x() > self.sceneRect().width() - 100:
                self.setSceneRect(QRectF(self.sceneRect().x(),
                                         self.sceneRect().y(),
                                         self.sceneRect().width() + 200,
                                         self.sceneRect().height()))

            if event.scenePos().y() > self.sceneRect().height() - 100:
                self.setSceneRect(QRectF(self.sceneRect().x(),
                                         self.sceneRect().y(),
                                         self.sceneRect().width(),
                                         self.sceneRect().height() + 200))

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        global mainStackList
        global TOGGLE_FLAG
        global CONN_START
        global imgList

        self.dragStarted = False

        if self.newConnection:
            item = self.controlPointAt(event.scenePos())
            if item and item != self.startItem:
                self.newConnection.setEnd(item)
                if self.startItem.addLine(self.newConnection):
                    item.addLine(self.newConnection)
                else:
                    # delete the connection if it exists; remove the following
                    # line if this feature is not required
                    self.startItem.removeLine(self.newConnection)
                    self.removeItem(self.newConnection)
                    item.removeLine(self.newConnection)  # Experimental
            else:
                self.removeItem(self.newConnection)
        self.startItem = self.newConnection = None

        if self.notDragged:
            # Toggle Start button Color
            if event.button() == Qt.LeftButton:

                itemClicked = self.itemAt(event.scenePos(), QTransform())

                if itemClicked == mainStackList[0] and TOGGLE_FLAG == 0:
                    itemClicked.setPixmap(QPixmap.fromImage(imgList[1]))
                    TOGGLE_FLAG = 1

                    self.startButtonOn.emit()

                elif itemClicked == mainStackList[0] and TOGGLE_FLAG == 1:
                    itemClicked.setPixmap(QPixmap.fromImage(imgList[0]))
                    TOGGLE_FLAG = 0

                    self.startButtonOff.emit()

        super().mouseReleaseEvent(event)


class mapAreaWidget(QWidget, QGraphicsItem):
    updateMainStack = pyqtSignal()
    startSlideCrated = pyqtSignal()
    actionAssigned = pyqtSignal()
    defineCriteria = pyqtSignal(logicBuilderWidget)
    openSubMenu = pyqtSignal()

    def __init__(self):
        super(mapAreaWidget, self).__init__()

        global mainStackList

        # Load Widget UI File
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\mapArea.ui")
        uic.loadUi(UI_file, self)

        # Start Slide Parameters
        self.created = False
        self.graphicItemHolder = None
        self.activeSlide = None
        self.parentSlide = None
        self.startObject = None
        self.defaultSelectButton = None
        self.buttonTobeReplaced = None
        self.layoutToChange = None

        # Command Button Parameters
        self.commandWait = False
        self.commandWaitBtnID = None

        # Logic Builder Parameters
        self.activeLogicBuilder = None
        self.logicActionAssigned = False
        self.outThenCapWait = False
        self.outElseCapWait = False

        # Define Linking Pens
        self.greenPen = QBrush(Qt.green)
        self.blackPen = QPen(Qt.black)
        self.blackPen.setWidth(6)

        # Set View and Scene
        self.map1Scene = modedGraphicsScene(0, 0, self.mapArea1.height(), self.mapArea1.width(), self.mapArea1)
        self.mapArea1.setScene(self.map1Scene)
        self.mapArea1.setAlignment(Qt.AlignTop)

        # Load Images/Icons
        self.startGrayImg = QImage(
            os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\startGray.svg"))
        self.startGreenImg = QImage(
            os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\startGreen.svg"))

        imgList.append(self.startGrayImg)
        imgList.append(self.startGreenImg)

        # Convert to QGraphicsItem
        self.startBtnItem = CustomPixMap(QPixmap.fromImage(self.startGrayImg))

        # Define Initial Item Position
        self.startBtnItem.setPos(self.map1Scene.width() / 2, (200 + self.map1Scene.height()) * 0.07)

        # Add Start Button to Scene
        self.map1Scene.addItem(self.startBtnItem)

        # Add Start Items to LIFO Stack
        mainStackList.append(self.startBtnItem)

        # # Connect Signals and Slots
        # self.undoBtn.clicked.connect(self.undoItem)
        # self.redoBtn.clicked.connect(self.redoItem)
        self.map1Scene.startButtonOn.connect(self.createStartSlide)
        self.map1Scene.startButtonOn.connect(self.forwardStartOnSignal)
        self.map1Scene.startButtonOff.connect(self.hideStartSlide)

    def toolBoxEventMonitor(self, pressedItem):
        global CURRENT_SELECTED
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        # Placeholder Button Press
        if pressedItem.objectName() == "btn11_11":
            self.createPlaceHolder()

        # If Button Press
        if pressedItem.objectName() == "btn11_12" and self.commandWait is True and self.commandWaitBtnID.purpose is None:
            self.commandWaitBtnID.isClicked = False
            self.commandWaitBtnID.update()
            objAddr = self.commandWaitBtnID
            self.createLogicBuilder(objAddr)
            self.commandWait = False
            self.commandWaitBtnID = None
            QApplication.restoreOverrideCursor()

        if pressedItem.objectName() == "btn11_13":
            sArrowImgItem = self.createNewImg(f"icons\\mapArea\\displayIcons\\s_arrow.png")
            self.map1Scene.addItem(sArrowImgItem)

        # Open Button Press
        if pressedItem.objectName() == "btn11_14" and self.commandWait is True:
            self.commandWaitBtnID.setOpenAction()
            self.commandWaitBtnID.isClicked = False
            self.commandWaitBtnID.update()
            objAddr = self.commandWaitBtnID
            CURRENT_SELECTED = [objAddr, objAddr.parentWidget]
            self.commandWaitBtnID.windowView.slidePreview.clicked.connect(lambda: self.commandSlideLink(objAddr))
            self.createPlaceHolder()
            self.commandWait = False
            self.commandWaitBtnID = None
            QApplication.restoreOverrideCursor()

        # Close Button Press
        if pressedItem.objectName() == "btn11_21" and self.commandWait is True:
            self.commandWaitBtnID.setCloseAction()
            self.commandWaitBtnID.isClicked = False
            self.commandWaitBtnID.update()
            objAddr = self.commandWaitBtnID
            self.commandWaitBtnID.windowView.slidePreview.clicked.connect(lambda: self.commandSlideLink(objAddr))
            self.commandWait = False
            self.commandWaitBtnID = None
            QApplication.restoreOverrideCursor()

        # Print Button Press
        if pressedItem.objectName() == "btn11_22":
            if self.activeLogicBuilder is not None:
                if self.activeLogicBuilder.actionUnderProcess == "Then":
                    self.logicActionAssigned = True
                    self.activeLogicBuilder.thenAction = "Print"
                    self.activeLogicBuilder.baseWidget.thenBtn.setText("Print" + '\n' + 'None' + '=' + '\n' + 'None')

                if self.activeLogicBuilder.actionUnderProcess == "Else":
                    self.logicActionAssigned = True
                    self.activeLogicBuilder.elseAction = "Print"
                    self.activeLogicBuilder.baseWidget.elseBtn.setText("Print" + '\n' + 'None' + '=' + '\n' + 'None')

        # Splitter Button Press
        if pressedItem.objectName() == "splitBtn":
            self.createSplitter()

        # Mouse Interaction Button Press
        if pressedItem.objectName() == "mouseBtn" and self.commandWait is True:
            self.commandWaitBtnID.isClicked = False
            self.commandWaitBtnID.setMouseAction()
            objAddr = self.commandWaitBtnID
            CURRENT_SELECTED = [objAddr, objAddr.parentWidget]
            self.commandWaitBtnID.plBtn.clicked.connect(lambda: self.commandSlideLink(objAddr))
            self.createPlaceHolder()
            self.commandWait = False
            self.commandWaitBtnID = None
            QApplication.restoreOverrideCursor()

    def commandWaitTrigger(self, commandBtnID):
        if not self.commandWait and commandBtnID.purpose is None:
            self.commandWaitBtnID = commandBtnID
            self.commandWaitBtnID.isClicked = True
            self.commandWait = True
            QApplication.setOverrideCursor(Qt.PointingHandCursor)

    def commandSlideLink(self, recvObject):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        if not self.commandWait:
            if type(recvObject) == placeHolderWidget and recvObject.purpose == "Open":
                self.commandWait = True
                self.commandWaitBtnID = recvObject
                QApplication.setOverrideCursor(Qt.PointingHandCursor)

            if type(recvObject) == placeHolderWidget and recvObject.purpose == "Close":
                self.commandWait = True
                self.commandWaitBtnID = recvObject
                QApplication.setOverrideCursor(Qt.PointingHandCursor)

            if type(recvObject) == placeHolderWidget and recvObject.purpose == "MouseAction":
                self.commandWait = True
                self.commandWaitBtnID = recvObject
                QApplication.setOverrideCursor(Qt.PointingHandCursor)

        if type(recvObject) == slidePreviewWidget and self.commandWait is True:
            if self.commandWaitBtnID.purpose == "Open" or self.commandWaitBtnID.purpose == "Close":
                self.commandWaitBtnID.linkedSlide = recvObject
                self.commandWaitBtnID.windowView.slidePreview.setText("")
                self.commandWaitBtnID.windowView.slidePreview.setIcon(
                    self.commandWaitBtnID.linkedSlide.slidePreview.icon())
                self.commandWaitBtnID.windowView.slideLabel.setText(self.commandWaitBtnID.linkedSlide.slideLabel.text())

                existsInStack = False
                for item in mainStackList:
                    if type(item) == list:
                        if item[1] != self.commandWaitBtnID:
                            existsInStack = False
                        else:
                            existsInStack = True
                            item[2] = recvObject
                            break

                if not existsInStack:
                    objAddr = self.commandWaitBtnID
                    self.actionAssigned.emit()
                    mainStackList.append([objAddr.purpose, objAddr, recvObject])
                    UNDO_TRACKER += 1

                    if REDO_TRACKER > 0:
                        removedStackList.pop(-1)
                        REDO_TRACKER -= 1

                self.commandWait = False
                self.commandWaitBtnID = None
                QApplication.restoreOverrideCursor()

        if type(recvObject) == list and self.commandWait is True:
            if self.commandWaitBtnID.purpose == "MouseAction":
                if self.commandWaitBtnID.linkedBtn is not None:
                    if self.commandWaitBtnID in \
                            recvObject[2][self.commandWaitBtnID.linkedSlide][self.commandWaitBtnID.linkedBtn][
                                'actionStartNode']:
                        recvObject[2][self.commandWaitBtnID.linkedSlide][self.commandWaitBtnID.linkedBtn][
                            'actionStartNode'].remove(self.commandWaitBtnID)

                self.commandWaitBtnID.linkedBtn = recvObject[0]
                self.commandWaitBtnID.linkedSlide = recvObject[1]
                self.commandWaitBtnID.infoLinkedBtn.setText("Button: " + recvObject[0].text())
                self.commandWaitBtnID.infoLinkedSlide.setText("Slide: " + recvObject[1].slideLabel.text())

                # Update button build instructions
                if recvObject[2][recvObject[1]][recvObject[0]]['actionStartNode'] is None:
                    recvObject[2][recvObject[1]][recvObject[0]]['actionStartNode'] = [self.commandWaitBtnID]
                else:
                    recvObject[2][recvObject[1]][recvObject[0]]['actionStartNode'].append(self.commandWaitBtnID)

                existsInStack = False
                for item in mainStackList:
                    if type(item) == list:
                        if item[1] != self.commandWaitBtnID:
                            existsInStack = False
                        else:
                            existsInStack = True
                            item[2] = recvObject
                            break

                if not existsInStack:
                    objAddr = self.commandWaitBtnID
                    self.actionAssigned.emit()
                    mainStackList.append([objAddr.purpose, objAddr, recvObject])
                    UNDO_TRACKER += 1

                    if REDO_TRACKER > 0:
                        removedStackList.pop(-1)
                        REDO_TRACKER -= 1

                self.commandWait = False
                self.commandWaitBtnID = None
                QApplication.restoreOverrideCursor()

    def cancelCommandWait(self):
        if self.commandWaitBtnID is not None:
            self.commandWaitBtnID.isClicked = False
            self.commandWaitBtnID.update()

        self.commandWait = False
        self.commandWaitBtnID = None
        QApplication.restoreOverrideCursor()

    # ############################ Start Slide Methods ###########################################

    def createStartSlide(self):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        if not self.created:

            # Create a GraphicWidget to hold the proxy (Better to use this for mouse events)
            self.graphicItemHolder = startSlideHolder()
            self.startObject = self.graphicItemHolder
            self.map1Scene.addItem(self.graphicItemHolder)

            # Create a proxy to house the actual widget
            proxy = QGraphicsProxyWidget(self.graphicItemHolder)

            # Create the widget inside a frame
            frame = QFrame()
            frame.setStyleSheet("QFrame{background: transparent; border: none}")
            label = QLabel()
            label.setText("Start with:")
            label.setStyleSheet("color:green; font-size:12px; font-weight:bold;")
            label.setAlignment(Qt.AlignCenter)
            button = QToolButton()
            button.setText("Select Slide")
            button.setFixedSize(160, 150)
            vLayout = QVBoxLayout()
            vLayout.addWidget(label)
            vLayout.addWidget(button)
            vLayout.setAlignment(Qt.AlignCenter)
            frame.setLayout(vLayout)

            # Add widget inside the proxy holder
            proxy.setWidget(frame)

            # Get previous item and set GraphicWidget size and position based on this
            prevItem = mainStackList[0]
            posPrevItem = prevItem.pos()
            linkedCPs = []
            linkedLines = []

            # Clear all connections of Start Button, while getting reference of next element as well (if connected)
            afterElement = None
            for CP in prevItem.controls:
                for line in CP.lines:
                    startCP, endCP = line.controlPoints()
                    linkedLines.append(line)
                    linkedCPs.append(startCP)
                    linkedCPs.append(endCP)

                for line in linkedLines:
                    for lineCP in linkedCPs:
                        lineCP.removeLine(line)

            self.graphicItemHolder.setGeometry(proxy.geometry())
            self.graphicItemHolder.setPos(posPrevItem.x() - 95, posPrevItem.y() + 125)

            # Inner Widget signal connections
            button.clicked.connect(lambda: self.slideAddrCapture(button, vLayout, None))

            # Add GraphicWidget to main stack and Index 1
            mainStackList.insert(1, self.graphicItemHolder)

            # connect it with Start Button and next element which was connected to Start Button (can be multiple)
            if len(mainStackList) > 2:
                self.generateLine(prevItem, self.graphicItemHolder)

                for CP in linkedCPs:
                    if CP != prevItem.controls[0]:
                        self.generateLine(self.graphicItemHolder, CP.parentObject)
            else:
                self.generateLine(prevItem, self.graphicItemHolder)
                self.createPlaceHolder()
                self.updateMainStack.emit()

            # Set Initialization parameters
            self.created = True
            self.defaultSelectButton = button
            self.activeSlide = button

            UNDO_TRACKER += 1

            if REDO_TRACKER > 0:
                removedStackList.pop(-1)
                REDO_TRACKER -= 1

        else:
            if not self.graphicItemHolder.isVisible():
                self.graphicItemHolder.setVisible(True)

                prevItem = mainStackList[0]
                linkedCPs = []
                linkedLines = []

                # Clear all connections of previous element (Start Button)
                for CP in prevItem.controls:
                    for line in CP.lines:
                        startCP, endCP = line.controlPoints()
                        linkedLines.append(line)
                        linkedCPs.append(startCP)
                        linkedCPs.append(endCP)

                    for line in linkedLines:
                        for lineCP in linkedCPs:
                            lineCP.removeLine(line)

                # Adjust position of start slide relative to previous element
                posPrevItem = prevItem.pos()
                self.graphicItemHolder.setPos(posPrevItem.x() - 95, posPrevItem.y() + 125)

                # Insert back into mainStackList at index 1 (second position)
                mainStackList.insert(1, self.graphicItemHolder)

                # connect it with prev element (Start Button) and next element (index = 2) is exists
                if len(mainStackList) > 2:
                    self.generateLine(prevItem, self.graphicItemHolder)

                    for CP in linkedCPs:
                        if CP != prevItem.controls[0]:
                            self.generateLine(self.graphicItemHolder, CP.parentObject)
                else:
                    self.generateLine(prevItem, self.graphicItemHolder)
                    self.createPlaceHolder()
                    self.updateMainStack.emit()

                UNDO_TRACKER += 1

                if REDO_TRACKER > 0:
                    removedStackList.pop(-1)
                    REDO_TRACKER -= 1

    def hideStartSlide(self):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        itemIdx = mainStackList.index(self.graphicItemHolder)
        mainStackList.remove(self.graphicItemHolder)
        self.graphicItemHolder.hide()
        removedStackList.append(self.graphicItemHolder)

        linkedCPs = []
        linkedLines = []

        for CP in self.graphicItemHolder.controls:
            for line in CP.lines:
                startCP, endCP = line.controlPoints()
                linkedLines.append(line)
                linkedCPs.append(startCP)
                linkedCPs.append(endCP)

            for line in linkedLines:
                for lineCP in linkedCPs:
                    lineCP.removeLine(line)

        if len(mainStackList) > 1:
            for CP in linkedCPs:
                if CP not in self.graphicItemHolder.controls:
                    self.generateLine(mainStackList[itemIdx - 1], CP.parentObject)

        self.setDefaultSelectButton()

        UNDO_TRACKER -= 1
        REDO_TRACKER += 1

    def slideAddrCapture(self, *arg):

        if len(arg) == 3:
            self.buttonTobeReplaced = arg[0]
            self.layoutToChange = arg[1]
            QApplication.setOverrideCursor(Qt.PointingHandCursor)

            if type(arg[0]) == slidePreviewWidget:
                arg[0].extraText.setText("Select a new slide")

            self.graphicItemHolder.isClicked = True
            self.graphicItemHolder.update()

        if len(arg) == 1:
            if self.buttonTobeReplaced is not None and self.layoutToChange is not None:
                self.buttonTobeReplaced.hide()
                self.parentSlide = arg[0]
                dummySlide = slidePreviewWidget()
                dummySlide.slideLabel.setText(arg[0].slideLabel.text())
                dummySlide.slidePreview.setIcon(arg[0].slidePreview.icon())

                dummySlide.newSlideBtn.setIcon(QIcon())
                dummySlide.newSlideBtn.setText("Remove")
                dummySlide.newSlideBtn.setFixedWidth(50)
                dummySlide.extraText.setText("Add new action")

                dummySlide.slidePreview.clicked.connect(
                    lambda: self.slideAddrCapture(dummySlide, self.layoutToChange, None))
                dummySlide.newSlideBtn.clicked.connect(self.setDefaultSelectButton)

                self.layoutToChange.addWidget(dummySlide)
                self.activeSlide = dummySlide
                self.buttonTobeReplaced = None
                QApplication.restoreOverrideCursor()

                self.graphicItemHolder.isClicked = False
                self.graphicItemHolder.update()

    def cancelSlideAddrCapture(self):
        self.buttonTobeReplaced = None
        if self.activeSlide is not None and type(self.activeSlide) != QToolButton:
            self.activeSlide.extraText.setText("Add new action")
        QApplication.restoreOverrideCursor()
        if self.graphicItemHolder is not None:
            self.graphicItemHolder.isClicked = False
            self.graphicItemHolder.update()

    def setDefaultSelectButton(self):

        if self.activeSlide is not None:
            self.parentSlide = None
            self.activeSlide.hide()
            self.defaultSelectButton.show()

    # ############################ Start Slide Methods End ########################################
    #
    # ############################ Custom Pix Map Methods Start ###################################

    def createNewImg(self, imgDir):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        newImg = QImage(os.path.join(Path(__file__).resolve().parent, imgDir))
        newImgItem = CustomPixMap(QPixmap.fromImage(newImg))
        newImgItemGeometry = QRectF(newImgItem.boundingRect())

        for item in reversed(mainStackList):
            if type(item) is not list:
                prevItem = item
                posPrevItem = prevItem.pos()
                break
            else:
                pass

        if type(prevItem) != logicBuilderWidget:
            if type(prevItem) == startSlideHolder:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() + 5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                newImgItem.setPos(xPosition, yPosition)
                mainStackList.append(newImgItem)

                self.generateLine(prevItem, newImgItem)

            elif type(prevItem) == placeHolderWidget:
                if prevItem.purpose == "Close":
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() + 5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 60

                    newImgItem.setPos(xPosition, yPosition)
                    mainStackList.append(newImgItem)
                else:
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() + 5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                    newImgItem.setPos(xPosition, yPosition)
                    mainStackList.append(newImgItem)

                    self.generateLine(prevItem, newImgItem)

            elif type(prevItem) == splitterWidget:
                displayed = False
                for idx, PHC in enumerate(prevItem.placeholdersList):
                    if PHC.purpose == "Close":
                        pass
                    else:
                        xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() + 5
                        yPosition = posPrevItem.y() + prevItem.controls[idx + 1].y() + 80

                        newImgItem.setPos(xPosition, yPosition)
                        mainStackList.append(newImgItem)

                        self.generateLine(prevItem, newImgItem)
                        displayed = True
                        break

                if not displayed:
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() + 5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 100

                    newImgItem.setPos(xPosition, yPosition)
                    mainStackList.append(newImgItem)

            else:
                xPosition = posPrevItem.x() + prevItem.controls[0].x() + 5
                yPosition = posPrevItem.y() + prevItem.controls[0].y() + 80

                newImgItem.setPos(xPosition, yPosition)
                mainStackList.append(newImgItem)

                self.generateLine(prevItem, newImgItem)

            UNDO_TRACKER += 1

            if REDO_TRACKER > 0:
                removedStackList.pop(-1)
                REDO_TRACKER -= 1

            return newImgItem
        return None

    # ############################ Custom Pix Map Methods End #####################################
    #
    # ############################ Placeholder Methods Start ######################################

    def createPlaceHolder(self):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER
        global CURRENT_SELECTED

        yPosition = 0

        placeHolder = placeHolderWidget(parentWidget=self)
        placeHolder.plBtn.clicked.connect(lambda: self.commandWaitTrigger(placeHolder))
        placeHolder.setFlag(self.ItemIsMovable)

        if len(CURRENT_SELECTED) > 0:
            if type(CURRENT_SELECTED[1]) == splitterWidget:
                print(CURRENT_SELECTED[0].controls)
                if len(CURRENT_SELECTED[0].controls[1].lines) > 0:
                    return
                else:
                    prevItem = CURRENT_SELECTED[1]
                    posPrevItem = prevItem.pos()

            elif type(CURRENT_SELECTED[1]) == logicBuilderWidget:
                if len(CURRENT_SELECTED[0].controls[1].lines) > 0:
                    return
                else:
                    prevItem = CURRENT_SELECTED[1]
                    posPrevItem = prevItem.pos()

            elif type(CURRENT_SELECTED[1]) == mapAreaWidget:
                if len(CURRENT_SELECTED[0].controls[1].lines) > 0:
                    return
                else:
                    prevItem = CURRENT_SELECTED[0]
                    posPrevItem = prevItem.pos()
            else:
                for item in reversed(mainStackList):
                    if type(item) is not list:
                        prevItem = item
                        posPrevItem = prevItem.pos()
                        break
                    else:
                        pass
        else:
            for item in reversed(mainStackList):
                if type(item) is not list:
                    prevItem = item
                    posPrevItem = prevItem.pos()
                    break
                else:
                    pass

        if type(prevItem) == startSlideHolder:
            xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
            yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

            placeHolder.setPos(xPosition, yPosition)
            mainStackList.append(placeHolder)

            self.generateLine(prevItem, placeHolder)

        elif type(prevItem) == logicBuilderWidget:
            displayed = False
            for idx, PHC in enumerate(prevItem.placeholdersList):
                if len(CURRENT_SELECTED) > 0:
                    if PHC == CURRENT_SELECTED[0]:
                        if PHC.purpose == "Close":
                            pass
                        else:
                            xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() - 32.5
                            yPosition = posPrevItem.y() + 500

                            placeHolder.setPos(xPosition, yPosition)
                            mainStackList.append(placeHolder)

                            self.generateLine(PHC, placeHolder)
                            displayed = True
                            break
                else:
                    if PHC.purpose == "Close":
                        pass
                    else:
                        xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() - 32.5
                        yPosition = posPrevItem.y() + 500

                        placeHolder.setPos(xPosition, yPosition)
                        mainStackList.append(placeHolder)

                        self.generateLine(PHC, placeHolder)
                        displayed = True
                        break

            if not displayed:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 140

                placeHolder.setPos(xPosition, yPosition)
                mainStackList.append(placeHolder)

        elif type(prevItem) == placeHolderWidget:
            if prevItem.purpose == "Close":
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 60

                placeHolder.setPos(xPosition, yPosition)
                mainStackList.append(placeHolder)

            elif prevItem.purpose == "Open":

                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
                yPosition = posPrevItem.y() + 182.0 + 60

                placeHolder.setPos(xPosition, yPosition)
                mainStackList.append(placeHolder)
                self.generateLine(prevItem, placeHolder)

            else:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                placeHolder.setPos(xPosition, yPosition)
                mainStackList.append(placeHolder)
                self.generateLine(prevItem, placeHolder)

        elif type(prevItem) == splitterWidget:
            displayed = False
            for idx, PHC in enumerate(prevItem.placeholdersList):
                if len(CURRENT_SELECTED) > 0:
                    if PHC == CURRENT_SELECTED[0]:
                        if PHC.purpose == "Close":
                            pass
                        else:
                            xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() - 32.5
                            yPosition = posPrevItem.y() + 220.0 + 60

                            placeHolder.setPos(xPosition, yPosition)
                            mainStackList.append(placeHolder)

                            self.generateLine(PHC, placeHolder)
                            displayed = True
                            break
                else:
                    if PHC.purpose == "Close":
                        pass
                    else:
                        xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() - 32.5
                        yPosition = posPrevItem.y() + 220.0 + 60

                        placeHolder.setPos(xPosition, yPosition)
                        mainStackList.append(placeHolder)

                        self.generateLine(PHC, placeHolder)
                        displayed = True
                        break

            if not displayed:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 32.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 140

                placeHolder.setPos(xPosition, yPosition)
                mainStackList.append(placeHolder)

        else:
            xPosition = posPrevItem.x() + prevItem.controls[0].x() - 32.5
            yPosition = posPrevItem.y() + prevItem.controls[0].y() + 80

            placeHolder.setPos(xPosition, yPosition)
            mainStackList.append(placeHolder)

            self.generateLine(prevItem, placeHolder)

        UNDO_TRACKER += 1

        if REDO_TRACKER > 0:
            removedStackList.pop(-1)
            REDO_TRACKER -= 1

        self.map1Scene.addItem(placeHolder)
        CURRENT_SELECTED = []

        if self.map1Scene.sceneRect().height() - yPosition < 150:
            self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x(),
                                        self.map1Scene.sceneRect().y(),
                                        self.map1Scene.sceneRect().width(),
                                        self.map1Scene.sceneRect().height() + 200))

    def updatePlaceholderPreview(self):
        pass

    def deletePlaceholderPreview(self, deletedSlide):

        # First Check elements in Main Stack List
        for element in mainStackList:
            if type(element) == placeHolderWidget:
                if element.linkedSlide == deletedSlide:
                    element.linkedSlide = None
                    element.linkedBtn = None
                    element.infoLinkedBtn.setText("No Button")
                    element.infoLinkedSlide.setText("No Slide")
                    element.windowView.slidePreview.setText("No Selected Window")
                    element.windowView.slidePreview.setIcon(QIcon())
                    element.windowView.slideLabel.setText("-")

            if type(element) == splitterWidget:
                for PH in element.placeholdersList:
                    if PH.linkedSlide == deletedSlide:
                        PH.linkedSlide = None
                        PH.linkedBtn = None
                        PH.infoLinkedBtn.setText("No Button")
                        PH.infoLinkedSlide.setText("No Slide")
                        PH.windowView.slidePreview.setText("No Selected Window")
                        PH.windowView.slidePreview.setIcon(QIcon())
                        PH.windowView.slideLabel.setText("-")

        # Then Check elements in Removed Stack List
        for element in removedStackList:
            if type(element) == placeHolderWidget:
                if element.linkedSlide == deletedSlide:
                    element.linkedSlide = None
                    element.windowView.slidePreview.setText("No Selected Window")
                    element.windowView.slidePreview.setIcon(QIcon())
                    element.windowView.slideLabel.setText("-")

            if type(element) == splitterWidget:
                for PH in element.placeholdersList:
                    if PH.linkedSlide == deletedSlide:
                        PH.linkedSlide = None
                        PH.windowView.slidePreview.setText("No Selected Window")
                        PH.windowView.slidePreview.setIcon(QIcon())
                        PH.windowView.slideLabel.setText("-")

    # ############################ Placeholder Methods End ########################################
    #
    # ############################ Splitter Methods Start #########################################

    def createSplitter(self):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        xPosition = 0
        yPosition = 0

        newSplitterImage = QImage(
            os.path.join(Path(__file__).resolve().parent, f"icons\\mapArea\\displayIcons\\Add.png"))
        newSplitterItem = splitterWidget(self, QPixmap.fromImage(newSplitterImage))
        newImgItemGeometry = QRectF(newSplitterItem.boundingRect())

        for item in reversed(mainStackList):
            if type(item) is not list:
                prevItem = item
                posPrevItem = prevItem.pos()
                break
            else:
                pass

        if type(prevItem) != logicBuilderWidget:
            if type(prevItem) == startSlideHolder:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 12.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                newSplitterItem.setPos(xPosition, yPosition)
                mainStackList.append(newSplitterItem)

                self.generateLine(prevItem, newSplitterItem)

            elif type(prevItem) == placeHolderWidget:
                if prevItem.purpose == "Close":
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() - 12.5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 60

                    newSplitterItem.setPos(xPosition, yPosition)
                    mainStackList.append(newSplitterItem)
                else:
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() - 12.5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                    newSplitterItem.setPos(xPosition, yPosition)
                    mainStackList.append(newSplitterItem)

                    self.generateLine(prevItem, newSplitterItem)

            elif type(prevItem) == splitterWidget:
                displayed = False
                for idx, PHC in enumerate(prevItem.placeholdersList):
                    if PHC.purpose == "Close":
                        pass
                    else:
                        xPosition = posPrevItem.x() + prevItem.controls[idx + 1].x() - 12.5
                        yPosition = posPrevItem.y() + prevItem.controls[idx + 1].y() + 80

                        newSplitterItem.setPos(xPosition, yPosition)
                        mainStackList.append(newSplitterItem)

                        self.generateLine(prevItem, newSplitterItem)
                        displayed = True
                        break

                if not displayed:
                    xPosition = posPrevItem.x() + prevItem.controls[1].x() - 12.5
                    yPosition = posPrevItem.y() + prevItem.controls[1].y() + 140

                    newSplitterItem.setPos(xPosition, yPosition)
                    mainStackList.append(newSplitterItem)

            else:
                xPosition = posPrevItem.x() + prevItem.controls[0].x() - 12.5
                yPosition = posPrevItem.y() + prevItem.controls[0].y() + 80

                newSplitterItem.setPos(xPosition, yPosition)
                mainStackList.append(newSplitterItem)

                self.generateLine(prevItem, newSplitterItem)

            UNDO_TRACKER += 1

            if REDO_TRACKER > 0:
                removedStackList.pop(-1)
                REDO_TRACKER -= 1

            self.map1Scene.addItem(newSplitterItem)

            # Create Offset in Map Scene
            # Check Bottom
            if self.map1Scene.sceneRect().height() - yPosition < 200:
                self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x(),
                                                   self.map1Scene.sceneRect().y(),
                                                   self.map1Scene.sceneRect().width(),
                                                   self.map1Scene.sceneRect().height() + 250))

            # Check Left
            if self.map1Scene.sceneRect().x() - (xPosition - 250) > -150:
                self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x() - 200,
                                                   self.map1Scene.sceneRect().y(),
                                                   self.map1Scene.sceneRect().width() + 200,
                                                   self.map1Scene.sceneRect().height()))

            # Check Right
            if self.map1Scene.sceneRect().width() - (xPosition + 250) < 150:
                self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x(),
                                                   self.map1Scene.sceneRect().y(),
                                                   self.map1Scene.sceneRect().width() + 200,
                                                   self.map1Scene.sceneRect().height()))

    # ############################ Splitter Methods End ###########################################
    #
    # ############################ Logic Builder Methods Start ####################################

    def createLogicBuilder(self, refPlaceHolderWidget):
        global mainStackList
        global removedStackList
        global UNDO_TRACKER
        global REDO_TRACKER

        xPosition = 0
        yPosition = 0
        # Get index of placeholder (Will not work for Splitter)
        try:
            idx = mainStackList.index(refPlaceHolderWidget)
            prevItemList = mainStackList[0:idx]
        except:
            return
            # if refPlaceHolderWidget.parentWidget is not None:
            #     if type(refPlaceHolderWidget.parentWidget) == splitterWidget:
            #         idx = mainStackList.index(refPlaceHolderWidget.parentWidget)
            #         prevItemList = mainStackList[0:idx]
            #     else:
            #         return
            # else:
            #     return

        # Get Reference to previous item (That is not an Action) with reference to placeholder
        for item in reversed(prevItemList):
            if type(item) is not list:
                prevItem = item
                posPrevItem = prevItem.pos()
                break

        # Create new logic Builder
        newLogicBuilder = logicBuilderWidget(self)
        newLogicBuilder.parentPlaceHolder = refPlaceHolderWidget

        connectedItem = []
        for line in refPlaceHolderWidget.controls[0].lines:
            startCP, endCP = line.controlPoints()
            if startCP != refPlaceHolderWidget.controls[0]:
                connectedItem.append(startCP)
                connectedItem.append(startCP.parentObject)
            else:
                connectedItem.append(endCP)
                connectedItem.append(endCP.parentObject)

        # Delete Placeholder for replacement
        refPlaceHolderWidget.setVisible(False)
        linkedCPs = []
        linkedLines = []

        for CP in refPlaceHolderWidget.controls:
            for line in CP.lines:
                startCP, endCP = line.controlPoints()
                linkedLines.append(line)
                linkedCPs.append(startCP)
                linkedCPs.append(endCP)

        for line in linkedLines:
            for CP in linkedCPs:
                CP.removeLine(line)

        if type(prevItem) == startSlideHolder:
            xPosition = posPrevItem.x() + prevItem.controls[1].x() - 161.5
            yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

            newLogicBuilder.setPos(xPosition, yPosition)
            mainStackList[idx] = newLogicBuilder

            self.generateLine(prevItem, newLogicBuilder)

        elif type(prevItem) == placeHolderWidget:
            if prevItem.purpose == "Close":
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 161.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 60

                newLogicBuilder.setPos(xPosition, yPosition)
                mainStackList[idx] = newLogicBuilder
            else:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 161.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 80

                newLogicBuilder.setPos(xPosition, yPosition)
                mainStackList[idx] = newLogicBuilder

                self.generateLine(prevItem, newLogicBuilder)

        elif type(prevItem) == logicBuilderWidget:

            xPosition = newLogicBuilder.parentPlaceHolder.pos().x() + newLogicBuilder.parentPlaceHolder.controls[
                1].x() - 161.5
            yPosition = newLogicBuilder.parentPlaceHolder.pos().y()

            newLogicBuilder.setPos(xPosition, yPosition)
            mainStackList[idx] = newLogicBuilder

            newConn = Connection(connectedItem[0], connectedItem[0].scenePos())
            self.map1Scene.addItem(newConn)
            newConn.setEnd(newLogicBuilder.controls[0])
            connectedItem[0].addLine(newConn)
            newLogicBuilder.controls[0].addLine(newConn)

            # self.generateLine(connectedItem, newLogicBuilder)

        elif type(prevItem) == splitterWidget:
            displayed = False
            for index, PHC in enumerate(prevItem.placeholdersList):
                if PHC.purpose == "Close":
                    pass
                else:
                    xPosition = posPrevItem.x() + prevItem.controls[index + 1].x() - 161.5
                    yPosition = posPrevItem.y() + prevItem.controls[index + 1].y() + 80

                    newLogicBuilder.setPos(xPosition, yPosition)
                    mainStackList[idx] = newLogicBuilder

                    self.generateLine(prevItem, newLogicBuilder)
                    displayed = True
                    break

            if not displayed:
                xPosition = posPrevItem.x() + prevItem.controls[1].x() - 161.5
                yPosition = posPrevItem.y() + prevItem.controls[1].y() + 140

                newLogicBuilder.setPos(xPosition, yPosition)
                mainStackList[idx] = newLogicBuilder

        else:
            xPosition = posPrevItem.x() + prevItem.controls[0].x() - 161.5
            yPosition = posPrevItem.y() + prevItem.controls[0].y() + 80

            newLogicBuilder.setPos(xPosition, yPosition)
            mainStackList[idx] = newLogicBuilder

            self.generateLine(prevItem, newLogicBuilder)

        self.map1Scene.addItem(newLogicBuilder)
        newLogicBuilder.baseWidget.criteriaBtn.clicked.connect(
            lambda: self.forwardDefineCriteriaSignal(newLogicBuilder))
        newLogicBuilder.baseWidget.thenBtn.clicked.connect(lambda: self.enableThenOutputEdit(newLogicBuilder))
        newLogicBuilder.baseWidget.elseBtn.clicked.connect(lambda: self.enableElseOutputEdit(newLogicBuilder))
        newLogicBuilder.baseWidget.thenBtn.clicked.connect(self.forwardOpenSubMenuSignal)
        newLogicBuilder.baseWidget.elseBtn.clicked.connect(self.forwardOpenSubMenuSignal)

        # Check Bottom
        if self.map1Scene.sceneRect().height() - yPosition < 400:
            self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x(),
                                               self.map1Scene.sceneRect().y(),
                                               self.map1Scene.sceneRect().width(),
                                               self.map1Scene.sceneRect().height() + 250))

        # Check Left
        if self.map1Scene.sceneRect().x() - xPosition > -150:
            self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x() - 250,
                                               self.map1Scene.sceneRect().y(),
                                               self.map1Scene.sceneRect().width() + 250,
                                               self.map1Scene.sceneRect().height()))

        # Check Right
        if self.map1Scene.sceneRect().width() - (xPosition + 600) < 150:
            self.map1Scene.setSceneRect(QRectF(self.map1Scene.sceneRect().x(),
                                               self.map1Scene.sceneRect().y(),
                                               self.map1Scene.sceneRect().width() + 250,
                                               self.map1Scene.sceneRect().height()))

    def enableThenOutputEdit(self, recvObj=None, recvActiveSlide=None):
        if type(recvObj) is not designerOutputLabelWidget:
            if not self.outThenCapWait and self.outElseCapWait is False:
                self.outThenCapWait = True
                self.activeLogicBuilder = recvObj
                self.activeLogicBuilder.actionUnderProcess = "Then"
                self.activeLogicBuilder.baseWidget.thenBtn.setStyleSheet(
                    "border: 3px solid rgb(0, 178, 80);background-color: white;")
                QApplication.setOverrideCursor(Qt.PointingHandCursor)
        else:
            if self.outThenCapWait and self.logicActionAssigned:
                recvObj.enableEditMode()

                self.activeLogicBuilder.thenActionRef['itemName'] = recvObj.text()
                self.activeLogicBuilder.thenActionRef['itemID'] = recvObj
                self.activeLogicBuilder.thenActionRef['itemSlideNum'] = recvActiveSlide.slideLabel.text()
                self.activeLogicBuilder.thenActionRef['itemSlideID'] = recvActiveSlide

                self.activeLogicBuilder.baseWidget.thenBtn.setStyleSheet("")
                self.outThenCapWait = False
                self.logicActionAssigned = False
                QApplication.restoreOverrideCursor()

    def enableElseOutputEdit(self, recvObj=None, recvActiveSlide=None):
        if type(recvObj) is not designerOutputLabelWidget:
            if not self.outElseCapWait and self.outThenCapWait is False:
                self.outElseCapWait = True
                self.activeLogicBuilder = recvObj
                self.activeLogicBuilder.actionUnderProcess = "Else"
                self.activeLogicBuilder.baseWidget.elseBtn.setStyleSheet(
                    "border: 3px solid rgb(0, 178, 80);background-color: white;")
                QApplication.setOverrideCursor(Qt.PointingHandCursor)
        else:
            if self.outElseCapWait and self.logicActionAssigned:
                recvObj.enableEditMode()

                self.activeLogicBuilder.elseActionRef['itemName'] = recvObj.text()
                self.activeLogicBuilder.elseActionRef['itemID'] = recvObj
                self.activeLogicBuilder.elseActionRef['itemSlideNum'] = recvActiveSlide.slideLabel.text()
                self.activeLogicBuilder.elseActionRef['itemSlideID'] = recvActiveSlide

                self.activeLogicBuilder.baseWidget.elseBtn.setStyleSheet("")
                self.outElseCapWait = False
                self.logicActionAssigned = False
                QApplication.restoreOverrideCursor()

    def assignThenOutput(self, actionValue):
        if self.activeLogicBuilder is not None:
            if self.activeLogicBuilder.actionUnderProcess == "Then":
                self.activeLogicBuilder.thenActionVal = actionValue

                thenAction = str(self.activeLogicBuilder.thenAction)
                thenItemName = str(self.activeLogicBuilder.thenActionRef['itemName'])
                thenActionValue = str(self.activeLogicBuilder.thenActionVal)

                self.activeLogicBuilder.baseWidget.thenBtn.setText(
                    thenAction + '\n' + thenItemName + '=' + '\n' + thenActionValue)

                self.activeLogicBuilder.actionUnderProcess = None
                self.activeLogicBuilder = None

    def assignElseOutput(self, actionValue):
        if self.activeLogicBuilder is not None:
            if self.activeLogicBuilder.actionUnderProcess == "Else":
                self.activeLogicBuilder.elseActionVal = actionValue

                elseAction = str(self.activeLogicBuilder.elseAction)
                elseItemName = str(self.activeLogicBuilder.elseActionRef['itemName'])
                elseActionValue = str(self.activeLogicBuilder.elseActionVal)

                self.activeLogicBuilder.baseWidget.elseBtn.setText(
                    elseAction + '\n' + elseItemName + '=' + '\n' + elseActionValue)

                self.activeLogicBuilder.actionUnderProcess = None
                self.activeLogicBuilder = None

    def cancelOutputCapture(self):
        if self.outThenCapWait:
            self.activeLogicBuilder.baseWidget.thenBtn.setStyleSheet("")
            self.outThenCapWait = False
            self.activeLogicBuilder.actionUnderProcess = None
            self.activeLogicBuilder = None
            QApplication.restoreOverrideCursor()

        if self.outElseCapWait:
            self.activeLogicBuilder.baseWidget.elseBtn.setStyleSheet("")
            self.outElseCapWait = False
            self.activeLogicBuilder.actionUnderProcess = None
            self.activeLogicBuilder = None
            QApplication.restoreOverrideCursor()

    # ############################ Logic Builder Methods End ######################################
    def forwardStartOnSignal(self):
        self.startSlideCrated.emit()

    def forwardDefineCriteriaSignal(self, refLogicBuilder):
        self.defineCriteria.emit(refLogicBuilder)

    def forwardOpenSubMenuSignal(self):
        self.openSubMenu.emit()

    # Requires Changes!
    def generateLine(self, prevItem, newItem):

        if len(prevItem.controls) > 1:
            if type(prevItem) is splitterWidget:
                for idx, PH in enumerate(prevItem.placeholdersList):
                    if PH.purpose == "Close":
                        pass
                    else:
                        newConn = Connection(prevItem.controls[idx + 1], prevItem.controls[idx + 1].scenePos())
                        self.map1Scene.addItem(newConn)
                        newConn.setEnd(newItem.controls[0])
                        prevItem.controls[idx + 1].addLine(newConn)
                        newItem.controls[0].addLine(newConn)
                        break
            else:
                newConn = Connection(prevItem.controls[1], prevItem.controls[1].scenePos())
                self.map1Scene.addItem(newConn)
                newConn.setEnd(newItem.controls[0])
                prevItem.controls[1].addLine(newConn)
                newItem.controls[0].addLine(newConn)
        else:
            newConn = Connection(prevItem.controls[0], prevItem.controls[0].scenePos())
            self.map1Scene.addItem(newConn)
            newConn.setEnd(newItem.controls[0])
            prevItem.controls[0].addLine(newConn)
            newItem.controls[0].addLine(newConn)

    def resetAction(self, removedItem):

        removedItem[1].linkedSlide = None
        removedItem[1].linkedBtn = None
        removedItem[1].infoLinkedBtn.setText("No Button")
        removedItem[1].infoLinkedSlide.setText("No Slide")
        removedItem[1].windowView.slidePreview.setText("No Selected Window")
        removedItem[1].windowView.slidePreview.setIcon(QIcon())
        removedItem[1].windowView.slideLabel.setText("-")

        if removedItem[0] == "MouseAction":
            # removedItem[1].plBtn.setIcon(QIcon(removedItem[1].displayImage))

            # remove button build instructions
            try:
                if removedItem[2][2][removedItem[2][1]][removedItem[2][0]]['actionStartNode'] is not None:
                    removedItem[2][2][removedItem[2][1]][removedItem[2][0]]['actionStartNode'] = None
            except:
                pass

    def restoreAction(self, returnedItem):
        if returnedItem[0] == "Open":
            returnedItem[1].linkedSlide = returnedItem[2]
            returnedItem[1].windowView.slidePreview.setText("")
            returnedItem[1].windowView.slidePreview.setIcon(returnedItem[1].linkedSlide.slidePreview.icon())
            returnedItem[1].windowView.slideLabel.setText(returnedItem[1].linkedSlide.slideLabel.text())

        if returnedItem[0] == "Close":
            returnedItem[1].linkedSlide = returnedItem[2]
            returnedItem[1].windowView.slidePreview.setText("")
            returnedItem[1].windowView.slidePreview.setIcon(returnedItem[1].linkedSlide.slidePreview.icon())
            returnedItem[1].windowView.slideLabel.setText(returnedItem[1].linkedSlide.slideLabel.text())

        if returnedItem[0] == "MouseAction":
            returnedItem[1].linkedBtn = returnedItem[2][0]
            returnedItem[1].linkedSlide = returnedItem[2][1]
            returnedItem[1].infoLinkedBtn.setText("Button: " + returnedItem[2][0].text())
            returnedItem[1].infoLinkedSlide.setText("Slide: " + returnedItem[2][1].slideLabel.text())

            # Update button build instructions
            if returnedItem[2][2][returnedItem[2][1]][returnedItem[2][0]]['actionStartNode'] is None:
                returnedItem[2][2][returnedItem[2][1]][returnedItem[2][0]]['actionStartNode'] = [self.commandWaitBtnID]
            else:
                returnedItem[2][2][returnedItem[2][1]][returnedItem[2][0]]['actionStartNode'].append(
                    self.commandWaitBtnID)

    def undoItem(self):
        global UNDO_TRACKER
        global REDO_TRACKER
        global imgList
        global TOGGLE_FLAG

        if UNDO_TRACKER > 0:
            removedItem = mainStackList.pop(-1)
            removedStackList.append(removedItem)

            # Check if removed Item is an action or an Item
            if type(removedItem) == list:
                self.resetAction(removedItem)
            else:
                removedItem.setVisible(False)

                if type(removedItem) == startSlideHolder:
                    self.startBtnItem.setPixmap(QPixmap.fromImage(imgList[0]))
                    self.setDefaultSelectButton()
                    TOGGLE_FLAG = 0

                for CP in removedItem.controls:
                    for line in CP.lines:
                        self.map1Scene.removeItem(line)
                        for items in mainStackList:
                            if type(items) == list:
                                pass
                            else:
                                for CP2 in items.controls:
                                    for mLine in CP2.lines:
                                        if line == mLine:
                                            CP2.lines.remove(line)

                removedItem.controls[0].lines.clear()

            UNDO_TRACKER -= 1
            REDO_TRACKER += 1

    def redoItem(self):
        global REDO_TRACKER
        global UNDO_TRACKER
        global TOGGLE_FLAG

        if REDO_TRACKER > 0:
            returnedItem = removedStackList.pop(-1)

            # Check if Redo Item in an action or an Item, perform action accordingly
            if type(returnedItem) == list:
                self.restoreAction(returnedItem)

                mainStackList.append(returnedItem)
                REDO_TRACKER -= 1
                UNDO_TRACKER += 1
            else:
                returnedItem.setVisible(True)

                if type(returnedItem) == splitterWidget:
                    for item in reversed(mainStackList):
                        if type(item) is not list:
                            self.generateLine(item, returnedItem)
                            break
                        else:
                            pass

                if type(returnedItem) == placeHolderWidget:
                    for item in reversed(mainStackList):
                        if type(item) is not list:
                            self.generateLine(item, returnedItem)
                            break
                        else:
                            pass

                if type(returnedItem) == logicBuilderWidget:
                    for item in reversed(mainStackList):
                        if type(item) is not list:
                            self.generateLine(item, returnedItem)
                            break
                        else:
                            pass

                if type(returnedItem) == startSlideHolder:
                    self.startBtnItem.setPixmap(QPixmap.fromImage(imgList[1]))
                    self.generateLine(mainStackList[0], returnedItem)
                    TOGGLE_FLAG = 1

                    mainStackList.insert(1, returnedItem)
                    REDO_TRACKER -= 1
                    UNDO_TRACKER += 1
                else:
                    mainStackList.append(returnedItem)
                    REDO_TRACKER -= 1
                    UNDO_TRACKER += 1


if __name__ == "__main__":
    app = QApplication([])
    window = mapAreaWidget()
    window.show()
    sys.exit(app.exec())
