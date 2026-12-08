import sys
from PySide6.QtWidgets import QApplication
from subhub.ui import MainWindow
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("SUBHUB")
    app.setOrganizationName("SUBHUB")
    w = MainWindow()
    w.show()
    sys.exit(app.exec())
