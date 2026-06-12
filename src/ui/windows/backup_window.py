import os
import sys
from datetime import datetime, timedelta
# pyrefly: ignore [missing-import]
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDateEdit, QCheckBox,
    QPushButton, QMessageBox, QFrame
)
# pyrefly: ignore [missing-import]
from PyQt5.QtCore import Qt, QDate, pyqtSignal


class BackupWindow(QWidget):
    # Signal to notify when backup is completed
    backup_completed = pyqtSignal()

    def __init__(self, customers_collection, orders_collection, is_reset_backup=False):
        super().__init__()
        self.customers_collection = customers_collection
        self.orders_collection = orders_collection
        self.is_reset_backup = is_reset_backup

        self.setWindowTitle("Data Backup")
        self.setGeometry(600, 200, 620, 540)
        self.setMinimumSize(580, 500)
        self.setObjectName("BackupWindow")
        self.setStyleSheet("""
            #BackupWindow {
                background-color: #f0f4f8;
            }
        """)

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 28, 28, 28)
        main_layout.setSpacing(20)

        # ── Header ──────────────────────────────────────────────────────
        header = QLabel("Data Backup")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                color: #1a202c;
                font-size: 26px;
                font-weight: bold;
                background: none;
                margin-bottom: 4px;
            }
        """)
        main_layout.addWidget(header)

        sub = QLabel("Export customer and order data to an Excel file")
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color: #718096; font-size: 13px; background: none;")
        main_layout.addWidget(sub)

        # Thin divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("color: #334155; margin: 4px 0;")
        main_layout.addWidget(divider)

        # ── Main card ───────────────────────────────────────────────────
        card = QWidget()
        card.setObjectName("BackupCard")
        card.setStyleSheet("""
            #BackupCard {
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 16px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 28, 32, 28)
        card_layout.setSpacing(20)

        # ── Date range section ───────────────────────────────────────────
        date_section_label = QLabel("Date Range")
        date_section_label.setStyleSheet("""
            QLabel {
                color: #0d9488;
                font-size: 13px;
                font-weight: 700;
                letter-spacing: 0.8px;
                background: none;
            }
        """)
        card_layout.addWidget(date_section_label)

        date_row = QHBoxLayout()
        date_row.setSpacing(16)

        from_container = self.create_date_field("From Date")
        self.from_date = from_container.findChild(QDateEdit)
        date_row.addWidget(from_container)

        to_container = self.create_date_field("To Date")
        self.to_date = to_container.findChild(QDateEdit)
        date_row.addWidget(to_container)

        # Defaults
        today = QDate.currentDate()
        self.from_date.setDate(today.addDays(-30))
        self.to_date.setDate(today)

        card_layout.addLayout(date_row)

        card_layout.addSpacing(150)

        self.backup_customers = QCheckBox("  Customer Data")
        # ── Backup options ───────────────────────────────────────────────
        # options_label = QLabel("Backup Options")
        # options_label.setStyleSheet("""
        #     QLabel {
        #         color: #0d9488;
        #         font-size: 13px;
        #         font-weight: 700;
        #         letter-spacing: 0.8px;
        #         background: none;
        #     }
        # """)
        # card_layout.addWidget(options_label)

        checkbox_style = """
            QCheckBox {
                color: #2d3748;
                font-size: 14px;
                font-weight: 500;
                background: none;
                spacing: 10px;
                padding: 6px 0;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 1.5px solid #cbd5e0;
                border-radius: 4px;
                background: #ffffff;
            }
            QCheckBox::indicator:checked {
                background-color: #0d9488;
                border-color: #0d9488;
            }
            QCheckBox::indicator:hover {
                border-color: #0d9488;
            }
        """

        self.backup_customers = QCheckBox("  Customer Data")
        self.backup_customers.setChecked(True)
        self.backup_customers.setStyleSheet(checkbox_style)
        card_layout.addWidget(self.backup_customers)

        self.backup_orders = QCheckBox("  Order Records")
        self.backup_orders.setChecked(True)
        self.backup_orders.setStyleSheet(checkbox_style)
        card_layout.addWidget(self.backup_orders)

        # ── Status label ─────────────────────────────────────────────────
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                font-weight: bold;
                padding: 8px;
                border-radius: 8px;
                background: none;
                color: transparent;
            }
        """)
        card_layout.addWidget(self.status_label)

        main_layout.addWidget(card)

        # ── Action buttons ───────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(14)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setMinimumHeight(46)
        self.cancel_button.setCursor(Qt.PointingHandCursor)
        self.cancel_button.setStyleSheet(self._btn_style("danger"))
        self.cancel_button.clicked.connect(self.close)

        self.backup_button = QPushButton("Create Backup")
        self.backup_button.setMinimumHeight(46)
        self.backup_button.setCursor(Qt.PointingHandCursor)
        self.backup_button.setStyleSheet(self._btn_style("success"))
        self.backup_button.clicked.connect(self.create_backup)

        btn_row.addWidget(self.cancel_button)
        btn_row.addWidget(self.backup_button)
        main_layout.addLayout(btn_row)

    # ── Widget builders ──────────────────────────────────────────────────

    def create_date_field(self, label_text):
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        container.setMinimumHeight(75)
        col = QVBoxLayout(container)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(6)

        lbl = QLabel(label_text)
        lbl.setStyleSheet("""
            QLabel {
                color: #94a3b8;
                font-size: 12px;
                font-weight: 600;
                background: transparent;
            }
        """)
        col.addWidget(lbl)

        date_edit = QDateEdit()
        date_edit.setCalendarPopup(True)
        date_edit.setDate(QDate.currentDate())
        date_edit.setDisplayFormat("dd/MM/yyyy")
        date_edit.setMinimumHeight(42)
        date_edit.setStyleSheet("""
            QDateEdit {
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px 14px;
                font-size: 14px;
                background-color: #ffffff;
                color: #2d3748;
            }
            QDateEdit:focus {
                border-color: #0d9488;
            }
            QDateEdit::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 30px;
                border-left: 1.5px solid #e2e8f0;
                background-color: #f8fafc;
                border-radius: 0 8px 8px 0;
            }
            QDateEdit::down-arrow {
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 7px solid #64748b;
                margin: 0 6px;
            }
        """)
        col.addWidget(date_edit)
        return container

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
                border-radius: 9px;
                color: #f8fafc;
                font-size: 14px;
                font-weight: bold;
                padding: 10px 24px;
            }}
            QPushButton:hover {{
                background: {hov};
            }}
            QPushButton:pressed {{
                background: {prs};
            }}
        """

    # ── Logic (unchanged) ────────────────────────────────────────────────

    def create_backup(self):
        if not (self.backup_customers.isChecked() or self.backup_orders.isChecked()):
            self.set_status("⚠️ Please select at least one backup option.", error=True)
            return

        from_date = self.from_date.date().toPyDate()
        to_date   = self.to_date.date().toPyDate()

        if from_date > to_date:
            self.set_status("⚠️ From date cannot be later than To date.", error=True)
            return

        try:
            import pandas as pd

            filename = f"backup_{from_date.strftime('%d%m%Y')}_to_{to_date.strftime('%d%m%Y')}.xlsx"

            start_datetime = datetime.combine(from_date, datetime.min.time())
            end_datetime   = datetime.combine(to_date,   datetime.max.time())

            with pd.ExcelWriter(filename, engine='openpyxl') as writer:

                if self.backup_customers.isChecked():
                    customers_data = list(self.customers_collection.find({
                        "created_date": {"$gte": start_datetime, "$lte": end_datetime}
                    }))
                    if customers_data:
                        df = pd.DataFrame(customers_data)
                        if '_id' in df.columns:
                            df = df.drop('_id', axis=1)
                        df.to_excel(writer, sheet_name='Customers', index=False)
                        self.set_status(f"✅ Found {len(customers_data)} customers in date range.", error=False)
                    else:
                        pd.DataFrame(columns=['customer_name', 'email', 'phone', 'address', 'gstin', 'created_date']
                                     ).to_excel(writer, sheet_name='Customers', index=False)

                if self.backup_orders.isChecked():
                    orders_data = list(self.orders_collection.find({
                        "timestamp": {"$gte": start_datetime, "$lte": end_datetime}
                    }))
                    if orders_data:
                        flattened = []
                        for order in orders_data:
                            base = {
                                'customer_name':    order.get('customer_name', ''),
                                'customer_email':   order.get('customer_email', ''),
                                'customer_phone':   order.get('customer_phone', ''),
                                'customer_address': order.get('customer_address', ''),
                                'customer_gstin':   order.get('customer_gstin', ''),
                                'invoice_no':       order.get('invoice_no', ''),
                                'invoice_date':     order.get('invoice_date', ''),
                                'challan_no':       order.get('challan_no', ''),
                                'challan_date':     order.get('challan_date', ''),
                                'po_no':            order.get('po_no', ''),
                                'po_date':          order.get('po_date', ''),
                                'lr_no':            order.get('lr_no', ''),
                                'lr_date':          order.get('lr_date', ''),
                                'vehicle_no':       order.get('vehicle_no', ''),
                                'supply_date':      order.get('supply_date', ''),
                                'delivery_address': order.get('delivery_address', ''),
                                'payment_terms':    order.get('payment_terms', ''),
                                'timestamp':        order.get('timestamp', ''),
                            }
                            if 'items' in order and order['items']:
                                for item in order['items']:
                                    row = dict(base)
                                    row.update({
                                        'product_name': item.get('product_name', ''),
                                        'quantity':     item.get('quantity', 0),
                                        'price':        item.get('price', 0),
                                        'total_amount': item.get('quantity', 0) * item.get('price', 0),
                                    })
                                    flattened.append(row)
                            else:
                                base.update({
                                    'product_name': order.get('product_name', ''),
                                    'quantity':     order.get('quantity', 0),
                                    'price':        order.get('price', 0),
                                    'total_amount': order.get('quantity', 0) * order.get('price', 0),
                                })
                                flattened.append(base)
                        if flattened:
                            pd.DataFrame(flattened).to_excel(writer, sheet_name='Orders', index=False)
                            self.set_status(f"✅ Found {len(orders_data)} orders in date range.", error=False)
                    else:
                        pd.DataFrame(columns=['customer_name', 'invoice_no', 'product_name', 'quantity', 'price', 'timestamp']
                                     ).to_excel(writer, sheet_name='Orders', index=False)

            QMessageBox.information(
                self, "✅ Backup Created Successfully!",
                f"Backup file created successfully!\n\n📄 File: {filename}\n"
                f"📅 Date Range: {from_date.strftime('%d/%m/%Y')} to {to_date.strftime('%d/%m/%Y')}\n\n"
                "The file has been saved in the application directory."
            )

            if self.is_reset_backup:
                self.backup_completed.emit()

            self.close()

        except ImportError:
            QMessageBox.critical(
                self, "❌ Missing Library",
                "pandas library is required for Excel export.\n\nPlease install it using:\npip install pandas openpyxl"
            )
        except Exception as e:
            self.set_status(f"❌ Error creating backup: {str(e)}", error=True)
            QMessageBox.critical(self, "❌ Backup Failed", f"Failed to create backup file.\n\nError: {str(e)}")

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
                }
            """)
        self.status_label.setText(message)
