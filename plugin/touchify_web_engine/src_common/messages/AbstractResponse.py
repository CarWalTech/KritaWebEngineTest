from abc import ABC, abstractmethod
from PyQt5.QtCore import QByteArray, QDataStream
from PyQt5.QtNetwork import QTcpSocket

class AbstractResponse(ABC):

    COMMAND = "none"
    
    @abstractmethod
    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        pass

    @staticmethod
    @abstractmethod
    def decode(size: int, data: bytes):
        pass

    @abstractmethod
    def command(self) -> str:
        return AbstractResponse.COMMAND
    
    
