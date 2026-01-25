


import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace

from touchify_web_engine.src.messages.ImageMessage import ImageMessage
from touchify_web_engine.src.runnables.Client import Client
from touchify_web_engine.src.widgets.ImageView import ImageView

DOCKER_TITLE = 'Web Engine Test'

class MainWindow(QDockWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(DOCKER_TITLE)
        self.__ui__()
        self.__vars__()

    def __ui__(self):
        self.mainWidget = QWidget(self)
        self.setWidget(self.mainWidget)


        self.ourLayout = QVBoxLayout()
        self.mainWidget.setLayout(self.ourLayout)

        self.button = QPushButton(self)
        self.button.setText("Connect...")
        self.button.clicked.connect(self.connect)
        self.ourLayout.addWidget(self.button)

        self.imageView = ImageView(self)
        self.ourLayout.addWidget(self.imageView, 1)
    
    def __vars__(self):
        self.client = Client()
        self.client.signals.finished.connect(self.onServerStopped)
        self.client.signals.connected.connect(self.onServerConnected)
        self.client.signals.error.connect(self.onServerError)
        self.client.signals.msgReceived.connect(self.onServerMessageRecieved)
        self.client.signals.refresh.connect(self.onServerRefresh)

    def connect(self):
        self.client.run()



    #region Signals

    def onServerMessageRecieved(self, msg):
        if isinstance(msg, ImageMessage):
            self.setImage(msg)

    def onServerError(self, msg):
        pass

    def onServerStopped(self, result):
        pass

    def onServerConnected(self, connected, info):
        pass

    def onServerRefresh(self):
        pass

    #endregion

    #region Events

    def closeEvent(self, event):
        self.client.kill()
        return super().closeEvent(event)
    
    #endregion


    #region Common Commands

    def setImage(self, msg: ImageMessage):
        try:
            print('Setting image...') 
            img = msg.getImage()
            self.imageView.setImage(img)
        except Exception as ex: 
            print('Failed to set image: ', ex)

    #endregion

    # notifies when views are added or removed
    # 'pass' means do not do anything
    def canvasChanged(self, canvas):
        pass

def install_docker():
        try:
            from krita import Krita, DockWidgetFactory, DockWidgetFactoryBase, DockWidget
            KRITA_LOADED = True
        except:
            KRITA_LOADED = False

        if KRITA_LOADED:
            DOCKER_ID = 'template_docker'
            instance = Krita.instance()
            dock_widget_factory = DockWidgetFactory(DOCKER_ID, DockWidgetFactoryBase.DockRight, MainWindow)
            instance.addDockWidgetFactory(dock_widget_factory)
        else:
            app = QApplication(sys.argv)
            main_window = MainWindow()
            main_window.show()
            sys.exit(app.exec())
