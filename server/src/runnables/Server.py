import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from src.messages.AbstractMessage import AbstractMessage
from src.runnables.RunnableSignals import RunnableSignals

class Server(QRunnable):
    def __init__(self):
        super().__init__()
        self.signals = RunnableSignals()
        self.running = False
        self.server = None
        self.clients: list[QTcpSocket] = []
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)

    #region Send Message Functions

    def SendMessage(self, msg: AbstractMessage):
        for s in self.clients:
            reply = QByteArray()
            stream = QDataStream(reply, QIODevice.OpenModeFlag.WriteOnly)
            stream.setVersion(QDataStream.Version.Qt_5_15)
            stream.writeUInt32(0)
            stream.writeQString(msg.command())
            print('Sending Message: ', msg.command())
            msg.encode(reply, stream, s)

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
            if s.bytesAvailable() > 0:
                self.onClientMessageRecieved(s)

    def onClientDisconnected(self):
        pass

    def onClientSocketError(self):
        pass

    def onClientMessageRecieved(self, s: QTcpSocket):
        stream = QDataStream(s)
        print('message receieved')

    #endregion





