import os
import sys
import re
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QScrollArea, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class AddCustomerWindow(QWidget):
    def __init__(self, customers_collection):
        super().__init__()
        self.customers_collection = customers_collection
        self.setWindowTitle("Add New Customer")
        self.setGeometry(400, 100, 780, 680)
        self.setMinimumSize(680, 580)
        self.setObjectName("AddCustomerWindow")
        self.setStyleSheet("""
            #AddCustomerWindow {
                background-color: #f0f4f8;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        self.setup_ui()

    # ─────────────────────────────────────────────────────────────────────
    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── TOP HEADER BAR ────────────────────────────────────────────────
        header_bar = QWidget()
        header_bar.setObjectName("HeaderBar")
        header_bar.setFixedHeight(72)
        header_bar.setStyleSheet("""
            #HeaderBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e2e8f0;
            }
        """)
        hb_layout = QHBoxLayout(header_bar)
        hb_layout.setContentsMargins(32, 0, 32, 0)

        icon_lbl = QLabel("")
        icon_lbl.setFixedSize(0, 0)

        title_col = QVBoxLayout()
        title_col.setSpacing(1)
        page_title = QLabel("Add New Customer")
        page_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a202c; background: transparent; border: none;")
        page_sub   = QLabel("Fill in the customer details below")
        page_sub.setStyleSheet("font-size: 12px; color: #718096; background: transparent; border: none;")
        title_col.addWidget(page_title)
        title_col.addWidget(page_sub)

        hb_layout.addWidget(icon_lbl)
        hb_layout.addSpacing(12)
        hb_layout.addLayout(title_col)
        hb_layout.addStretch()

        root.addWidget(header_bar)

        # ── SCROLLABLE BODY ───────────────────────────────────────────────
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        body_widget = QWidget()
        body_widget.setStyleSheet("background: transparent;")
        body_layout = QVBoxLayout(body_widget)
        body_layout.setContentsMargins(32, 28, 32, 28)
        body_layout.setSpacing(20)

        # ── FORM CARD ─────────────────────────────────────────────────────
        card = QWidget()
        card.setObjectName("FormCard")
        card.setStyleSheet("""
            #FormCard {
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 14px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 28, 32, 28)
        card_layout.setSpacing(0)

        # Section label inside card
        section_lbl = QLabel("Customer Information")
        section_lbl.setStyleSheet("""
            QLabel {
                color: #0d9488;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1px;
                background: transparent;
                padding-bottom: 16px;
            }
        """)
        card_layout.addWidget(section_lbl)

        # ── FIELD GRID (2 columns) ─────────────────────────────────────────
        # Row 1: Name | Email
        row1 = QHBoxLayout()
        row1.setSpacing(20)
        name_w = self._field_block("Customer Name", "Enter full customer name", required=True)
        self.name_input = name_w.findChild(QLineEdit)
        email_w = self._field_block("Email Address", "Enter email address", required=True)
        self.email_input = email_w.findChild(QLineEdit)
        row1.addWidget(name_w)
        row1.addWidget(email_w)
        card_layout.addLayout(row1)
        card_layout.addSpacing(16)

        # Row 2: Phone | GSTIN
        row2 = QHBoxLayout()
        row2.setSpacing(20)
        phone_w = self._field_block("Phone Number", "Enter phone number", required=True)
        self.phone_input = phone_w.findChild(QLineEdit)
        gstin_w = self._field_block("GSTIN Number", "Enter GSTIN (optional)", required=False)
        self.gstin_input = gstin_w.findChild(QLineEdit)
        row2.addWidget(phone_w)
        row2.addWidget(gstin_w)
        card_layout.addLayout(row2)
        card_layout.addSpacing(16)

        # Row 3: Address (full width)
        address_w = self._field_block("Address", "Enter complete address", required=True)
        self.address_input = address_w.findChild(QLineEdit)
        card_layout.addWidget(address_w)
        card_layout.addSpacing(28)

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color: #334155;")
        card_layout.addWidget(div)
        card_layout.addSpacing(20)

        # ── STATUS LABEL ──────────────────────────────────────────────────
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("background: transparent; color: transparent;")
        card_layout.addWidget(self.status_label)

        # ── ACTION BUTTONS ────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(14)
        btn_row.addStretch()

        self.clear_button = QPushButton("Clear Form")
        self.clear_button.setMinimumSize(150, 44)
        self.clear_button.setCursor(Qt.PointingHandCursor)
        self.clear_button.setStyleSheet(self._btn_style("warning"))
        self.clear_button.clicked.connect(self.clear_form)

        self.save_button = QPushButton("Save Customer")
        self.save_button.setMinimumSize(180, 44)
        self.save_button.setCursor(Qt.PointingHandCursor)
        self.save_button.setStyleSheet(self._btn_style("success"))
        self.save_button.clicked.connect(self.save_customer)

        btn_row.addWidget(self.clear_button)
        btn_row.addWidget(self.save_button)
        card_layout.addLayout(btn_row)

        body_layout.addWidget(card)
        body_layout.addStretch()

        scroll.setWidget(body_widget)
        root.addWidget(scroll)

    # ─────────────────────────────────────────────────────────────────────
    def _field_block(self, label_text, placeholder, required=False):
        """Label-above-input field block."""
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        wrapper.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        col = QVBoxLayout(wrapper)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)

        lbl_text = f"{label_text}{'  *' if required else ''}"
        lbl = QLabel(lbl_text)
        lbl.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 0.4px;
                background: transparent;
            }
        """)
        col.addWidget(lbl)

        inp = QLineEdit()
        inp.setPlaceholderText(placeholder)
        inp.setMinimumHeight(42)
        inp.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                color: #2d3748;
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 9px 14px;
                font-size: 14px;
                selection-background-color: #0d9488;
            }
            QLineEdit:focus {
                border-color: #0d9488;
            }
            QLineEdit:hover {
                border-color: #94a3b8;
            }
            QLineEdit::placeholder {
                color: #94a3b8;
            }
        """)
        col.addWidget(inp)

        return wrapper

    def _btn_style(self, role):
        palettes = {
            "success": ("#10b981", "#059669", "#047857", "#059669"),
            "warning": ("#f59e0b", "#d97706", "#b45309", "#d97706"),
        }
        bg, hov, prs, bdr = palettes.get(role, palettes["success"])
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {bg},stop:1 {hov});
                border: 1px solid {bdr};
                border-radius: 8px;
                color: #ffffff;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 22px;
            }}
            QPushButton:hover {{
                background: {hov};
            }}
            QPushButton:pressed {{
                background: {prs};
            }}
        """

    # ─────────────────────────────────────────────────────────────────────
    # Logic (unchanged)
    # ─────────────────────────────────────────────────────────────────────
    def validate_inputs(self):
        name    = self.name_input.text().strip()
        email   = self.email_input.text().strip()
        phone   = self.phone_input.text().strip()
        address = self.address_input.text().strip()
        gstin   = self.gstin_input.text().strip()

        if not name:
            self.set_status("⚠️ Please enter customer name.", error=True)
            return None
        if not email:
            self.set_status("⚠️ Please enter email address.", error=True)
            return None
        if not phone:
            self.set_status("⚠️ Please enter phone number.", error=True)
            return None
        if not address:
            self.set_status("⚠️ Please enter address.", error=True)
            return None

        # Validation
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, email):
            self.set_status("⚠️ Please enter a valid email address.", error=True)
            return None
            
        phone_regex = r'^\+?[\d\s-]{10,15}$'
        if not re.match(phone_regex, phone):
            self.set_status("⚠️ Please enter a valid phone number (10-15 digits).", error=True)
            return None

        existing = self.customers_collection.find_one({"customer_name": name})
        if existing:
            self.set_status("⚠️ Customer with this name already exists.", error=True)
            return None

        return {
            "customer_name": name,
            "email":         email,
            "phone":         phone,
            "address":       address,
            "gstin":         gstin,
            "created_date":  datetime.now(),
        }

    def save_customer(self):
        customer_data = self.validate_inputs()
        if not customer_data:
            return
        try:
            self.customers_collection.insert_one(customer_data)
            self.set_status("✅ Customer saved successfully!", error=False)
            QMessageBox.information(self, "✅ Success!", "Customer has been added successfully!")
            self.clear_form()
        except Exception as e:
            self.set_status(f"❌ Error saving customer: {str(e)}", error=True)

    def clear_form(self):
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.address_input.clear()
        self.gstin_input.clear()
        self.status_label.clear()
        self.status_label.setStyleSheet("background: transparent; color: transparent;")

    def set_status(self, message, error=False):
        if error:
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #f43f5e;
                    background-color: rgba(244, 63, 94, 0.1);
                    border: 1px solid #f43f5e;
                    border-radius: 8px;
                    padding: 10px;
                    font-weight: bold;
                    font-size: 13px;
                }
            """)
        else:
            self.status_label.setStyleSheet("""
                QLabel {
                    color: #10b981;
                    background-color: rgba(16, 185, 129, 0.1);
                    border: 1px solid #10b981;
                    border-radius: 8px;
                    padding: 10px;
                    font-weight: bold;
                    font-size: 13px;
                }
            """)
        self.status_label.setText(message)
