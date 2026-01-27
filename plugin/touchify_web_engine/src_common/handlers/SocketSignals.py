import array
import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtNetwork import *

class SocketSignals(QObject):
    finished = pyqtSignal(str)
    connected = pyqtSignal(bool, object)
    error = pyqtSignal(str)
    msgReceived = pyqtSignal(object)
    refresh = pyqtSignal()