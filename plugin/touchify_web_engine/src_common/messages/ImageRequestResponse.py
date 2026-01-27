from PyQt5.QtCore import QByteArray, QDataStream
from PyQt5.QtNetwork import QTcpSocket

from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse

class ImageRequestResponse(AbstractResponse):

    COMMAND = "refresh_display"
    
    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        return True

    @staticmethod
    def decode(size: int, data: bytes):
        return ImageRequestResponse()

    def command(self) -> str:
        return ImageRequestResponse.COMMAND
    
    
