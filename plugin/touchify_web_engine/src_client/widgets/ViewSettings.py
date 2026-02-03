

import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace


from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource
from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
from touchify_web_engine.src_client.sources.LayerViewSource import LayerViewSource
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket

DOCKER_TITLE = 'Web Engine Test'

class ViewSettings(QWidget):

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setContentsMargins(0,0,0,0)

        self.__source: AbstractViewSource = None

        self.ourLayout = QFormLayout(self)
        self.ourLayout.setContentsMargins(0,0,0,0)
        self.setLayout(self.ourLayout)

        self.connect_button = QPushButton(self)
        self.connect_button.setText("Connect...")
        self.connect_button.clicked.connect(self.onConnectRequested)
        self.ourLayout.addRow(self.connect_button)

        self.interact_button = QPushButton(self)
        self.interact_button.setText("Interact...")
        self.interact_button.clicked.connect(self.onInteractRequested)
        self.ourLayout.addRow(self.interact_button)

        self.refresh_rate_spinbox = QSpinBox(self)
        self.refresh_rate_spinbox.setMinimum(ViewManager.MIN_REFRESH_RATE)
        self.refresh_rate_spinbox.setMaximum(ViewManager.MAX_REFRESH_RATE)
        self.refresh_rate_spinbox.setValue(ViewManager.DEFAULT_REFRESH_RATE)
        self.refresh_rate_spinbox.valueChanged.connect(self.onRefreshRateChanged)
        self.ourLayout.addRow("Refresh Rate: ", self.refresh_rate_spinbox)

        self.view_x = QSpinBox(self)
        self.view_x.setMinimum(-2147483648)
        self.view_x.setMaximum(2147483647)
        self.view_x.setValue(0)
        self.view_x.valueChanged.connect(self.onViewXChanged)
        self.ourLayout.addRow("View X: ", self.view_x)

        self.view_y = QSpinBox(self)
        self.view_y.setMinimum(-2147483648)
        self.view_y.setMaximum(2147483647)
        self.view_y.setValue(0)
        self.view_y.valueChanged.connect(self.onViewYChanged)
        self.ourLayout.addRow("View Y: ", self.view_y)

        self.view_width = QSpinBox(self)
        self.view_width.setMinimum(ViewManager.MIN_VIEW_WIDTH)
        self.view_width.setMaximum(ViewManager.MAX_VIEW_WIDTH)
        self.view_width.setValue(ViewManager.DEFAULT_VIEW_WIDTH)
        self.view_width.valueChanged.connect(self.onViewWidthChanged)
        self.ourLayout.addRow("View Width: ", self.view_width)

        self.view_height = QSpinBox(self)
        self.view_height.setMinimum(ViewManager.MIN_VIEW_HEIGHT)
        self.view_height.setMaximum(ViewManager.MAX_VIEW_HEIGHT)
        self.view_height.setValue(ViewManager.DEFAULT_VIEW_HEIGHT)
        self.view_height.valueChanged.connect(self.onViewHeightChanged)
        self.ourLayout.addRow("View Width: ", self.view_height)

    def setSource(self, abs: AbstractViewSource):
        self.__source = abs

    def getManager(self) -> ViewManager | None:
        if not self.__source: return None
        manager = self.__source.getManager()
        if not manager: return None
        return manager
    
    def onViewXChanged(self, val: int):
        if self.getManager(): self.getManager().setX(val)

    def onViewYChanged(self, val: int):
        if self.getManager(): self.getManager().setY(val)

    def onViewWidthChanged(self, val: int):
        if self.getManager(): self.getManager().setWidth(val)

    def onViewHeightChanged(self, val: int):
        if self.getManager(): self.getManager().setHeight(val)

    def onRefreshRateChanged(self, val: int):
        if self.getManager(): self.getManager().setRefreshRate(val)

    def onInteractRequested(self):
        if self.getManager(): self.getManager().openViewport()

    def onConnectRequested(self):
        if self.getManager(): self.getManager().connect()


