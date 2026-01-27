import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from touchify_web_engine.src_common.handlers.MessageHandler import MessageHandler
from touchify_web_engine.src_common.handlers.SocketSignals import SocketSignals

class ServerSocket(QObject):
    def __init__(self):
        super().__init__()
        self.signals = SocketSignals()
        self.running = False
        self.server = None
        self.handler = MessageHandler(self)
        self.clients: list[QTcpSocket] = []
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)

    def run(self):
        self.running = True
        self.server = QTcpServer()
        self.server.listen(QHostAddress(self.HOST), self.PORT)
        self.server.newConnection.connect(self.onClientConnected)
        print(f"Server started on {self.HOST}:{self.PORT}")
    
    def kill(self):
        self.running = False
        self.server.close()

    def sendMessage(self, msg: AbstractResponse):
        for s in self.clients: 
            try: self.handler.write(msg, s)
            except: pass


    def onClientConnected(self):
        client_connection = self.server.nextPendingConnection()
        self.clients.append(client_connection)
        client_connection.readyRead.connect(self.onClientReadyRead)
        client_connection.disconnected.connect(lambda: self.onClientDisconnected(client_connection))
        client_connection.error.connect(self.onClientSocketError)
    
    def onClientReadyRead(self):
        for s in self.clients: self.onClientMessageRecieved(s)

    def onClientDisconnected(self, socket: QTcpSocket):
        if socket in self.clients:
            self.clients.remove(socket)
        socket.deleteLater()

    def onClientSocketError(self):
        pass

    def onClientMessageRecieved(self, s: QTcpSocket):
        self.handler.read(s)





