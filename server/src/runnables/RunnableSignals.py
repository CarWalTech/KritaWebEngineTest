import subprocess, time, socket, sys, math, struct, pickle, errno  
from multiprocessing import shared_memory, SimpleQueue
from PyQt5.QtCore import QRunnable, QObject, pyqtSignal, QByteArray
from PyQt5.QtWidgets import QDockWidget
from PyQt5.QtGui import QImage

class RunnableSignals(QObject):
    finished = pyqtSignal(str)
    connected = pyqtSignal(bool, object)
    error = pyqtSignal(str)
    msgReceived = pyqtSignal(object)
    refresh = pyqtSignal()