from PyQt5.QtNetwork import QTcpSocket
from PyQt5.QtCore import QObject, pyqtSlot

class TcpClient(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.socket = QTcpSocket(self)
        self.socket.readyRead.connect(self.read_data)
        self.socket.connected.connect(self.on_connected)
        # Other signals can be connected here
        
    def connect_to_host(self, host, port):
        self.socket.connectToHost(host, port)
        
    @pyqtSlot()
    def on_connected(self):
        print("Connected to server!")
        self.socket.write(b"Hello, server!")

    @pyqtSlot()
    def read_data(self):
        data = self.socket.readAll().data()
        print(f"Received: {data.decode()}")