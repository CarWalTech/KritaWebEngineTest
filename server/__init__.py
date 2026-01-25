import sys
from PyQt5.QtWidgets import QApplication
from src.MainWindow import MainWindow

app = QApplication(sys.argv)
main_window = MainWindow()
sys.exit(app.exec())