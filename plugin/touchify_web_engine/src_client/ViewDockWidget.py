


import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace


from touchify_web_engine.src_client.sources.LayerViewSource import LayerViewSource
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_client.widgets.ViewSettings import ViewSettings

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from touchify.src.PluginWindow import TouchifyWindow


DOCKER_TITLE = 'Web Engine Test'

class ViewDockWidget(QDockWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(DOCKER_TITLE)

        self.mainWidget = QWidget(self)
        self.setWidget(self.mainWidget)

        self.ourLayout = QVBoxLayout()
        self.mainWidget.setLayout(self.ourLayout)

        self.controlPanel = ViewSettings(self)
        self.ourLayout.addWidget(self.controlPanel)
        
        self.web_view: LayerViewSource = LayerViewSource(self)
        self.controlPanel.setSource(self.web_view)


    def closeEvent(self, a0):
        if self.web_view: self.web_view.getManager().shutdown()
        return super().closeEvent(a0)

    # notifies when views are added or removed
    # 'pass' means do not do anything
    def canvasChanged(self, canvas):
        pass

