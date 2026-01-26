import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *


from touchify_web_engine.src.client.ClientReciever import ClientReciever
from touchify_web_engine.src.messages.AbstractResponse import AbstractResponse

class ClientSocket(QRunnable):

    class Signals(QObject):
        finished = pyqtSignal(str)
        connected = pyqtSignal(bool, object)
        error = pyqtSignal(str)
        msgReceived = pyqtSignal(object)
        refresh = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.signals = ClientSocket.Signals()
        self.running = False
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)
        self.nextBlockSize = 0

        self.socket = QTcpSocket()
        self.socket.readyRead.connect(self.onServerMessageRecieved)
        self.socket.disconnected.connect(self.onServerDisconnected)
        self.socket.error.connect(self.onServerError)
        self.socket.connected.connect(self.onServerConnected)

        self.handler = ClientReciever(self)

    def kill(self):
        self.running = False
        self.socket.close()

    def run(self):
        self.running = True
        self.socket.connectToHost(self.HOST, self.PORT)

    def SendMessage(self, msg: AbstractResponse):
        for s in self.clients:
            reply = QByteArray()
            stream = QDataStream(reply, QIODevice.OpenModeFlag.WriteOnly)
            stream.setVersion(QDataStream.Version.Qt_5_15)
            stream.writeUInt64(0)
            stream.writeQString(msg.command())
            if msg.encode(stream, s):
                stream.device().seek(0)
                size = len(reply) - 8
                stream.writeUInt64(size)
                s.write(reply)
    
    #region Signals

    def onServerConnected(self):
        print(f'Server Connected')
    
    def onServerMessageRecieved(self):
        stream = QDataStream(self.socket)
        stream.setVersion(QDataStream.Version.Qt_5_15)
        self.handler.read(stream, self.socket)

    def onServerDisconnected(self):
        print(f'Server Disconnected')
        self.running = False
        self.socket.close()

    def onServerError(self):
        print(f'Server Error: {self.socket.errorString()}')
        self.running = False
        self.socket.close()
    
    #endregion






