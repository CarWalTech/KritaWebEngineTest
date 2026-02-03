from multiprocessing import managers
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource
from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

class ViewportViewSource(QWidget, metaclass=AbstractViewSource):

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)

        self.setAutoFillBackground(False)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.__manager: ViewManager = None
        self.__image: QImage = None

    #region Common Functions
        
    def setImage(self, img: QImage):
        self.setFixedSize(img.size())
        self.__image = img
        self.update()

    def getManager(self):
        return self.__manager
    
    def setManager(self, manager: ViewManager):
        self.__manager = manager

    #endregion

    #region Event Functions
    
    def keyPressEvent(self, a0: QKeyEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.KeyPress, a0))
        return super().keyPressEvent(a0)
    
    def keyReleaseEvent(self, a0: QKeyEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.KeyRelease, a0))
        return super().keyReleaseEvent(a0)

    def wheelEvent(self, a0: QWheelEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.ScrollWheel, a0))
        return super().wheelEvent(a0)
    
    def mousePressEvent(self, a0: QMouseEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.MousePress, a0))
        return super().mousePressEvent(a0)
    
    def mouseDoubleClickEvent(self, a0: QMouseEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseDoubleClick, a0))
        return super().mouseDoubleClickEvent(a0)
    
    def mouseReleaseEvent(self, a0: QMouseEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseRelease, a0))
        return super().mouseReleaseEvent(a0)

    def mouseMoveEvent(self, a0: QMouseEvent):
        if self.__manager: self.__manager.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseMove, a0))
        return super().mouseMoveEvent(a0)

    def paintEvent(self, a0):
        painter = QPainter(self)
        if not self.__image: return

        try:
            pixmap = QPixmap.fromImage(self.__image)
            #pixmap.setMask(pixmap.createMaskFromColor(Qt.GlobalColor.white, Qt.MaskMode.MaskInColor))
            painter.drawPixmap(self.rect(), pixmap)
        except Exception as ex:
            print("Failure drawing image: ", ex)
    
    #endregion
