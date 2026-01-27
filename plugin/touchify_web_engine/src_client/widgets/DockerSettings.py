


import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace


from touchify_web_engine.src_client.widgets.RemoteWebViewLayer import RemoteWebViewLayer
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket

DOCKER_TITLE = 'Web Engine Test'

class DockerSettings(QDockWidget):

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

        self.control_panel_layout = QHBoxLayout()
        self.connect_button = QPushButton(self)
        self.connect_button.setText("Connect...")
        self.connect_button.clicked.connect(self.connect)
        self.control_panel_layout.addWidget(self.connect_button)
        self.refresh_rate_spinbox = QSpinBox(self)
        self.refresh_rate_spinbox.setMinimum(RemoteWebViewLayer.MIN_REFRESH_RATE)
        self.refresh_rate_spinbox.setMaximum(RemoteWebViewLayer.MAX_REFRESH_RATE)
        self.refresh_rate_spinbox.setValue(RemoteWebViewLayer.DEFAULT_REFRESH_RATE)
        self.refresh_rate_spinbox.valueChanged.connect(self.onRefreshRateChanged)
        self.control_panel_layout.addWidget(self.refresh_rate_spinbox)
        self.ourLayout.addLayout(self.control_panel_layout)

        self.web_view: RemoteWebViewLayer = RemoteWebViewLayer(self)
        #self.ourLayout.addWidget(self.web_view)
    
    def __vars__(self):
        self.client = ClientSocket()
        self.client.signals.finished.connect(self.onServerStopped)
        self.client.signals.connected.connect(self.onServerConnected)
        self.client.signals.error.connect(self.onServerError)
        self.client.signals.msgReceived.connect(self.onServerMessageRecieved)
        self.client.signals.refresh.connect(self.onServerRefresh)
        self.web_view.setClient(self.client)

    def connect(self):
        self.client.run()

    #region Signals


    def onRefreshRateChanged(self, val: int):
        if self.web_view: self.web_view.setRefreshRate(val)

    def onServerMessageRecieved(self, msg):
        if self.web_view: self.web_view.onServerMessageRecieved(msg)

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

    # notifies when views are added or removed
    # 'pass' means do not do anything
    def canvasChanged(self, canvas):
        pass



try:
    from krita import Krita, DockWidgetFactory, DockWidgetFactoryBase, DockWidget
    DOCKER_ID = 'template_docker'
    instance = Krita.instance()
    dock_widget_factory = DockWidgetFactory(DOCKER_ID, DockWidgetFactoryBase.DockRight, DockerSettings)
    instance.addDockWidgetFactory(dock_widget_factory)
except:
    pass

