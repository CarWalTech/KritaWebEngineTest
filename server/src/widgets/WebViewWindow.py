from pathlib import Path
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtWebEngineWidgets import *
from PyQt5.QtPrintSupport import *

import os
import sys

from src.server.ServerManager import ServerManager

class WebViewWindow(QMainWindow):
    def __init__(self, *args, **kwargs):
        super(WebViewWindow, self).__init__(*args, **kwargs)

        self.tabs = QWebEngineView()
        self.tabs.setUrl(QUrl('https://app.justsketch.me/'))
        self.setCentralWidget(self.tabs)
        self.show()

        self.server = ServerManager(self)
        self.server.start()
    
    def paintEvent(self, a0):
        super().paintEvent(a0)
            
    def closeEvent(self, a0):
        self.server.close()
        return super().closeEvent(a0)