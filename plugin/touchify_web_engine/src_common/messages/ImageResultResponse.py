from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtNetwork import *

class ImageResultResponse(AbstractResponse):

    COMMAND = "image_msg"

    def __init__(self, image: QImage = None):
        self.current_image = image

    def prepare(self, tab: QWidget):
        try:
            if not tab: return False
            tab.adjustSize()
            self.current_image = QImage(tab.size(), self.imageEncoding())
            painter = QPainter(self.current_image)
            tab.render(painter)
            painter.end()
            return True
        except:
            return False
        
    @staticmethod
    def imageEncoding():
        return QImage.Format.Format_RGB32

    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        try:
            if not self.current_image: return False

            stream.writeUInt32(self.current_image.byteCount())
            stream.writeUInt32(self.current_image.width())
            stream.writeUInt32(self.current_image.height())

            bit_pointer = self.current_image.bits()
            size = self.current_image.byteCount()
            stream.writeRawData(bit_pointer.asarray(size))
            return True
        except Exception as ex:
            print('Error encoding image', ex)
            return False
    
    @staticmethod
    def decode(size: int, data: bytes):
        try:
            byte_array = QByteArray(data)
            stream = QDataStream(byte_array)
            stream.setVersion(QDataStream.Version.Qt_5_15)

            image_size = stream.readUInt32()
            image_width = stream.readUInt32()
            image_height = stream.readUInt32()
            image_data = stream.readRawData(image_size)

            image = QImage(image_data, image_width, image_height, ImageResultResponse.imageEncoding())
            return ImageResultResponse(image)
        except Exception as ex:
            print('Error decoding image', ex)
            return None
        
    def command(self):
        return ImageResultResponse.COMMAND
