from PyQt5.QtCore import QByteArray, QDataStream
from PyQt5.QtNetwork import QTcpSocket

class AbstractReply:
    def __init__(self):
        pass

    def encode(self, reply: QByteArray, stream: QDataStream, sock: QTcpSocket) -> None:
        pass

    def command(self) -> str:
        return "none"