


import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace


from touchify_web_engine.src_client.sources.WidgetViewSource import WidgetViewSource
from touchify_web_engine.src_client.widgets.ViewSettings import ViewSettings

DOCKER_TITLE = 'Web Engine Test'

class ViewWindow(QMainWindow):

    def __init__(self, *args, **kwargs):
        super(ViewWindow, self).__init__(*args, **kwargs)
        self.setWindowTitle(DOCKER_TITLE)

        self.mainWidget = QWidget(self)
        self.setCentralWidget(self.mainWidget)

        self.ourLayout = QHBoxLayout()
        self.mainWidget.setLayout(self.ourLayout)

        self.controlPanel = ViewSettings(self)
        self.controlPanel.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.ourLayout.addWidget(self.controlPanel)

        self.web_view: WidgetViewSource = WidgetViewSource(self)
        self.ourLayout.addWidget(self.web_view)
        self.controlPanel.setSource(self.web_view)

        self.show()

    #region Events

    def closeEvent(self, a0):
        if self.web_view: self.web_view.getManager().shutdown()
        return super().closeEvent(a0)

    #endregion

