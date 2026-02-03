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
from touchify_web_engine.src_server.widgets.LocalWebView import LocalWebView

class MainWindow(QMainWindow):
    def __init__(self, *args, **kwargs):
        super(MainWindow, self).__init__(*args, **kwargs)
        self.viewport = LocalWebView(self)
        self.setCentralWidget(self.viewport)
        self.setWindowTitle("Web Engine (Server)")
        self.setFixedSize(250,50)
        self.viewport.activate()
        self.show()