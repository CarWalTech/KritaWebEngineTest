import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import QRunnable, QObject, pyqtSignal, QByteArray, QCoreApplication
from PyQt5.QtWidgets import QDockWidget
from PyQt5.QtGui import QImage

from src.runnables.RunnableSignals import RunnableSignals

class RunnableServer(QRunnable):
    def __init__(self):
        super().__init__()
        self.signals = RunnableSignals()
        self.sendQueue = SimpleQueue()
        self.running = lambda: False
        self.current_socket = None
        self.current_image: QImage = None
        self.is_sending_image = False
        self.HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
        self.PORT = 65432        # Port to listen on (non-privileged ports are > 1023)

    def setImage(self, img: QImage):
        if not self.is_sending_image:
            self.current_image = img
    
    def sendImage(self, s: socket.socket):
        print('attempting to send image...')
        try:
            self.is_sending_image = True
            if not self.current_image: return
            
            bit_pointer = self.current_image.bits()
            size = self.current_image.byteCount()
            print('size: ', size)
            bits = bytearray(bit_pointer.asarray(size))
            
            header = bytes()
            header += str(size).encode('utf-8').ljust(10)
            header += str(self.current_image.width()).encode('utf-8').ljust(10)
            header += str(self.current_image.height()).encode('utf-8').ljust(10)
            
            s.sendall(header)
            s.sendall(bits)
            self.is_sending_image = False
        except Exception as ex:
            print('Error sending image', ex)
            self.is_sending_image = False

    def kill(self):
        self.running = lambda: False
        self.current_socket.shutdown(0)

    def run(self):
        self.running = lambda: True
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                self.current_socket = s
                s.bind((self.HOST, self.PORT))
                s.listen()
                print(f"Server listening on {self.HOST}:{self.PORT}")
                conn, addr = s.accept()
                with conn:
                    self.hasConnection = True
                    print(f"Connected by {addr}")
                    while self.running():
                        data = conn.recv(1024)
                        if not data: continue

                        command = data.decode()
                        if command == "get_screen":
                            self.sendImage(conn)
        except Exception as ex:
            print('Error has occured 3: ', ex)
            self.running = lambda: False



