import os
import json
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QPlainTextEdit, QLineEdit, QFormLayout, QTextEdit, QScrollArea
)
from PyQt5.QtCore import Qt
from src.services.pdf_service import generate_invoice_pdf

class EditTemplateWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Template Settings")
        self.setGeometry(250, 150, 800, 700)
        self.setMinimumSize(600, 500)
        
        self.setObjectName("EditTemplateWindow")
        self.setStyleSheet("""
            #EditTemplateWindow {
                background-color: #f0f4f8;
            }
            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #334155;
            }
            QLineEdit, QTextEdit, QPlainTextEdit {
                background-color: #ffffff;
                color: #1e293b;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
                border: 2px solid #3b82f6;
            }
        """)
        
        self.settings_path = os.path.join("templates", "invoice_settings.json")
        self.settings = {}
        
        self.setup_ui()
        self.load_settings()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header_widget = QWidget()
        header_widget.setStyleSheet("background-color: #ffffff; border-bottom: 1px solid #e2e8f0;")
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel("Invoice Settings")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #0f172a; border: none;")
        desc_label = QLabel("Customize the static text shown on your invoices.")
        desc_label.setStyleSheet("font-size: 13px; color: #64748b; font-weight: normal; border: none;")
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(desc_label)
        main_layout.addWidget(header_widget)

        # Scrollable form area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        form_widget = QWidget()
        form_widget.setStyleSheet("background: transparent;")
        form_layout = QFormLayout(form_widget)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(20)
        form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignTop)

        # Fields
        self.company_name_input = QLineEdit()
        self.company_subtitle_input = QLineEdit()
        
        self.bank_details_input = QTextEdit()
        self.bank_details_input.setFixedHeight(80)
        
        self.terms_conditions_input = QPlainTextEdit()
        self.terms_conditions_input.setFixedHeight(120)
        self.terms_conditions_input.setPlaceholderText("Enter one term per line...")
        
        self.company_gstin_input = QLineEdit()
        self.company_gstin_input.setPlaceholderText("e.g. 24AAAAA0000A1Z5")
        
        self.auth_company_input = QLineEdit()
        self.auth_label_input = QLineEdit()
        
        form_layout.addRow("Company Name:", self.company_name_input)
        form_layout.addRow("Tagline/Subtitle:", self.company_subtitle_input)
        form_layout.addRow("Bank Details:", self.bank_details_input)
        form_layout.addRow("Terms & Conditions:\n(One per line)", self.terms_conditions_input)
        form_layout.addRow("Company GSTIN\n(For Tax Calc):", self.company_gstin_input)
        form_layout.addRow("Signatory Company:", self.auth_company_input)
        form_layout.addRow("Signatory Title:", self.auth_label_input)

        scroll_area.setWidget(form_widget)
        main_layout.addWidget(scroll_area)

        # Footer Buttons
        footer_widget = QWidget()
        footer_widget.setStyleSheet("background-color: #ffffff; border-top: 1px solid #e2e8f0;")
        btn_layout = QHBoxLayout(footer_widget)
        btn_layout.setContentsMargins(20, 15, 20, 15)
        btn_layout.setSpacing(15)
        
        self.preview_btn = QPushButton("Preview PDF")
        self.preview_btn.setStyleSheet(self.get_button_style("primary"))
        self.preview_btn.clicked.connect(self.preview_invoice)
        
        self.save_btn = QPushButton("Save Settings")
        self.save_btn.setStyleSheet(self.get_button_style("success"))
        self.save_btn.clicked.connect(self.save_settings)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.preview_btn)
        btn_layout.addWidget(self.save_btn)
        
        main_layout.addWidget(footer_widget)

    def get_button_style(self, role):
        colors = {
            "success": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #34d399, stop:1 #10b981)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #059669, stop:1 #047857)",
                "border": "#059669"
            },
            "primary": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3b82f6, stop:1 #2563eb)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #60a5fa, stop:1 #3b82f6)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2563eb, stop:1 #1d4ed8)",
                "border": "#2563eb"
            }
        }
        c = colors.get(role, colors["success"])
        return f"""
            QPushButton {{
                background: {c["bg"]};
                border: 1px solid {c["border"]};
                color: #ffffff;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: {c["hover"]}; }}
            QPushButton:pressed {{ background: {c["pressed"]}; }}
        """

    def load_settings(self):
        try:
            if os.path.exists(self.settings_path):
                with open(self.settings_path, 'r', encoding='utf-8') as f:
                    self.settings = json.load(f)
            
            self.company_name_input.setText(self.settings.get("company_name", ""))
            self.company_subtitle_input.setText(self.settings.get("company_subtitle", ""))
            self.company_gstin_input.setText(self.settings.get("company_gstin", ""))
            self.bank_details_input.setPlainText(self.settings.get("bank_details", ""))
            
            terms = self.settings.get("terms_conditions", [])
            self.terms_conditions_input.setPlainText("\n".join(terms))
            
            self.auth_company_input.setText(self.settings.get("auth_signatory_company", ""))
            self.auth_label_input.setText(self.settings.get("auth_signatory_label", ""))
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load settings:\n{e}")

    def save_settings(self):
        try:
            terms = [t.strip() for t in self.terms_conditions_input.toPlainText().split('\n') if t.strip()]
            
            self.settings = {
                "company_name": self.company_name_input.text(),
                "company_subtitle": self.company_subtitle_input.text(),
                "company_gstin": self.company_gstin_input.text().upper(),
                "bank_details": self.bank_details_input.toPlainText(),
                "terms_conditions": terms,
                "auth_signatory_company": self.auth_company_input.text(),
                "auth_signatory_label": self.auth_label_input.text()
            }
            
            os.makedirs(os.path.dirname(self.settings_path), exist_ok=True)
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4)
            
            QMessageBox.information(self, "Success", "Settings saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save settings:\n{e}")

    def preview_invoice(self):
        # Save before previewing so the latest settings are used
        self.save_settings()
        
        dummy_record = {
            "customer_name": "Preview Customer",
            "customer_address": "123 Preview St, City, State 123456",
            "customer_phone": "9876543210",
            "customer_gstin": "22AAAAA0000A1Z5",
            "invoice_no": "PREV-001",
            "items": [
                {"product_name": "Sample Product 1", "quantity": 10, "price": 150.0},
                {"product_name": "Sample Product 2", "quantity": 5, "price": 80.0}
            ],
            "challan_no": "CH-101",
            "po_no": "PO-202",
            "lr_no": "LR-303",
            "vehicle_no": "GJ-01-XX-1234",
            "payment_terms": "15 Days",
            "timestamp": datetime.now()
        }
        
        try:
            pdf_path = generate_invoice_pdf(dummy_record)
            
            # Open PDF in default viewer
            if os.name == 'nt':
                os.startfile(pdf_path)
            else:
                import subprocess
                opener = "open" if sys.platform == "darwin" else "xdg-open"
                subprocess.call([opener, pdf_path])
                
        except Exception as e:
            QMessageBox.critical(self, "Preview Error", f"Failed to generate preview:\n{e}")
