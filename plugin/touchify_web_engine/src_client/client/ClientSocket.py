import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *


from touchify_web_engine.src_common.handlers.SocketSignals import SocketSignals
from touchify_web_engine.src_common.handlers.MessageHandler import MessageHandler
from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse

class ClientSocket(QObject):

    def __init__(self):
        super().__init__()
        self.signals = SocketSignals()
        self.running = False
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)
        self.nextBlockSize = 0

        self.socket = QTcpSocket()
        self.socket.readyRead.connect(self.onServerMessageRecieved)
        self.socket.disconnected.connect(self.onServerDisconnected)
        self.socket.error.connect(self.onServerError)
        self.socket.connected.connect(self.onServerConnected)

        self.handler = MessageHandler(self)

    def run(self):
        self.running = True
        self.socket.connectToHost(self.HOST, self.PORT)

    def kill(self):
        self.running = False
        self.socket.close()

    def sendMessage(self, msg: AbstractResponse):
        self.handler.write(msg, self.socket)

    def onServerConnected(self):
        print(f'Server Connected')
    
    def onServerMessageRecieved(self):
        self.handler.read(self.socket)

    def onServerDisconnected(self):
        print(f'Server Disconnected')
        self.running = False
        self.socket.close()

    def onServerError(self):
        print(f'Server Error: {self.socket.errorString()}')
        self.running = False
        self.socket.close()






