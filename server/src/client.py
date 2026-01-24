import sys
from PyQt5.QtCore import QUrl
from PyQt5.QtWidgets import QApplication
from PyQt5.QtWebEngineWidgets import QWebEngineView

# 1. Create the application instance
app = QApplication(sys.argv)

# 2. Create the web view widget
web_view = QWebEngineView()

# 3. Load a URL
web_view.setUrl(QUrl("https://www.google.com"))

# 4. Show the window
web_view.show()

# 5. Start the application event loop
sys.exit(app.exec())