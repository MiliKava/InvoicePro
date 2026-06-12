import os
import sys
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QWidget, QFrame
)
from PyQt5.QtCore import Qt
import re


class EditCustomerWindow(QDialog):
    def __init__(self, customer, customers_collection, refresh_callback):
        super().__init__()
        self.customer = customer
        self.customers_collection = customers_collection
        self.refresh_callback = refresh_callback

        self.setWindowTitle("Edit Customer Details")
        self.setMinimumSize(500, 520)
        self.setObjectName("EditCustomerDialog")
        self.setStyleSheet("""
            #EditCustomerDialog {
                background-color: #f0f4f8;
            }
        """)

        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        outer.setSpacing(20)

        # ── Header ──────────────────────────────────────────────────────
        header = QLabel("Edit Customer Details")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                color: #1a202c;
                font-size: 22px;
                font-weight: bold;
                padding-bottom: 4px;
                background: none;
            }
        """)
        outer.addWidget(header)

        # Thin divider
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #e2e8f0;")
        outer.addWidget(line)

        # ── Card container ───────────────────────────────────────────────
        card = QWidget()
        card.setObjectName("EditCard")
        card.setStyleSheet("""
            #EditCard {
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 14px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 28, 28, 28)
        card_layout.setSpacing(14)

        # ── Fields ──────────────────────────────────────────────────────
        self.name_input    = self._field(card_layout, "👤  Customer Name", customer_value=self.customer.get("customer_name", ""))
        self.phone_input   = self._field(card_layout, "📞  Phone",          customer_value=self.customer.get("phone", ""))
        self.email_input   = self._field(card_layout, "✉️  Email",          customer_value=self.customer.get("email", ""))
        self.gstin_input   = self._field(card_layout, "🏷️  GSTIN",          customer_value=self.customer.get("gstin", ""))
        self.address_input = self._field(card_layout, "📍  Address",        customer_value=self.customer.get("address", ""))

        outer.addWidget(card)

        # ── Buttons ─────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(14)

        cancel_btn = QPushButton("✖  Cancel")
        cancel_btn.setStyleSheet(self._btn_style("danger"))
        cancel_btn.setMinimumHeight(44)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.close)

        save_btn = QPushButton("💾  Save Changes")
        save_btn.setStyleSheet(self._btn_style("success"))
        save_btn.setMinimumHeight(44)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self.save_changes)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        outer.addLayout(btn_row)

    # ── helpers ──────────────────────────────────────────────────────────

    def _field(self, parent_layout, label_text, customer_value=""):
        """Render a label-above-input field and return the QLineEdit."""
        wrapper = QWidget()
        wrapper.setStyleSheet("background: transparent;")
        col = QVBoxLayout(wrapper)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(5)

        lbl = QLabel(label_text)
        lbl.setStyleSheet("""
            QLabel {
                color: #64748b;
                font-size: 12px;
                font-weight: 600;
                background: transparent;
                letter-spacing: 0.5px;
            }
        """)
        col.addWidget(lbl)

        inp = QLineEdit(customer_value)
        inp.setMinimumHeight(40)
        inp.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                color: #2d3748;
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 14px;
                selection-background-color: #0d9488;
            }
            QLineEdit:focus {
                border-color: #0d9488;
            }
        """)
        col.addWidget(inp)

        parent_layout.addWidget(wrapper)
        return inp

    def _btn_style(self, role):
        palettes = {
            "success": ("#10b981", "#059669", "#047857"),
            "danger":  ("#f43f5e", "#e11d48", "#be123c"),
        }
        bg, hov, prs = palettes.get(role, palettes["success"])
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {bg},stop:1 {hov});
                border: 1px solid {hov};
                border-radius: 8px;
                color: #ffffff;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 20px;
            }}
            QPushButton:hover {{
                background: {hov};
            }}
            QPushButton:pressed {{
                background: {prs};
            }}
        """

    # ── logic (unchanged) ────────────────────────────────────────────────

    def save_changes(self):
        new_data = {
            "customer_name": self.name_input.text().strip(),
            "phone":         self.phone_input.text().strip(),
            "email":         self.email_input.text().strip(),
            "gstin":         self.gstin_input.text().strip(),
            "address":       self.address_input.text().strip(),
        }

        if not new_data["customer_name"]:
            QMessageBox.warning(self, "Validation Error", "Customer name cannot be empty.")
            return

        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, new_data["email"]):
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address.")
            return
            
        phone_regex = r'^\+?[\d\s-]{10,15}$'
        if not re.match(phone_regex, new_data["phone"]):
            QMessageBox.warning(self, "Validation Error", "Please enter a valid phone number (10-15 digits).")
            return

        self.customers_collection.update_one({"_id": self.customer["_id"]}, {"$set": new_data})
        QMessageBox.information(self, "✅ Success", "Customer details updated successfully.")
        self.refresh_callback()
        self.close()
