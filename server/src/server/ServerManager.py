from pathlib import Path
from typing import TYPE_CHECKING
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

import os
import sys

from src.messages.ImageResponse import ImageResponse
from src.server.ServerSocket import ServerSocket

if TYPE_CHECKING:
    from widgets.WebViewWindow import WebViewWindow

class ServerManager(QObject):

    def __init__(self, parent: "WebViewWindow" = None):
        super().__init__(parent)
        self.source = parent

        self.server = ServerSocket()
        self.sending_image = False

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.onTimerTick)
        self.timer.setInterval(500)
        self.timer.start()

    def start(self):
        self.server.run()

    def close(self):
        self.server.kill()

    def onTimerTick(self):
        if not self.server.running: return
        if self.sending_image: return

        self.sending_image = True
        img = self.getImage(self.source.tabs)
        if img:
            msg = ImageResponse(img)
            self.server.SendMessage(msg)
        self.sending_image = False
        
    def getImage(self, tab: QWebEngineView):
        if not tab: return
        imageVar = QImage(tab.size(), QImage.Format.Format_ARGB32)
        painter = QPainter(imageVar)
        tab.render(painter)
        painter.end()
        return imageVar
