import array
from re import S
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from typing import TYPE_CHECKING
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *


from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

if TYPE_CHECKING:
    from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
    from touchify_web_engine.src_server.server.ServerSocket import ServerSocket


class MessageHandler(QObject):

    def __init__(self, parent: "ClientSocket | ServerSocket" = None):
        super().__init__()
        self.client = parent
        self._chunk_data = None
        self._message_size = None
        self._last_command = None
        self._processing_chunks = False
        self._is_processing = False
        self._is_processing_read = False

    def read(self, socket: QTcpSocket):
        if self._is_processing_read: return

        while True:
            self._is_processing_read = True
            if socket.bytesAvailable() < 4: break
            
            stream = QDataStream(socket)
            stream.setVersion(QDataStream.Version.Qt_5_15)
            chunks_to_read = 0

            if self._is_processing:
                #print('Still processing...')
                return

            if not self._processing_chunks:
                self._message_size = stream.readUInt32()
                self._last_command = stream.readQString()

                #print(f'Size: {self._message_size}')
                #print(f'Command: {self._last_command}')
                if self._message_size <= socket.bytesAvailable(): chunks_to_read = self._message_size
                else: chunks_to_read = socket.bytesAvailable()
                self._chunk_data = stream.readRawData(chunks_to_read)

            else:
                #print(f'Processing Chunks ({len(self._chunk_data)} of {self._message_size}): {self._last_command}')
                if len(self._chunk_data) + socket.bytesAvailable() > self._message_size: chunks_to_read = self._message_size - len(self._chunk_data)
                else: chunks_to_read = socket.bytesAvailable()
                self._chunk_data += stream.readRawData(chunks_to_read)
        
            #print(f'Chunks ({len(self._chunk_data)} of {self._message_size}): {self._last_command}')
            if len(self._chunk_data) >= self._message_size:
                self._is_processing = True
                self.decode(self._last_command, self._message_size, self._chunk_data)
                self._processing_chunks = False
                self._chunk_data = None
                self._message_size = None
                self._last_command = None
                self._is_processing = False
            else:
                self._processing_chunks = True
        self._is_processing_read = False

    def write(self, msg: AbstractResponse, socket: QTcpSocket):
        if socket.state() == QTcpSocket.SocketState.UnconnectedState: return

        reply_content = QByteArray()
        reply_content_stream = QDataStream(reply_content, QIODevice.OpenModeFlag.WriteOnly)
        reply_content_stream.setVersion(QDataStream.Version.Qt_5_15)
        if msg.encode(reply_content_stream, socket):
            reply = QByteArray()
            reply_stream = QDataStream(reply, QIODevice.OpenModeFlag.WriteOnly)
            reply_stream.setVersion(QDataStream.Version.Qt_5_15)
            reply_stream.writeUInt32(len(reply_content))
            reply_stream.writeQString(msg.command())
            reply_stream.writeRawData(reply_content)
            socket.write(reply)

    def decode(self, cmd: str, size: int, data: bytes):
        match cmd:
            case ImageResultResponse.COMMAND: response = ImageResultResponse.decode(size, data)
            case ImageRequestResponse.COMMAND: response = ImageRequestResponse.decode(size, data)
            case InputResponse.COMMAND: response = InputResponse.decode(size, data)
            case ResizeResponse.COMMAND: response = ResizeResponse.decode(size, data)
            case _: response = None

        if response: self.client.signals.msgReceived.emit(response)

        









