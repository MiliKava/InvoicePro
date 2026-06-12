"""
Global Stylesheet — Professional Light Theme
Inspired by modern SaaS invoice dashboards (Invoicer-style):
clean whites, soft card borders, teal/emerald accents, crisp typography.
"""


def get_global_stylesheet() -> str:
    return """
        /* ═══════════════════════════════════════════════════════════
           BASE — windows, dialogs, generic widgets
        ═══════════════════════════════════════════════════════════ */
        QMainWindow, QDialog, QWidget {
            background-color: #f0f4f8;
            color: #1a202c;
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
            font-size: 14px;
        }

        /* ═══════════════════════════════════════════════════════════
           SCROLL AREAS — transparent so cards show through
        ═══════════════════════════════════════════════════════════ */
        QScrollArea {
            background: transparent;
            border: none;
        }
        QScrollArea > QWidget > QWidget {
            background: transparent;
        }

        /* ═══════════════════════════════════════════════════════════
           SCROLLBARS (vertical + horizontal)
        ═══════════════════════════════════════════════════════════ */
        QScrollBar:vertical {
            background: #e2e8f0;
            width: 7px;
            margin: 0;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical {
            background: #a0aec0;
            min-height: 28px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical:hover {
            background: #0d9488;
        }
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {
            height: 0;
            background: none;
        }
        QScrollBar:horizontal {
            background: #e2e8f0;
            height: 7px;
            margin: 0;
            border-radius: 4px;
        }
        QScrollBar::handle:horizontal {
            background: #a0aec0;
            min-width: 28px;
            border-radius: 4px;
        }
        QScrollBar::handle:horizontal:hover {
            background: #0d9488;
        }
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {
            width: 0;
            background: none;
        }

        /* ═══════════════════════════════════════════════════════════
           INPUT FIELDS
        ═══════════════════════════════════════════════════════════ */
        QLineEdit, QTextEdit, QPlainTextEdit {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 8px;
            padding: 8px 12px;
            selection-background-color: #0d9488;
            selection-color: #ffffff;
        }
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
            border-color: #0d9488;
            background-color: #ffffff;
        }
        QLineEdit:hover, QTextEdit:hover, QPlainTextEdit:hover {
            border-color: #94a3b8;
        }
        QLineEdit:read-only {
            background-color: #f1f5f9;
            color: #64748b;
        }
        QLineEdit::placeholder {
            color: #94a3b8;
        }

        /* ═══════════════════════════════════════════════════════════
           COMBO BOX
        ═══════════════════════════════════════════════════════════ */
        QComboBox {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 8px;
            padding: 8px 12px;
            selection-background-color: #0d9488;
        }
        QComboBox:focus {
            border-color: #0d9488;
        }
        QComboBox::drop-down {
            width: 28px;
            border-left: 1px solid #e2e8f0;
            background-color: #f8fafc;
            border-radius: 0 8px 8px 0;
        }
        QComboBox::down-arrow {
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 7px solid #64748b;
            margin: 0 6px;
        }
        QComboBox QAbstractItemView {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            selection-background-color: #0d9488;
            selection-color: #ffffff;
            outline: none;
        }

        /* ═══════════════════════════════════════════════════════════
           DATE EDIT
        ═══════════════════════════════════════════════════════════ */
        QDateEdit {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 8px;
            padding: 8px 12px;
            selection-background-color: #0d9488;
        }
        QDateEdit:focus {
            border-color: #0d9488;
        }
        QDateEdit::drop-down {
            width: 28px;
            border-left: 1px solid #e2e8f0;
            background-color: #f8fafc;
            border-radius: 0 8px 8px 0;
        }
        QDateEdit::down-arrow {
            border-left: 5px solid transparent;
            border-right: 5px solid transparent;
            border-top: 7px solid #64748b;
            margin: 0 6px;
        }

        /* ═══════════════════════════════════════════════════════════
           TABLE WIDGET
        ═══════════════════════════════════════════════════════════ */
        QTableWidget {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 10px;
            gridline-color: #f1f5f9;
            selection-background-color: #e6fffa;
            font-size: 13px;
            alternate-background-color: #f8fafc;
        }
        QTableWidget::item {
            padding: 10px 10px;
            border-bottom: 1px solid #f1f5f9;
            color: #2d3748;
        }
        QTableWidget::item:selected {
            background-color: #e6fffa;
            color: #0f766e;
        }
        QTableWidget::item:hover {
            background-color: #f0fdfa;
        }
        QHeaderView::section {
            background-color: #f8fafc;
            color: #64748b;
            font-weight: 700;
            font-size: 12px;
            letter-spacing: 0.5px;
            padding: 12px 10px;
            border: none;
            border-bottom: 2px solid #e2e8f0;
            text-transform: uppercase;
        }
        QHeaderView {
            background-color: #f8fafc;
        }

        /* ═══════════════════════════════════════════════════════════
           CHECKBOXES
        ═══════════════════════════════════════════════════════════ */
        QCheckBox {
            spacing: 8px;
            color: #2d3748;
        }
        QCheckBox::indicator {
            width: 18px;
            height: 18px;
            border: 1.5px solid #cbd5e0;
            border-radius: 4px;
            background: #ffffff;
        }
        QCheckBox::indicator:hover {
            border-color: #0d9488;
        }
        QCheckBox::indicator:checked {
            background-color: #0d9488;
            border-color: #0d9488;
        }

        /* ═══════════════════════════════════════════════════════════
           PUSHBUTTON (generic fallback)
        ═══════════════════════════════════════════════════════════ */
        QPushButton {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 600;
        }
        QPushButton:hover {
            background-color: #f8fafc;
            border-color: #94a3b8;
        }
        QPushButton:pressed {
            background-color: #f1f5f9;
        }
        QPushButton:disabled {
            background-color: #f8fafc;
            color: #94a3b8;
            border-color: #e2e8f0;
        }

        /* ═══════════════════════════════════════════════════════════
           LABELS (generic)
        ═══════════════════════════════════════════════════════════ */
        QLabel {
            color: #2d3748;
            background: transparent;
        }

        /* ═══════════════════════════════════════════════════════════
           MESSAGE BOXES
        ═══════════════════════════════════════════════════════════ */
        QMessageBox {
            background-color: #ffffff;
            color: #2d3748;
        }
        QMessageBox QLabel {
            color: #2d3748;
            font-size: 14px;
        }
        QMessageBox QPushButton {
            background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 #0d9488,stop:1 #0f766e);
            color: #ffffff;
            border: 1px solid #0f766e;
            border-radius: 7px;
            padding: 7px 20px;
            font-weight: bold;
            min-width: 80px;
        }
        QMessageBox QPushButton:hover {
            background: #14b8a6;
        }

        /* ═══════════════════════════════════════════════════════════
           INPUT DIALOG
        ═══════════════════════════════════════════════════════════ */
        QInputDialog {
            background-color: #ffffff;
            color: #2d3748;
        }
        QInputDialog QLabel {
            color: #2d3748;
        }
        QInputDialog QLineEdit {
            background-color: #f8fafc;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 6px;
        }

        /* ═══════════════════════════════════════════════════════════
           CALENDAR WIDGET (date picker popup)
        ═══════════════════════════════════════════════════════════ */
        QCalendarWidget {
            background-color: #ffffff;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
        }
        QCalendarWidget QWidget {
            background-color: #ffffff;
            color: #2d3748;
        }
        QCalendarWidget QAbstractItemView:enabled {
            background-color: #ffffff;
            color: #2d3748;
            selection-background-color: #0d9488;
            selection-color: #ffffff;
        }
        QCalendarWidget QAbstractItemView:disabled {
            color: #94a3b8;
        }
        QCalendarWidget QToolButton {
            background-color: #f8fafc;
            color: #2d3748;
            border: none;
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: bold;
        }
        QCalendarWidget QToolButton:hover {
            background-color: #0d9488;
            color: #ffffff;
        }
        QCalendarWidget QMenu {
            background-color: #ffffff;
            color: #2d3748;
        }
        QCalendarWidget QSpinBox {
            background-color: #f8fafc;
            color: #2d3748;
            border: 1.5px solid #e2e8f0;
            border-radius: 4px;
        }
        QCalendarWidget QWidget#qt_calendar_navigationbar {
            background-color: #f8fafc;
            padding: 4px;
        }

        /* ═══════════════════════════════════════════════════════════
           TOOLTIP
        ═══════════════════════════════════════════════════════════ */
        QToolTip {
            background-color: #1a202c;
            color: #f8fafc;
            border: none;
            border-radius: 5px;
            padding: 4px 8px;
            font-size: 13px;
        }

        /* ═══════════════════════════════════════════════════════════
           FRAME (generic separators / panels)
        ═══════════════════════════════════════════════════════════ */
        QFrame[frameShape="4"],   /* HLine */
        QFrame[frameShape="5"] {  /* VLine */
            color: #e2e8f0;
        }
    """