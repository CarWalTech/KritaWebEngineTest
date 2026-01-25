from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

class ImageMessage(object):
    def __init__(self, size, data, width, height):
        self.size: int = size
        self.data: bytes = data
        self.width: int = width
        self.height: int = height

    def getImage(self):
        print(f"Size: {self.size}")
        print(f"Length: {len(self.data)}")
        #print(f"Data: {self.data}")
        result = QImage(self.data, self.width, self.height, QImage.Format.Format_ARGB32)
        result.save("/home/carjem/Source/Krita/touchify-web-engine-server/test_client.png")
        return result