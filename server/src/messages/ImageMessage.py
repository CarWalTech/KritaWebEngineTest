from .AbstractMessage import AbstractMessage
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtNetwork import *

class ImageMessage(AbstractMessage):
    def __init__(self, image: QImage):
        super().__init__()
        self.current_image = image

    def command(self):
        return "image_msg"

    def encode(self, reply: QByteArray, stream: QDataStream, sock: QTcpSocket) -> None:
        try:
            if not self.current_image: return

            stream.writeUInt32(self.current_image.byteCount())
            stream.writeUInt32(self.current_image.width())
            stream.writeUInt32(self.current_image.height())

            bit_pointer = self.current_image.bits()
            size = self.current_image.byteCount()
            stream.writeBytes(bit_pointer.asarray(size))
            sock.write(reply)
            return
        except Exception as ex:
            print('Error encoding image', ex)
            return
