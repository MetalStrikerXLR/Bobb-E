from PyQt5 import uic
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
import sys
import os
from pathlib import Path

# Global Variables
p = Path(__file__).parents[0]


class designStackManager:

    def __init__(self, windowBp):
        self.removedStackList = []
        self.mainStackList = []
        self.windowBp = windowBp
        self.UNDO_TRACKER = 0
        self.REDO_TRACKER = 0

    def undoItem(self):

        if self.UNDO_TRACKER > 0:
            removedItem = self.mainStackList.pop(-1)

            removedItem.setVisible(False)
            for windowToChange in self.windowBp:
                if removedItem in self.windowBp[windowToChange]:
                    self.windowBp[windowToChange][removedItem]['visible'] = False

            if type(removedItem) == designerButtonWidget:
                for windowToChange in self.windowBp:
                    if removedItem in self.windowBp[windowToChange]:
                        element = self.windowBp[windowToChange][removedItem]['actionStartNode']
                        if element is not None:
                            element[0].linkedSlide = None
                            element[0].linkedBtn = None
                            element[0].infoLinkedBtn.setText("No Button")
                            element[0].infoLinkedSlide.setText("No Slide")

            self.removedStackList.append(removedItem)

            self.UNDO_TRACKER -= 1
            self.REDO_TRACKER += 1

    def redoItem(self):

        if self.REDO_TRACKER > 0:
            returnedItem = self.removedStackList.pop(-1)

            returnedItem.setVisible(True)
            for windowToChange in self.windowBp:
                if returnedItem in self.windowBp[windowToChange]:
                    self.windowBp[windowToChange][returnedItem]['visible'] = True

            self.mainStackList.append(returnedItem)
            self.REDO_TRACKER -= 1
            self.UNDO_TRACKER += 1

    def addToStack(self, item):
        self.mainStackList.append(item)
        self.UNDO_TRACKER += 1

    def purgeRemovedItems(self):
        self.REDO_TRACKER -= len(self.removedStackList)
        self.removedStackList.clear()


class windowDesignWidget(QWidget):

    # All initialization parameters go here
    def __init__(self, windowBp):
        super(windowDesignWidget, self).__init__()

        # Load Designed File (template.ui)
        UI_file = os.path.join(Path(__file__).resolve().parent, f"UI\\windowDesign.ui")
        uic.loadUi(UI_file, self)

        self.defaultStackManager = designStackManager(windowBp)

        # Set MDI Area background color
        self.designAreaMDI1.setBackground(QBrush(QColor(220, 225, 244)))


class designerQMdiSubWin(QMdiSubWindow):
    MdiSubWin_hidden = pyqtSignal()
    MdiSubWin_closed = pyqtSignal()
    MdiSubWin_resized = pyqtSignal()
    MdiSubWin_visible = pyqtSignal()
    MdiSubWin_clicked = pyqtSignal()

    def __init__(self, parent, windowBp):
        super(designerQMdiSubWin, self).__init__(parent)
        self.windowBP = windowBp
        self.parent = parent
        self.cursorList = [Qt.SizeVerCursor, Qt.SizeHorCursor, Qt.SizeBDiagCursor, Qt.SizeFDiagCursor]
        self.dragStarted = False

    def closeEvent(self, e):
        self.hide()
        for windowToChange in self.windowBP:
            if self in self.windowBP[windowToChange]:
                self.windowBP[windowToChange][self]['visible'] = False

        self.MdiSubWin_closed.emit()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            if self.cursor().shape() in self.cursorList:
                self.dragStarted = True

        self.MdiSubWin_clicked.emit()

        super(designerQMdiSubWin, self).mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        if self.dragStarted:
            self.dragStarted = False
            self.MdiSubWin_resized.emit()

        super(designerQMdiSubWin, self).mouseReleaseEvent(e)

    def hideEvent(self, e):
        self.MdiSubWin_hidden.emit()

    def showEvent(self, e):
        self.MdiSubWin_visible.emit()


class designerButtonWidget(QToolButton):
    Button_placed = pyqtSignal()
    Button_hidden = pyqtSignal()
    Button_visible = pyqtSignal()

    def __init__(self, parent):
        super(designerButtonWidget, self).__init__(parent)
        self.id = None
        self.press_control = 0
        self.dragStarted = False
        self.parent = parent
        self.value = 0

    def hideEvent(self, e):
        self.Button_hidden.emit()

    def showEvent(self, e):
        self.Button_visible.emit()

    def accept(self, dialogBox, newName):
        self.setText(newName)
        dialogBox.close()

    def reject(self, dialogBox):
        dialogBox.close()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.dragStarted = True
            self.clickedPos = e.pos()
            self.btnPos = self.pos()

        if e.button() == Qt.RightButton:
            dialogBox = QDialog()
            verticalLayout = QVBoxLayout()
            renameField = QLineEdit()
            label = QLabel()

            label.setText("Rename to:")
            dialogBoxBtns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
            dialogBoxBtns.accepted.connect(lambda: self.accept(dialogBox, renameField.text()))
            dialogBoxBtns.rejected.connect(lambda: self.reject(dialogBox))

            verticalLayout.addWidget(label)
            verticalLayout.addWidget(renameField)
            verticalLayout.addWidget(dialogBoxBtns)
            dialogBox.setLayout(verticalLayout)

            dialogBox.exec()

        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.cursor().shape() == Qt.ArrowCursor:
            if self.dragStarted:
                self.last_pos = e.pos() - self.clickedPos
                self.btnPos += self.last_pos
                self.move(self.btnPos)

        super(designerButtonWidget, self).mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.dragStarted = False
        self.Button_placed.emit()

        super().mouseReleaseEvent(e)

    def eventFilter(self, obj, e):

        # hoverMoveEvent
        if e.type() == 129:
            if self.press_control == 0:
                self.pos_control(e)  # cursor position control for cursor shape setup

        # mousePressEvent
        if e.type() == 2:
            self.press_control = 1
            self.origin = self.mapToGlobal(e.pos())
            self.ori_geo = self.geometry()

        # mouseReleaseEvent
        if e.type() == 3:
            self.press_control = 0
            self.pos_control(e)

        # mouseMoveEvent
        if e.type() == 5:
            if self.press_control == 1:
                try:
                    if self.cursor().shape() != Qt.ArrowCursor:
                        self.resizing(self.origin, e, self.ori_geo, self.value)
                except Exception as exp:
                    print('Exception: ', exp, '(this exception can be ignored)')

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
        if value == 1:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first -= last.y()
            Y = geo.y()
            Y += last.y()

            if first > self.minimumHeight():
                self.setGeometry(geo.x(), Y, geo.width(), first)

                # bottom_resize
        if value == 2:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first += last.y()
            self.resize(geo.width(), first)

        # right_resize
        if value == 3:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first += last.x()
            self.resize(first, geo.height())

        # left_resize
        if value == 4:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first -= last.x()
            X = geo.x()
            X += last.x()

            if first > self.minimumWidth():
                self.setGeometry(X, geo.y(), first, geo.height())

        # top_right_resize
        if value == 5:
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
        if value == 6:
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
        if value == 7:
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
        if value == 8:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_width += last.x()
            first_height += last.y()

            self.setGeometry(geo.x(), geo.y(), first_width, first_height)


class designerLineEditWidget(QLineEdit):
    LineEdit_placed = pyqtSignal()
    LineEdit_hidden = pyqtSignal()
    LineEdit_visible = pyqtSignal()
    LineEdit_clicked = pyqtSignal()

    def __init__(self, parent):
        super(designerLineEditWidget, self).__init__(parent)
        self.id = None
        self.press_control = 0
        self.dragStarted = False
        self.parent = parent
        self._baseHeight = self.sizeHint().height()
        self.value = 0
        self.setPlaceholderText("SingleEntry")

    def hideEvent(self, e):
        self.LineEdit_hidden.emit()

    def showEvent(self, e):
        self.LineEdit_visible.emit()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clickedPos = e.pos()
            self.btnPos = self.pos()
            self.dragStarted = True
            self.LineEdit_clicked.emit()

        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.cursor().shape() == Qt.ArrowCursor:
            if self.dragStarted:
                self.last_pos = e.pos() - self.clickedPos
                self.btnPos += self.last_pos
                self.move(self.btnPos)

        super(designerLineEditWidget, self).mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.dragStarted = False
        self.LineEdit_placed.emit()

        super().mouseReleaseEvent(e)

    def eventFilter(self, obj, e):

        # hoverMoveEvent
        if e.type() == 129:
            if self.press_control == 0:
                self.pos_control(e)  # cursor position control for cursor shape setup

        # mousePressEvent
        if e.type() == 2:
            self.press_control = 1
            self.origin = self.mapToGlobal(e.pos())
            self.ori_geo = self.geometry()

        # mouseReleaseEvent
        if e.type() == 3:
            self.press_control = 0
            self.pos_control(e)

        # mouseMoveEvent
        if e.type() == 5:
            if self.press_control == 1:
                try:
                    if self.cursor().shape() != Qt.ArrowCursor:
                        self.resizing(self.origin, e, self.ori_geo, self.value)
                except Exception as exp:
                    print('Exception: ', exp, '(this exception can be ignored)')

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
        if value == 1:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first -= last.y()
            Y = geo.y()
            Y += last.y()

            if first > self.minimumHeight():
                self.setGeometry(geo.x(), Y, geo.width(), first)

                # bottom_resize
        if value == 2:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.height()
            first += last.y()
            self.resize(geo.width(), first)

        # right_resize
        if value == 3:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first += last.x()
            self.resize(first, geo.height())

        # left_resize
        if value == 4:
            last = self.mapToGlobal(e.pos()) - ori
            first = geo.width()
            first -= last.x()
            X = geo.x()
            X += last.x()

            if first > self.minimumWidth():
                self.setGeometry(X, geo.y(), first, geo.height())

        # top_right_resize
        if value == 5:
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
        if value == 6:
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
        if value == 7:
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
        if value == 8:
            last = self.mapToGlobal(e.pos()) - ori
            first_width = geo.width()
            first_height = geo.height()
            first_width += last.x()
            first_height += last.y()

            self.setGeometry(geo.x(), geo.y(), first_width, first_height)


class designerLabelWidget(QLabel):
    Label_placed = pyqtSignal()
    Label_moved = pyqtSignal()
    Label_hidden = pyqtSignal()
    Label_visible = pyqtSignal()

    def __init__(self, parent):
        super(designerLabelWidget, self).__init__(parent)
        self.id = None
        self.press_control = 0
        self.dragStarted = False
        self.hasBeenDragged = False
        self.editMode = False
        self.parent = parent
        self.adjacentLinkedWith = None
        self.linkedWith = None
        self.LinkedWidgets = []
        self.attachDistanceX = 0
        self.attachDistanceY = 0
        self.attachAdjFactorX = 6
        self.attachAdjFactorY = 0
        self.setStyleSheet("border :1px solid transparent; border-style: solid;")
        self.setAttribute(Qt.WA_Hover, True)

        self.textEditor = QLineEdit(parent)
        self.textEditor.setVisible(False)
        self.textEditor.returnPressed.connect(self.changeLabelText)

    def hideEvent(self, e):
        self.Label_hidden.emit()

    def showEvent(self, e):
        self.Label_visible.emit()

    def setDefaultSS(self):
        self.setStyleSheet("border :1px solid transparent; border-style: solid;")

    def sortLinkWidgetList(self):
        temp = []
        for widget in self.LinkedWidgets:
            if type(widget) == designerLabelWidget:
                temp.append(widget)

        for item in temp:
            self.LinkedWidgets.remove(item)

        self.LinkedWidgets.extend(temp)

    def linkWidget(self, widget):
        self.LinkedWidgets.append(widget)
        self.sortLinkWidgetList()

        self.attachDistanceX = self.x() + self.width() - self.attachAdjFactorX
        self.attachDistanceY = self.y() + self.attachAdjFactorY
        for widget in self.LinkedWidgets:
            widget.move(self.attachDistanceX, self.attachDistanceY)
            self.attachDistanceX += widget.width() - self.attachAdjFactorX

    def delinkWidget(self, widget):
        self.LinkedWidgets.remove(widget)

        self.attachDistanceX = self.x() + self.width() - self.attachAdjFactorX
        self.attachDistanceY = self.y() + self.attachAdjFactorY
        for widget in self.LinkedWidgets:
            widget.move(self.attachDistanceX, self.attachDistanceY)
            self.attachDistanceX += widget.width() - self.attachAdjFactorX

    def enterEvent(self, *args, **kwargs):
        self.setStyleSheet("border :1px solid red; border-style: dashed;")
        self.adjustSize()

    def leaveEvent(self, *args, **kwargs):
        self.setDefaultSS()
        self.adjustSize()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clickedPos = e.pos()
            self.btnPos = self.pos()
            self.dragStarted = True

        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.cursor().shape() == Qt.ArrowCursor:
            if self.dragStarted:
                self.hasBeenDragged = True
                self.last_pos = e.pos() - self.clickedPos
                self.btnPos += self.last_pos
                self.move(self.btnPos)

                self.setDefaultSS()
                self.Label_moved.emit()

        super(designerLabelWidget, self).mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.dragStarted = False
        if self.hasBeenDragged:
            self.hasBeenDragged = False
            self.Label_placed.emit()

        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self, e):
        self.editMode = True
        self.textEditor.setText(self.text())
        self.textEditor.setGeometry(self.geometry())
        self.textEditor.setStyleSheet("border :1px solid red; border-style: dashed;")

        self.textEditor.setVisible(True)
        self.setVisible(False)
        self.textEditor.setFocus()
        self.textEditor.selectAll()

        super().mouseDoubleClickEvent(e)

    def moveEvent(self, e):
        self.attachDistanceX = self.x() + self.width() - self.attachAdjFactorX
        self.attachDistanceY = self.y() + self.attachAdjFactorY
        for widget in self.LinkedWidgets:
            widget.move(self.attachDistanceX, self.attachDistanceY)
            self.attachDistanceX += widget.width() - self.attachAdjFactorX
        super(designerLabelWidget, self).moveEvent(e)

    def changeLabelText(self):
        if self.editMode is True:
            self.editMode = False
            self.setText(self.textEditor.text())
            self.adjustSize()
            self.textEditor.setVisible(False)
            self.setVisible(True)

            self.attachDistanceX = self.x() + self.width() - self.attachAdjFactorX
            self.attachDistanceY = self.y() + self.attachAdjFactorY

            for widget in self.LinkedWidgets:
                widget.move(self.attachDistanceX, self.attachDistanceY)
                self.attachDistanceX += widget.width() - self.attachAdjFactorX


class designerOutputLabelWidget(QLabel):
    OutputLabel_clicked = pyqtSignal()
    OutputLabel_placed = pyqtSignal()
    OutputLabel_moved = pyqtSignal()
    OutputLabel_hidden = pyqtSignal()
    OutputLabel_visible = pyqtSignal()
    OutputLabel_logicDefined = pyqtSignal(str)

    def __init__(self, parent):
        super(designerOutputLabelWidget, self).__init__(parent)
        self.id = None
        self.press_control = 0
        self.dragStarted = False
        self.hasBeenDragged = False
        self.linkedWith = None
        self.parent = parent
        self.editMode = False
        self.setStyleSheet("border :1px solid transparent; border-style: solid;")

        self.textEditor = QLineEdit(parent)
        self.textEditor.setVisible(False)
        self.textEditor.returnPressed.connect(self.defineLogicOutput)

    def hideEvent(self, e):
        self.OutputLabel_hidden.emit()

    def showEvent(self, e):
        self.OutputLabel_visible.emit()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clickedPos = e.pos()
            self.btnPos = self.pos()
            self.dragStarted = True
            self.OutputLabel_clicked.emit()
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.cursor().shape() == Qt.ArrowCursor:
            if self.dragStarted:
                self.hasBeenDragged = True
                self.last_pos = e.pos() - self.clickedPos
                self.btnPos += self.last_pos
                self.move(self.btnPos)
                self.OutputLabel_moved.emit()

        super(designerOutputLabelWidget, self).mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.dragStarted = False

        if self.hasBeenDragged:
            self.hasBeenDragged = False
            self.OutputLabel_placed.emit()

        super().mouseReleaseEvent(e)

    def enableEditMode(self):
        self.editMode = True
        self.textEditor.setText("")
        self.textEditor.setGeometry(self.geometry())
        self.textEditor.setStyleSheet("border :1px solid red; border-style: dashed;")

        self.textEditor.setVisible(True)
        self.setVisible(False)
        self.textEditor.setFocus()
        self.textEditor.selectAll()

    def defineLogicOutput(self):
        if self.editMode is True:
            self.textEditor.setVisible(False)
            self.setVisible(True)
            self.editMode = False

            self.OutputLabel_logicDefined.emit(self.textEditor.text())


# Main Code Start
if __name__ == "__main__":
    appli = QApplication([])
    window = windowDesignWidget()
    window.show()
    sys.exit(appli.exec())
