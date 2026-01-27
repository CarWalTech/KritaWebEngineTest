import os
import sys

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

print('client starting')
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)

from touchify_web_engine.src_client.widgets.DockerSettings import DockerSettings
app = QApplication(sys.argv)
main_window = DockerSettings()
main_window.show()
sys.exit(app.exec())