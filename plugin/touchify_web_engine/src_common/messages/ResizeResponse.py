from PyQt5.QtCore import QByteArray, QDataStream
from PyQt5.QtNetwork import QTcpSocket

from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse

class ResizeResponse(AbstractResponse):

    COMMAND = "resize_window"

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
    
    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        try:
            stream.writeUInt32(self.width)
            stream.writeUInt32(self.height)
            return True
        except Exception as ex:
            print('Error encoding', ex)
            return False
    
    @staticmethod
    def decode(size: int, data: bytes):
        try:
            byte_array = QByteArray(data)
            stream = QDataStream(byte_array)
            stream.setVersion(QDataStream.Version.Qt_5_15)

            width = stream.readUInt32()
            height = stream.readUInt32()
            
            return ResizeResponse(width, height)
        except Exception as ex:
            print('Error decoding', ex)
            return None

    def command(self) -> str:
        return ResizeResponse.COMMAND
    
    
