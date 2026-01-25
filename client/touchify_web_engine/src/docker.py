
from krita import Krita, DockWidgetFactory, DockWidgetFactoryBase, DockWidget
from touchify_web_engine.src.runnables.RunnableClient import RunnableClient
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace

from touchify_web_engine.src.runnables.RunnableApp import RunnableApp

DOCKER_TITLE = 'Web Engine Test'
instance = Krita.instance()

class DockerTemplate(DockWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(DOCKER_TITLE)
        self.client = None

        self.settings = SimpleNamespace()
        self.__layout = QHBoxLayout()
        self.setLayout(self.__layout)

        self.button = QPushButton(self)
        self.button.clicked.connect(self.connect)
        self.__layout.addWidget(self.button)

        self.imageCached = None

    def connect(self):
        self.client = RunnableClient()
        self.client.signals.finished.connect(self.onServerStopped)
        self.client.signals.connected.connect(self.onServerConnected)
        self.client.signals.error.connect(self.onError)
        self.client.signals.msgReceived.connect(self.handleMessage)
        self.client.signals.refresh.connect(self.refresh)
        QThreadPool.globalInstance().start(self.client)
    

    def openApp(self):
        self.server = RunnableApp()
        self.server.run(True)
        #QThreadPool.globalInstance().start(self.server)

    def paintEvent(self, event):
        super().paintEvent(event)

        if self.imageCached:
            painter = QPainter(self)
            painter.drawPixmap(0, 0, self.imageCached.scaled(self.imageCached.size()), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def refresh(self):
        pass

    def closeEvent(self, event):
        self.client.terminate()
        return super().closeEvent(event)

    def handleMessage(self, msg):
        if isinstance(msg, RunnableClient.DisplayMessage):
            img = msg.getImage()
            self.__image = QPixmap.fromImage(img)

    def onError(self, msg):
        pass

    def onServerStopped(self, result):
        pass

    def onServerConnected(self, connected, info):
        pass

    # notifies when views are added or removed
    # 'pass' means do not do anything
    def canvasChanged(self, canvas):
        pass


def install_docker():
    DOCKER_ID = 'template_docker'
    instance = Krita.instance()
    dock_widget_factory = DockWidgetFactory(DOCKER_ID,
                                            DockWidgetFactoryBase.DockRight,
                                            DockerTemplate)

    instance.addDockWidgetFactory(dock_widget_factory)