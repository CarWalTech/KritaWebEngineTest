import array
from pydoc import doc
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource
from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse



class LayerViewSource(QObject, metaclass=AbstractViewSource):

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)

        self.__image: QImage = None
        self.__manager: ViewManager = ViewManager(self)
        self.__manager.timerTicked.connect(self.onTimerTicked)
        self.__manager.setSource(self)

    #region Common Functions
        
    def setImage(self, img: QImage):
        self.__image = img

    def getManager(self):
        return self.__manager
    
    def getLayer(self):
        try:
            from krita import Krita, Node, Document
            document = Krita.instance().activeDocument()
            if not document: return None, None
            layer: Node = document.nodeByName("WEB_VIEW_LAYER")
            if not layer: return None, None
            return document, layer
        except:
            return None, None

    #endregion

    #region Signals

    def onTimerTicked(self):
        self.onPaintEvent()

    def onPaintEvent(self):
        try:
            document, layer = self.getLayer()
            if not document: return
            if not layer: return
            if not self.__image: return
            if not document.activeNode() == layer: return

            layer_x = layer.bounds().x()
            layer_y = layer.bounds().y()
            layer_width = layer.bounds().width()
            layer_height = layer.bounds().height()


            img_x = self.__manager.getX()
            img_y = self.__manager.getY()
            img_width = self.__image.width()
            img_height = self.__image.height()

            layer.setLocked(True)

            if img_x != layer_x or img_y != layer_y or img_width != layer_width or img_height != layer_height:
                empty_data = array.array('B', [0] * (layer_width * layer_height * 4))
                layer.setPixelData(empty_data.tobytes(), layer_x, layer_y, layer_width, layer_height)
                
            layer.setPixelData(bytearray(self.__image.bits().asarray(self.__image.byteCount())), img_x, img_y, img_width, img_height)
            document.refreshProjection()
        except Exception as ex:
            print('fail: ', ex)
            pass
    
    #endregion
