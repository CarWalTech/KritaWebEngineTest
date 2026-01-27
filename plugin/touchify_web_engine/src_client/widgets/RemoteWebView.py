from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

class RemoteWebView(QWidget):

    DEFAULT_REFRESH_RATE = 75
    MIN_REFRESH_RATE = 15
    MAX_REFRESH_RATE = 200

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setAutoFillBackground(False)
        self.__image: QImage = None
        self.__socket: ClientSocket = None
        self.__refreshRate: int = RemoteWebView.DEFAULT_REFRESH_RATE
        self.setMouseTracking(True)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.onTimerTick)
        self.timer.setInterval(int(1000 / self.getRefreshRate()))
        self.timer.start()

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    #region Common Functions

    def getRefreshRate(self):
        return self.__refreshRate

    def setRefreshRate(self, rate: int):
        if rate <= RemoteWebView.MIN_REFRESH_RATE: rate = RemoteWebView.MIN_REFRESH_RATE
        if rate >= RemoteWebView.MAX_REFRESH_RATE: rate = RemoteWebView.MAX_REFRESH_RATE

        self.__refreshRate = rate
        self.timer.setInterval(int(1000 / self.__refreshRate))

    def setClient(self, client: ClientSocket):
        self.__socket = client
        
    def setImage(self, img: QImage):
        self.__image = img
        self.update()

    #endregion

    #region Signals

    #def resizeEvent(self, a0):
        #if self.__socket: self.__socket.sendMessage(ResizeResponse(a0.size().width(), a0.size().height()))
        #return super().resizeEvent(a0)

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, ImageResultResponse):
            try:
                self.setFixedSize(msg.current_image.size())
                self.setImage(msg.current_image)
            except Exception as ex: 
                print('Failed to set image: ', ex)

    def onTimerTick(self):
        if self.__socket: self.__socket.sendMessage(ImageRequestResponse())
    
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
