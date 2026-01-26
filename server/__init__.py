import sys
from PyQt5.QtWidgets import QApplication
from src.widgets.WebViewWindow import WebViewWindow

app = QApplication(sys.argv)
main_window = WebViewWindow()
sys.exit(app.exec())