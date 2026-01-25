from pathlib import Path
from typing import TYPE_CHECKING
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

import os
import sys

from src.messages.ImageMessage import ImageMessage
from src.runnables.Server import Server

if TYPE_CHECKING:
    from src.MainWindow import MainWindow

class MainCode(QObject):

    def __init__(self, parent: "MainWindow" = None):
        super().__init__(parent)
        self.source = parent

        self.server = Server()
        self.sending_image = False

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.onTimerTick)
        self.timer.setInterval(5000)
        self.timer.start()

    def start_server(self):
        self.server.run()

    def close_server(self):
        self.server.kill()

    def onTimerTick(self):
        if not self.server.running: return
        if self.sending_image: return

        self.sending_image = True
        img = self.getImage(self.source.tabs.widget(0))
        if img:
            msg = ImageMessage(img)
            self.server.SendMessage(msg)
        self.sending_image = False
        
    def getImage(self, tab: QWebEngineView):
        if not tab: return
        imageVar = QImage(tab.size(), QImage.Format.Format_ARGB32)
        painter = QPainter(imageVar)
        tab.render(painter)
        painter.end()
        imageVar.save("/home/carjem/Source/Krita/touchify-web-engine-server/test_server.png")
        return imageVar
