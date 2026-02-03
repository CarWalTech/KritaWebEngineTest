global IS_CLIENT
IS_CLIENT = True

import os
import sys

print('client starting')
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)


from PyQt5.QtWidgets import QApplication
from touchify_web_engine.src_client.ViewWindow import ViewWindow

app = QApplication(sys.argv)
main_window = ViewWindow()
sys.exit(app.exec())