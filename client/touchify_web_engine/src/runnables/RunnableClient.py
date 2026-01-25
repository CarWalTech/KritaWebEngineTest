import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import QRunnable, QObject, pyqtSignal, QByteArray, QThread
from PyQt5.QtWidgets import QDockWidget
from PyQt5.QtGui import QImage

from touchify_web_engine.src.runnables.RunnableSignals import RunnableSignals

def receive_all(sock: socket.socket, count: int):
    buf = b''
    while count:
        newbuf = sock.recv(count)
        if not newbuf:
            return None
        buf += newbuf
        count -= len(newbuf)
    return buf

class RunnableClient(QRunnable):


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
        self.running = lambda: False
        self.signals = RunnableSignals()
        self.sendQueue = SimpleQueue()
        self.setAutoDelete(True)

    def kill(self):
        self.running = lambda: False
        self.current_socket.shutdown(0)
        
    def sendMessage(self, msg):
        self.sendQueue.put(msg)

    def recieveImage(self, socket: socket.socket):
        image_header_bytes = receive_all(socket, 30)
        if not image_header_bytes:
            print("Did not receive image size.")
            return
            
        image_header = image_header_bytes.decode('utf-8')
        image_size = int(image_header[0:9].strip())
        image_width = int(image_header[10:19].strip())
        image_height = int(image_header[20:29].strip())

        image_data = receive_all(socket, image_size)
        if not image_data:
            print("Image data reception failed.")
            return
        
        contents = self.DisplayMessage(image_data, image_width, image_height)
        self.signals.msgReceived.emit(contents)

    def getImage(self):
        try:
            self.current_socket.send("get_image".encode())
            self.recieveImage(self.current_socket)
        except Exception as ex:
            print("error getting image: ", ex)


    def run(self):
        try:
            import socket

            self.running = lambda: True

            HOST = '127.0.0.1'  # The server's hostname or IP address
            PORT = 65432        # The port used by the server

            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                self.current_socket = s
                while self.running():
                    s.connect((HOST, PORT))
                    while self.running(): pass
            self.running = lambda: False
        except Exception as ex:
            print("connection error: ", ex)
                    



