import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

from src.runnables.RunnableSignals import RunnableSignals
from src.runnables.MessageHandler import MessageHandler

class Client(QRunnable):

    class DisplayMessage(object):
        def __init__(self, data, width, height):
            self.data: bytes = data
            self.width: int = width
            self.height: int = height

        def getImage(self):
            #print(f"Length: {len(self.data)}")
            #print(f"Data: {self.data}")
            return QImage(self.data, self.width, self.height, QImage.Format.Format_ARGB32)

    def __init__(self):
        super().__init__()
        self.signals = RunnableSignals()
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

    def kill(self):
        self.running = False
        self.socket.close()

    def run(self):
        self.running = True
        self.socket.connectToHost(self.HOST, self.PORT)
    
    def onServerConnected(self):
        print(f'Server Connected')
    
    def onServerMessageRecieved(self):
        stream = QDataStream(self.socket)
        self.handler.read(stream, self.socket)

    def onServerDisconnected(self):
        print(f'Server Disconnected')
        self.running = False
        self.socket.close()

    def onServerError(self):
        print(f'Server Error: {self.socket.errorString()}')
        self.running = False
        self.socket.close()






