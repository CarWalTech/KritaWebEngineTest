from enum import Enum
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource

from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

class ViewManager(QObject):

    class InteractionModes(int):
        Interact=1
        Move=2
        Resize=3

    DEFAULT_REFRESH_RATE = 75
    MIN_REFRESH_RATE = 15
    MAX_REFRESH_RATE = 200

    DEFAULT_VIEW_WIDTH = 1280
    MIN_VIEW_WIDTH = 10
    MAX_VIEW_WIDTH = 4096

    DEFAULT_VIEW_HEIGHT = 720
    MIN_VIEW_HEIGHT= 10
    MAX_VIEW_HEIGHT = 4096

    DEFAULT_INTERACTION_MODE = InteractionModes.Interact

    timerTicked = pyqtSignal()
    settingsRefreshRequested = pyqtSignal()

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)

        self.__source: AbstractViewSource = None
        self.__alt_source: AbstractViewSource = None
        self.__refreshRate: int = ViewManager.DEFAULT_REFRESH_RATE
        self.__x: int = 0
        self.__y: int = 0
        self.__width: int = ViewManager.DEFAULT_VIEW_WIDTH
        self.__height: int = ViewManager.DEFAULT_VIEW_HEIGHT
        self.__interact_mode: int = ViewManager.DEFAULT_INTERACTION_MODE
        self.__needs_update: bool = False
        self.__settings_refresh: bool = False

        self.__socket = ClientSocket()
        self.__socket.signals.finished.connect(self.onServerStopped)
        self.__socket.signals.connected.connect(self.onServerConnected)
        self.__socket.signals.error.connect(self.onServerError)
        self.__socket.signals.msgReceived.connect(self.onServerMessageRecieved)
        self.__socket.signals.refresh.connect(self.onServerRefresh)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.onTimerTick)
        self.timer.setInterval(int(1000 / self.getRefreshRate()))
        self.timer.start()

    #region Common Functions

    def connect(self):
        self.__socket.run()
        self.update()

    def shutdown(self):
        self.__socket.kill()

    def update(self):
        self.__needs_update = True
        self.settingsRefreshRequested.emit()

    def pos(self):
        return QPoint(self.__x, self.__y)

    def move(self, pos: QPoint):
        self.__x = pos.x()
        self.__y = pos.y()
        self.update()

    def geometry(self):
        return QRect(self.__x, self.__y, self.__width, self.__height)
    
    def setGeometry(self, geo: QRect):
        self.__x = geo.x()
        self.__y = geo.y()
        self.__width = geo.width()
        self.__height = geo.height()
        self.update()

    def size(self):
        return QSize(self.__width, self.__height)

    def rect(self):
        return QRect(self.__x, self.__y, self.__width, self.__height)
    
    def maximumHeight(self):
        return ViewManager.MAX_VIEW_HEIGHT

    def maximumWidth(self):
        return ViewManager.MAX_VIEW_WIDTH
    
    def minimumHeight(self):
        return ViewManager.MIN_VIEW_HEIGHT

    def minimumWidth(self):
        return ViewManager.MIN_VIEW_WIDTH

    def openViewport(self):
        from touchify_web_engine.src_client.sources.ViewportViewSource import ViewportViewSource
        web_view: ViewportViewSource = ViewportViewSource()
        web_view.setManager(self)
        self.setSecondarySource(web_view)
        web_view.show()


    def getWidth(self):
        return self.__width

    def setWidth(self, w: int):
        self.__width = w
        self.update()

    def getHeight(self):
        return self.__height

    def setHeight(self, h: int):
        self.__height = h
        self.update()

    def getX(self):
        return self.__x

    def setX(self, i: int):
        self.__x = i
        self.update()
    
    def getY(self):
        return self.__y
    
    def setY(self, i: int):
        self.__y = i
        self.update()

    def getRefreshRate(self):
        return self.__refreshRate

    def setRefreshRate(self, rate: int):
        if rate <= ViewManager.MIN_REFRESH_RATE: rate = ViewManager.MIN_REFRESH_RATE
        if rate >= ViewManager.MAX_REFRESH_RATE: rate = ViewManager.MAX_REFRESH_RATE

        self.__refreshRate = rate
        self.timer.setInterval(int(1000 / self.__refreshRate))
    
    def getInteractionMode(self):
        return self.__interact_mode
    
    def setInteractionMode(self, mode: int):
        self.__interact_mode = mode

    def setSource(self, source: AbstractViewSource):
        self.__source = source

    def setSecondarySource(self, source: AbstractViewSource):
        self.__alt_source = source

    def sendMessage(self, resp: AbstractResponse):
        if self.__socket: self.__socket.sendMessage(resp)


    #endregion

    #region Signals

    def onServerError(self, msg):
        pass

    def onServerStopped(self, result):
        pass

    def onServerConnected(self, connected, info):
        pass

    def onServerRefresh(self):
        pass

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, ImageResultResponse):
            try:
                if self.__source: self.__source.setImage(msg.current_image)
                if self.__alt_source: self.__alt_source.setImage(msg.current_image)
            except Exception as ex: 
                print('Failed to set image: ', ex)

    def onTimerTick(self):
        if self.__needs_update:
            self.__socket.sendMessage(ResizeResponse(self.__width, self.__height))
            self.__needs_update = False
        else:
            if self.__socket: self.__socket.sendMessage(ImageRequestResponse())
            self.timerTicked.emit()
    
    #endregion
