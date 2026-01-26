from PyQt5.QtCore import QByteArray, QDataStream
from PyQt5.QtNetwork import QTcpSocket

class AbstractResponse:
    def __init__(self):
        pass

    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        pass

    def command(self) -> str:
        return "none"