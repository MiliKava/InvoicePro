from PyQt5.QtWidgets import QPushButton, QLineEdit, QLabel, QGroupBox, QFrame, QVBoxLayout
from PyQt5.QtGui import QFont, QPainter, QBrush, QColor, QPen
from PyQt5.QtCore import Qt, pyqtSignal


class ModernButton(QPushButton):
    def __init__(self, text, icon="", color="primary"):
        super().__init__(text)
        self.setMinimumHeight(45)
        self.setCursor(Qt.PointingHandCursor)

        colors = {
            "primary": {
                "bg":      "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0d9488, stop:1 #0f766e)",
                "hover":   "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #14b8a6, stop:1 #0d9488)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0f766e, stop:1 #115e59)",
                "border":  "#0f766e",
                "text":    "#ffffff"
            },
            "success": {
                "bg":      "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669)",
                "hover":   "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #34d399, stop:1 #10b981)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #059669, stop:1 #047857)",
                "border":  "#059669",
                "text":    "#ffffff"
            },
            "danger": {
                "bg":      "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f43f5e, stop:1 #e11d48)",
                "hover":   "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #fb7185, stop:1 #f43f5e)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e11d48, stop:1 #be123c)",
                "border":  "#e11d48",
                "text":    "#ffffff"
            },
            "warning": {
                "bg":      "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f59e0b, stop:1 #d97706)",
                "hover":   "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #fbbf24, stop:1 #f59e0b)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d97706, stop:1 #b45309)",
                "border":  "#d97706",
                "text":    "#ffffff"
            }
        }

        scheme = colors.get(color, colors["primary"])

        self.setStyleSheet(f"""
            QPushButton {{
                background: {scheme["bg"]};
                border: 1px solid {scheme["border"]};
                border-radius: 8px;
                color: {scheme["text"]};
                font-size: 14px;
                font-weight: bold;
                padding: 4px 10px;
                margin: 2px;
            }}
            QPushButton:hover {{
                background: {scheme["hover"]};
            }}
            QPushButton:pressed {{
                background: {scheme["pressed"]};
            }}
        """)


class ModernLineEdit(QLineEdit):
    def __init__(self, placeholder=""):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(45)
        self.setStyleSheet("""
            QLineEdit {
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 16px;
                font-size: 14px;
                background-color: #ffffff;
                color: #2d3748;
                selection-background-color: #0d9488;
                selection-color: white;
            }
            QLineEdit:focus {
                border: 1.5px solid #0d9488;
            }
            QLineEdit:hover {
                border-color: #94a3b8;
            }
            QLineEdit::placeholder {
                color: #94a3b8;
            }
        """)


class ModernLabel(QLabel):
    def __init__(self, text, style="normal"):
        super().__init__(text)

        styles = {
            "title":    "font-size: 26px; font-weight: bold; color: #1a202c; margin: 12px 0;",
            "subtitle": "font-size: 16px; font-weight: 600; color: #4a5568; margin: 8px 0;",
            "normal":   "font-size: 14px; color: #4a5568; margin: 6px 0; font-weight: 600;",
            "small":    "font-size: 12px; color: #718096; margin: 4px 0;"
        }

        self.setStyleSheet(styles.get(style, styles["normal"]))


class ModernGroupBox(QGroupBox):
    def __init__(self, title=""):
        super().__init__(title)
        self.setStyleSheet("""
            QGroupBox {
                font-size: 14px;
                font-weight: bold;
                color: #2d3748;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
                margin: 20px 5px 12px 5px;
                padding: 20px 12px 12px 12px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 4px 12px;
                background-color: #0d9488;
                color: #ffffff;
                border-radius: 6px;
                font-weight: bold;
            }
        """)


class IconButton(QPushButton):
    """Custom button with circular icon background"""

    def __init__(self, icon_text, color, parent=None):
        super().__init__(parent)
        self.icon_text = icon_text
        self.color = color
        self.setFixedSize(80, 80)
        self.setStyleSheet("""
            QPushButton {
                border: none;
                background: transparent;
                font-size: 24px;
                font-weight: bold;
                color: white;
            }
        """)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setBrush(QBrush(QColor(self.color)))
        painter.setPen(QPen(Qt.NoPen))
        painter.drawEllipse(0, 0, 80, 80)

        painter.setPen(QPen(QColor("white")))
        painter.setFont(QFont("Arial", 24, QFont.Bold))
        painter.drawText(self.rect(), Qt.AlignCenter, self.icon_text)


class FunctionCard(QFrame):
    """Custom card widget for each function"""

    clicked = pyqtSignal(str)

    def __init__(self, title, description, button_text, icon_text, icon_color):
        super().__init__()
        self.title = title
        self.button_text = button_text
        self.setupUI(title, description, button_text, icon_text, icon_color)

    def setupUI(self, title, description, button_text, icon_text, icon_color):
        self.setFrameStyle(QFrame.StyledPanel)
        self.setMinimumSize(280, 300)
        self.setMaximumSize(320, 350)
        self.setStyleSheet(f"""
            FunctionCard {{
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 14px;
            }}
            FunctionCard:hover {{
                border: 1.5px solid {icon_color};
            }}
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        icon_btn = IconButton(icon_text, icon_color)
        icon_btn.setEnabled(False)
        layout.addWidget(icon_btn, alignment=Qt.AlignCenter)

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title_label.setStyleSheet("""
            QLabel {
                color: #1a202c;
                background: transparent;
                border: none;
                margin: 8px 0px;
            }
        """)
        layout.addWidget(title_label)

        desc_label = QLabel(description)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        desc_label.setFont(QFont("Segoe UI", 11))
        desc_label.setStyleSheet("""
            QLabel {
                color: #718096;
                background: transparent;
                border: none;
                margin-bottom: 12px;
            }
        """)
        layout.addWidget(desc_label)

        access_btn = QPushButton(button_text)
        access_btn.setFont(QFont("Segoe UI", 11))
        access_btn.setMinimumHeight(40)
        access_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px 18px;
                color: #2d3748;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {icon_color};
                border-color: {icon_color};
                color: white;
            }}
            QPushButton:pressed {{
                background-color: {icon_color};
                opacity: 0.8;
            }}
        """)
        access_btn.clicked.connect(lambda: self.clicked.emit(self.title))
        layout.addWidget(access_btn)

        self.setLayout(layout)
