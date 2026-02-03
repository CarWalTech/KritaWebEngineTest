global IS_SERVER
IS_SERVER = True

import os
import sys

print('server starting')
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)


from PyQt5.QtWidgets import QApplication
from touchify_web_engine.src_server.MainWindow import MainWindow

app = QApplication(sys.argv)
main_window = MainWindow()
sys.exit(app.exec())