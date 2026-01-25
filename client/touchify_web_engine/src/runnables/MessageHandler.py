import array
from re import S
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from typing import TYPE_CHECKING
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from touchify_web_engine.src.messages.ImageMessage import ImageMessage

if TYPE_CHECKING:
    from touchify_web_engine.src.runnables.Client import Client

class MessageHandler(QObject):

    def __init__(self, parent: "Client" = None):
        super().__init__()
        self.client = parent
        self._chunk_data = None
        self._last_command = None
        self._processing_chunks = False

    def read(self, stream: QDataStream, socket: QTcpSocket):
            if not self._processing_chunks:
                useless_value = stream.readUInt32()
                self._last_command = stream.readQString()
                print(f'Server Message Identified: {self._last_command}')
            else:
                print(f'Processing Chunks: {self._last_command}')
        
            match self._last_command:
                case "image_msg":
                    self.onImageMessageRecieved(stream, socket)
                case _:
                    pass
    
    def onImageMessageRecieved(self, stream: QDataStream, socket: QTcpSocket):
        if not self._processing_chunks:
            self._chunk_data = None
            image_size = stream.readUInt32()
            image_width = stream.readUInt32()
            image_height = stream.readUInt32()
            image_data = stream.readRawData(socket.bytesAvailable())
            self._chunk_data = ImageMessage(image_size, image_data, image_width, image_height)
        else:
            image_data = stream.readRawData(socket.bytesAvailable())
            self._chunk_data.data += image_data

        if len(self._chunk_data.data) < self._chunk_data.size:
            self._processing_chunks = True
        else:
            self._processing_chunks = False
            self.client.signals.msgReceived.emit(self._chunk_data)

        









