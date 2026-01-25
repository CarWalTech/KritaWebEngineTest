from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class ImageView(QWidget):
    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setAutoFillBackground(True)
        self.__image: QImage = None
        
    def setImage(self, img: QImage):
        self.__image = img
        self.setFixedSize(self.__image.size())
        self.update()

    def paintEvent(self, a0):
        painter = QPainter(self)
        if not self.__image: return

        try:
            pixmap = QPixmap.fromImage(self.__image)
            painter.drawPixmap(self.rect(), pixmap)
        except Exception as ex:
            print("Failure drawing image: ", ex)
