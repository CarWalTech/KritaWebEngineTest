from pathlib import Path
from typing import TYPE_CHECKING
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

import os
import sys

from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_server.server.ServerSocket import ServerSocket

if TYPE_CHECKING:
    from touchify_web_engine.src_server.widgets.LocalWebView import LocalWebView

class ServerManager(QObject):

    def __init__(self, parent: "LocalWebView" = None):
        super().__init__(parent)
        self.source = parent

        self.server = ServerSocket()
        self.server.signals.finished.connect(self.onServerStopped)
        self.server.signals.connected.connect(self.onServerConnected)
        self.server.signals.error.connect(self.onServerError)
        self.server.signals.msgReceived.connect(self.onServerMessageRecieved)
        self.server.signals.refresh.connect(self.onServerRefresh)
        self.sending_image = False
    
    def start(self):
        self.server.run()

    def close(self):
        self.server.kill()
        
    #region Signals

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, AbstractResponse):
            self.source.onServerMessageRecieved(msg)

    def onServerImageUpdate(self):
        if not self.server.running: return
        if self.sending_image: return
        self.sending_image = True
        msg = ImageResultResponse()
        if msg.prepare(self.source.tabs): self.server.sendMessage(msg)
        self.sending_image = False

    def onServerError(self, msg):
        pass

    def onServerStopped(self, result):
        pass

    def onServerConnected(self, connected, info):
        pass

    def onServerRefresh(self):
        pass
        
    def onTimerTick(self):
        pass
        #self.onServerImageUpdate()



    #endregion


