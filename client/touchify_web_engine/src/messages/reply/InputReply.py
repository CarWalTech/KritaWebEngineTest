from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from touchify_web_engine.src.messages.reply.AbstractReply import AbstractReply

class InputReply(AbstractReply):
    def __init__(self, type: str, event: QMouseEvent):
        super().__init__()
        self._type = type
        self._event = event

    def encode(self, reply: QByteArray, stream: QDataStream, sock: QTcpSocket) -> None:
        try:
            if not self._event: return
            stream.writeQString(self._type)
            stream.writeFloat(self._event.localPos().x())
            stream.writeFloat(self._event.localPos().y())
            sock.write(reply)
            return
        except Exception as ex:
            print('Error encoding', ex)
            return

    def command(self) -> str:
        return "input_msg"