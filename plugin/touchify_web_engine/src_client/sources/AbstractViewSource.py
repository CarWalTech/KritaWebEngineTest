from abc import ABC, ABCMeta, abstractmethod
from typing import TYPE_CHECKING

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


if TYPE_CHECKING:
    from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
    from touchify_web_engine.src_client.widgets.ViewSettings import ViewSettings

class AbstractViewSource(type(QObject), ABCMeta):

    @abstractmethod
    def setImage(self, img: QImage):
        pass

    @abstractmethod
    def getManager(self, manager: "ViewManager") -> "ViewManager":
        pass

    @abstractmethod
    def setController(self, controller: "ViewSettings") -> "ViewSettings":
        pass