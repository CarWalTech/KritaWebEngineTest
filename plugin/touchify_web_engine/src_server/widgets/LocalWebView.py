from pathlib import Path
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

import os
import sys

from touchify_web_engine.src_server.server.ServerManager import ServerManager
from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

class LocalWebView(QMainWindow):
    def __init__(self, *args, **kwargs):
        super(LocalWebView, self).__init__(*args, **kwargs)

        self.viewport = QScrollArea(self)

        self.tabs = QWebEngineView()
        self.tabs.setUrl(QUrl('https://app.justsketch.me/'))
        self.viewport.setWidget(self.tabs)
        self.setCentralWidget(self.viewport)
        self.show()

        self.server = ServerManager(self)
        self.server.start()

    def onServerMessageRecieved(self, msg: AbstractResponse):
        if isinstance(msg, InputResponse):
            self.onServerInput(msg)
        elif isinstance(msg, ImageRequestResponse):
            self.server.onServerImageUpdate()
        elif isinstance(msg, ResizeResponse):
            self.onServerResize(msg)
    
    def onServerResize(self, msg: ResizeResponse):
        newSize = QSize(msg.width, msg.height)
        if self.size() != newSize:
            self.resize(QSize(msg.width, msg.height))


    def onServerInput(self, msg: InputResponse):
        focus = self.tabs.focusWidget()
        if not focus: return

        event = msg.getEvent()
        if event: qApp.sendEvent(focus, event)
            
    
    def paintEvent(self, a0):
        super().paintEvent(a0)
            
    def closeEvent(self, a0):
        self.server.close()
        return super().closeEvent(a0)