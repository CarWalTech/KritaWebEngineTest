import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from src.messages.AbstractResponse import AbstractResponse

class ServerSocket(QRunnable):
    class Signals(QObject):
        finished = pyqtSignal(str)
        connected = pyqtSignal(bool, object)
        error = pyqtSignal(str)
        msgReceived = pyqtSignal(object)
        refresh = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.signals = ServerSocket.Signals()
        self.running = False
        self.server = None
        self.clients: list[QTcpSocket] = []
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)

    #region Send Message Functions

    def SendMessage(self, msg: AbstractResponse):
        for s in self.clients:
            reply_content = QByteArray()
            reply_content_stream = QDataStream(reply_content, QIODevice.OpenModeFlag.WriteOnly)
            reply_content_stream.setVersion(QDataStream.Version.Qt_5_15)
            if msg.encode(reply_content_stream, s):
                reply = QByteArray()
                reply_stream = QDataStream(reply, QIODevice.OpenModeFlag.WriteOnly)
                reply_stream.setVersion(QDataStream.Version.Qt_5_15)
                reply_stream.writeUInt64(len(reply_content))
                reply_stream.writeQString(msg.command())
                reply_stream.writeRawData(reply_content)
                s.write(reply)
                

    #endregion

    #region Server Functions

    def run(self):
        self.running = True
        self.server = QTcpServer()
        self.server.listen(QHostAddress(self.HOST), self.PORT)
        self.server.newConnection.connect(self.onClientConnected)
        print(f"Server started on {self.HOST}:{self.PORT}")
    
    def kill(self):
        self.running = False
        self.server.close()

    def onClientConnected(self):
        client_connection = self.server.nextPendingConnection()
        self.clients.append(client_connection)
        client_connection.readyRead.connect(self.onClientReadyRead)
        client_connection.disconnected.connect(self.onClientDisconnected)
        client_connection.error.connect(self.onClientSocketError)
    
    def onClientReadyRead(self):
        for s in self.clients:
            self.onClientMessageRecieved(s)

    def onClientDisconnected(self):
        pass

    def onClientSocketError(self):
        pass

    def onClientMessageRecieved(self, s: QTcpSocket):
        pass

    #endregion





