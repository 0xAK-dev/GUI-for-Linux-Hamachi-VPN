from PyQt6.QtWidgets import QApplication
from ui.window import Window
from qfluentwidgets import setTheme, Theme

app = QApplication([])
app.setStyleSheet("""
    QWidget {
        background-color: #13151a;
        color: ;
    }
""")
setTheme(Theme.DARK)

if __name__ == "__main__":
    win = Window()
    app.exec()


