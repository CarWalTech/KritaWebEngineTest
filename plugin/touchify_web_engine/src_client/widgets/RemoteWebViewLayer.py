from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse



class RemoteWebViewLayer(QObject):

    DEFAULT_REFRESH_RATE = 75
    MIN_REFRESH_RATE = 15
    MAX_REFRESH_RATE = 200

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.__image: QImage = None
        self.__socket: ClientSocket = None
        self.__refreshRate: int = RemoteWebViewLayer.DEFAULT_REFRESH_RATE

        self.timer = QTimer(parent)
        self.timer.timeout.connect(self.onTimerTick)
        self.timer.setInterval(int(1000 / self.getRefreshRate()))
        self.timer.start()

    #region Common Functions

    def getRefreshRate(self):
        return self.__refreshRate

    def setRefreshRate(self, rate: int):
        if rate <= RemoteWebViewLayer.MIN_REFRESH_RATE: rate = RemoteWebViewLayer.MIN_REFRESH_RATE
        if rate >= RemoteWebViewLayer.MAX_REFRESH_RATE: rate = RemoteWebViewLayer.MAX_REFRESH_RATE

        self.__refreshRate = rate
        self.timer.setInterval(int(1000 / self.__refreshRate))

    def setClient(self, client: ClientSocket):
        self.__socket = client
        
    def setImage(self, img: QImage):
        self.__image = img

    #endregion

    #region Signals

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, ImageResultResponse):
            try: self.setImage(msg.current_image)
            except Exception as ex: print('Failed to set image: ', ex)

    def onTimerTick(self):
        if self.__socket: self.__socket.sendMessage(ImageRequestResponse())
        self.paintEvent()
    
    #endregion

    #region Event Functions
    
    def keyPressEvent(self, a0: QKeyEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.KeyPress, a0))
        return super().keyPressEvent(a0)
    
    def keyReleaseEvent(self, a0: QKeyEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.KeyRelease, a0))
        return super().keyReleaseEvent(a0)

    def wheelEvent(self, a0: QWheelEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.ScrollWheel, a0))
        return super().wheelEvent(a0)
    
    def mousePressEvent(self, a0: QMouseEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.MousePress, a0))
        return super().mousePressEvent(a0)
    
    def mouseDoubleClickEvent(self, a0: QMouseEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseDoubleClick, a0))
        return super().mouseDoubleClickEvent(a0)
    
    def mouseReleaseEvent(self, a0: QMouseEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseRelease, a0))
        return super().mouseReleaseEvent(a0)

    def mouseMoveEvent(self, a0: QMouseEvent):
        if self.__socket: self.__socket.sendMessage(InputResponse.create(InputResponse.InputTypes.MouseMove, a0))
        return super().mouseMoveEvent(a0)
    
    def paintEvent(self):
        from krita import Krita, Node
        try:
            document = Krita.instance().activeDocument()
            if not document: return
            layer: Node = document.nodeByName("WEB_VIEW_LAYER")
            if not layer: return
            if not self.__image: return
            if not document.activeNode() == layer: return

            layer_x = 20
            layer_y = 20

            layer.setLocked(True)
            layer.setPixelData(bytearray(self.__image.bits().asarray(self.__image.byteCount())), layer_x, layer_y, self.__image.width(), self.__image.height())
            document.refreshProjection()
        except Exception as ex:
            print('fail: ', ex)
            pass
    
    #endregion
