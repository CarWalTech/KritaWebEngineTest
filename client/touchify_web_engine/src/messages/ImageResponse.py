from src.messages.AbstractResponse import AbstractResponse
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtNetwork import *

class ImageResponse(AbstractResponse):
    def __init__(self, image: QImage):
        super().__init__()
        self.current_image = image

    def command(self):
        return "image_msg"

    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        try:
            if not self.current_image: return False

            stream.writeUInt64(self.current_image.byteCount())
            stream.writeUInt64(self.current_image.width())
            stream.writeUInt64(self.current_image.height())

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
            image_size = stream.readUInt64()
            image_width = stream.readUInt64()
            image_height = stream.readUInt64()
            image_data = stream.readRawData(image_size)

            image = QImage(image_data, image_width, image_height, QImage.Format.Format_ARGB32)
            return ImageResponse(image)
        except Exception as ex:
            print('Error decoding image', ex)
            return None
