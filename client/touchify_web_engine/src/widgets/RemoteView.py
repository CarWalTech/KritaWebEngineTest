from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src.client.ClientSocket import ClientSocket
from touchify_web_engine.src.messages.ImageResponse import ImageResponse
from touchify_web_engine.src.messages.reply.InputReply import *

class RemoteView(QWidget):
    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setAutoFillBackground(True)
        self.__image: QImage = None
        self.__socket: ClientSocket = None

    #region Common Functions

    def setClient(self, client: ClientSocket):
        self.__socket = client
        
    def setImage(self, img: QImage):
        self.__image = img
        self.setFixedSize(self.__image.size())
        self.update()

    #endregion

    #region Signals

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, ImageResponse):
            try:
                print('Setting image...') 
                self.setImage(msg.current_image)
            except Exception as ex: 
                print('Failed to set image: ', ex)
    
    #endregion

    #region Event Functions
    

    def mousePressEvent(self, a0: QMouseEvent):
        #if self.__socket: self.__socket.SendMessage(InputReply("mouse_press", a0))
        return super().mousePressEvent(a0)
    
    def mouseDoubleClickEvent(self, a0: QMouseEvent):
        #if self.__socket: self.__socket.SendMessage(InputReply("mouse_double_click", a0))
        return super().mouseDoubleClickEvent(a0)
    
    def mouseReleaseEvent(self, a0: QMouseEvent):
        #if self.__socket: self.__socket.SendMessage(InputReply("mouse_release", a0))
        return super().mouseReleaseEvent(a0)

    def mouseMoveEvent(self, a0: QMouseEvent):
        #if self.__socket: self.__socket.SendMessage(InputReply("mouse_move", a0))
        return super().mouseMoveEvent(a0)

    def paintEvent(self, a0):
        painter = QPainter(self)
        if not self.__image: return

        try:
            pixmap = QPixmap.fromImage(self.__image)
            painter.drawPixmap(self.rect(), pixmap)
        except Exception as ex:
            print("Failure drawing image: ", ex)
    
    #endregion
