import os
import sys
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QMessageBox, QFormLayout, QDoubleSpinBox, QComboBox, QPushButton
)
from PyQt5.QtCore import Qt, QTimer
from src.helpers import sanitize_filename, is_float, is_int
from src.services.pdf_service import generate_invoice_pdf
from src.ui.widgets import ModernButton, ModernLabel, ModernLineEdit
from src.ui.windows.login_dialog import AdminLoginDialog

class PaymentDialog(QDialog):
    def __init__(self, record, parent=None):
        super().__init__(parent)
        self.record = record
        self.setWindowTitle(f"Payment: {record.get('invoice_no', 'Draft')}")
        self.setFixedSize(320, 200)
        
        layout = QFormLayout(self)
        
        total_amount = self.get_total()
        paid_amount = float(record.get('amount_paid', 0.0))
        
        layout.addRow("Grand Total:", QLabel(f"₹ {total_amount:.2f}"))
        layout.addRow("Already Paid:", QLabel(f"₹ {paid_amount:.2f}"))
        
        self.new_payment_input = QDoubleSpinBox()
        self.new_payment_input.setMaximum(10000000)
        self.new_payment_input.setDecimals(2)
        layout.addRow("Add Payment (₹):", self.new_payment_input)
        
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Unpaid", "Partial", "Paid"])
        current_status = record.get('payment_status', 'Unpaid')
        self.status_combo.setCurrentText(current_status)
        layout.addRow("Status:", self.status_combo)
        
        self.new_payment_input.valueChanged.connect(self.auto_update_status)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save Payment")
        save_btn.setStyleSheet("background-color: #10b981; color: white; padding: 6px; border-radius: 4px; font-weight: bold;")
        save_btn.clicked.connect(self.accept)
        btn_layout.addWidget(save_btn)
        
        layout.addRow(btn_layout)

    def get_total(self):
        record = self.record
        if 'items' in record and record['items']:
            subtotal = sum(item['quantity'] * item['price'] for item in record['items'])
        else:
            price = record.get("price", 0)
            price = float(price) if isinstance(price, (int, float, str)) and is_float(str(price)) else 0.0
            subtotal = record.get('quantity', 0) * price
            
        cgst = subtotal * 0.09
        sgst = subtotal * 0.09
        return subtotal + cgst + sgst
        
    def auto_update_status(self):
        total = self.get_total()
        paid = float(self.record.get('amount_paid', 0.0)) + self.new_payment_input.value()
        if paid >= total:
            self.status_combo.setCurrentText("Paid")
        elif paid > 0:
            self.status_combo.setCurrentText("Partial")

    def get_data(self):
        return {
            "amount_paid": float(self.record.get('amount_paid', 0.0)) + self.new_payment_input.value(),
            "payment_status": self.status_combo.currentText()
        }

class ViewRecordsWindow(QWidget):
    def __init__(self, collection, main_window=None):
        super().__init__()
        self.collection = collection
        self.main_window = main_window
        self.setWindowTitle("Customer Records")
        self.setGeometry(150, 100, 1200, 800)
        self.setMinimumSize(1000, 600)
        
        self.setObjectName("ViewRecordsWindow")
        self.setStyleSheet("""
            #ViewRecordsWindow {
                background-color: #f0f4f8;
            }
        """)
        
        self.setup_ui()
        self.load_data()
        
    def view_invoice_details(self, record):
        """Show detailed view of all items in an invoice"""
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Invoice Details - {record.get('customer_name', '')}")
        dialog.setModal(True)
        dialog.resize(700, 500)
        dialog.setObjectName("InvoiceDetailsDialog")
        dialog.setStyleSheet("""
            #InvoiceDetailsDialog {
                background-color: #f0f4f8;
            }
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        header = ModernLabel(f"Invoice Details: {record.get('invoice_no', 'N/A')}", "title")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("color: #f8fafc; font-weight: bold;")
        layout.addWidget(header)
        
        customer_label = ModernLabel(f"Customer: {record.get('customer_name', '')}", "subtitle")
        customer_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(customer_label)
        
        # Items table
        items_table = QTableWidget()
        items_table.setStyleSheet(self.table.styleSheet())  # Same style as main table
        
        if 'items' in record and record['items']:
            items = record['items']
        else:
            # Handle old format
            items = [{
                'product_name': record.get('product_name', ''),
                'quantity': record.get('quantity', 0),
                'price': record.get('price', 0)
            }]
        
        items_table.setRowCount(len(items))
        items_table.setColumnCount(4)
        items_table.setHorizontalHeaderLabels(["Product Name", "Quantity", "Price (₹)", "Total (₹)"])
        
        grand_total = 0
        for row, item in enumerate(items):
            items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            items_table.setItem(row, 1, QTableWidgetItem(str(item['quantity'])))
            items_table.setItem(row, 2, QTableWidgetItem(f"₹{item['price']:,.2f}"))
            total = item['quantity'] * item['price']
            items_table.setItem(row, 3, QTableWidgetItem(f"₹{total:,.2f}"))
            grand_total += total
        
        # Configure table
        items_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        items_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        items_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        items_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        
        layout.addWidget(items_table)
        
        # Total label
        total_label = ModernLabel(f"Grand Total: ₹{grand_total:,.2f}", "subtitle")
        total_label.setAlignment(Qt.AlignRight)
        total_label.setStyleSheet("color: #0d9488; font-weight: bold; font-size: 16px;")
        layout.addWidget(total_label)
        
        # Close button
        close_btn = ModernButton("Close", color="primary")
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)

        # Header
        header = ModernLabel("Customer Records Dashboard", "title")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a202c;")
        main_layout.addWidget(header)

        # Search section
        search_widget = QWidget()
        search_widget.setObjectName("SearchPanel")
        search_widget.setStyleSheet("""
            #SearchPanel {
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
            }
        """)
        search_layout = QHBoxLayout(search_widget)
        
        search_label = ModernLabel("Search Customer:", "normal")
        self.search_name_input = ModernLineEdit("Enter customer name...")
        self.search_name_input.setFixedHeight(40)
        self.search_button = ModernButton("Search", color="primary")
        self.refresh_button = ModernButton("Refresh", color="success")
        
        self.search_button.clicked.connect(self.search_orders_by_name)
        self.refresh_button.clicked.connect(self.load_data)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_name_input, 2)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.refresh_button)
        
        main_layout.addWidget(search_widget)

        # Table section
        table_widget = QWidget()
        table_widget.setObjectName("TablePanel")
        table_widget.setStyleSheet("""
            #TablePanel {
                background-color: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
            }
        """)
        table_layout = QVBoxLayout(table_widget)
        
        table_header = ModernLabel("Customer Records", "subtitle")
        table_layout.addWidget(table_header)
        
        self.table = QTableWidget()
        self.setup_table_style()
        table_layout.addWidget(self.table)
        
        main_layout.addWidget(table_widget)
        self.setLayout(main_layout)

    def setup_table_style(self):
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #f1f5f9;
                background-color: #ffffff;
                alternate-background-color: #f8fafc;
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                font-size: 14px;
            }
            QTableWidget::item {
                padding: 12px 8px;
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
                padding: 15px 10px;
                border: none;
                border-bottom: 2px solid #e2e8f0;
                font-weight: 700;
                font-size: 12px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QHeaderView::section:horizontal {
                border-bottom: 2px solid #e2e8f0;
            }
        """)
        
        # Enable alternating row colors
        self.table.setAlternatingRowColors(True)
        
        # Configure headers
        self.table.horizontalHeader().setVisible(True)
        self.table.horizontalHeader().setDefaultSectionSize(120)
        self.table.horizontalHeader().setMinimumSectionSize(80)
        self.table.horizontalHeader().setMaximumSectionSize(300)
        self.table.horizontalHeader().setStretchLastSection(False)
        
        # Set header height
        self.table.horizontalHeader().setFixedHeight(100)
        
        # Hide vertical header (row numbers)
        self.table.verticalHeader().setVisible(False)
        
        # Set selection behavior
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        
        # Enable sorting
        self.table.setSortingEnabled(True)

    def populate_table(self, records):
        # Don't flatten - keep one row per invoice/order
        self.table.setRowCount(len(records))
        self.table.setColumnCount(11)
        
        # Updated headers
        headers = ["Customer Name", "Items Summary", "Total Qty", "Total Amount (₹)", "Invoice No", "Date", "Status", "Payment", "PDF/Edit", "Details", "Delete"]
        self.table.setHorizontalHeaderLabels(headers)

        for row, record in enumerate(records):
            # Customer Name - LEFT aligned
            name_item = QTableWidgetItem(record.get("customer_name", ""))
            name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 0, name_item)
            
            # Items Summary - LEFT aligned
            if 'items' in record and record['items']:
                items = record['items']
                if len(items) == 1:
                    items_summary = items[0]['product_name']
                elif len(items) <= 3:
                    items_summary = ", ".join([item['product_name'] for item in items])
                else:
                    first_two = ", ".join([item['product_name'] for item in items[:2]])
                    items_summary = f"{first_two} + {len(items)-2} more"
            else:
                # Handle old single-item format
                items_summary = record.get("product_name", "")
            
            summary_item = QTableWidgetItem(items_summary)
            summary_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 1, summary_item)
            
            # Total Quantity - CENTER aligned
            if 'items' in record and record['items']:
                total_qty = sum(item['quantity'] for item in record['items'])
            else:
                total_qty = record.get('quantity', 0)
            
            qty_item = QTableWidgetItem(str(total_qty))
            qty_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 2, qty_item)
            
            # Total Amount - RIGHT aligned
            if 'items' in record and record['items']:
                total_amount = sum(item['quantity'] * item['price'] for item in record['items'])
            else:
                price = record.get("price", 0)
                price = float(price) if isinstance(price, (int, float, str)) and is_float(str(price)) else 0.0
                total_amount = record.get('quantity', 0) * price
            
            amount_item = QTableWidgetItem(f"₹{total_amount:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 3, amount_item)
            
            # Invoice Number - CENTER aligned
            invoice_item = QTableWidgetItem(record.get("invoice_no", ""))
            invoice_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 4, invoice_item)
            
            # Date - CENTER aligned
            timestamp = record.get("timestamp", "")
            if timestamp:
                timestamp_str = timestamp.strftime("%d/%m/%Y") if hasattr(timestamp, 'strftime') else str(timestamp)
            else:
                timestamp_str = ""
            date_item = QTableWidgetItem(timestamp_str)
            date_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 5, date_item)

            # Status - CENTER aligned
            is_draft = record.get("is_draft", False)
            status_text = "Draft" if is_draft else "Completed"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 6, status_item)

            # Payment Status Button
            payment_status = record.get('payment_status', 'Unpaid')
            pay_btn_color = "success" if payment_status == "Paid" else ("warning" if payment_status == "Partial" else "danger")
            payment_btn = ModernButton(payment_status, color=pay_btn_color)
            payment_btn.setFixedSize(80, 35)
            payment_btn.clicked.connect(lambda _, r=record: self.update_payment(r))
            self.table.setCellWidget(row, 7, payment_btn)

            # PDF / Edit button
            if is_draft:
                edit_btn = ModernButton("Edit Draft", color="success")
                edit_btn.setFixedSize(80, 35)
                edit_btn.clicked.connect(lambda _, r=record: self.edit_draft(r))
                self.table.setCellWidget(row, 8, edit_btn)
            else:
                invoice_btn = ModernButton("PDF", color="primary")
                invoice_btn.setFixedSize(80, 35)
                invoice_btn.clicked.connect(lambda _, r=record: self.generate_invoice(r))
                self.table.setCellWidget(row, 8, invoice_btn)

            # Details button
            details_btn = ModernButton("Details", color="warning")
            details_btn.setFixedSize(80, 35)
            # details_btn.clicked.connect(lambda _, r=record: self.view_invoice_details(r))
            self.table.setCellWidget(row, 9, details_btn)

            # Delete button
            delete_btn = ModernButton("Delete", color="danger")
            delete_btn.setFixedSize(80, 35)
            delete_btn.clicked.connect(lambda _, r=record: self.delete_record(r))
            self.table.setCellWidget(row, 10, delete_btn)

        # Column configuration with proper alignment
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)    # Customer name
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)    # Items Summary
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Quantity
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Amount
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Invoice No
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Date
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Status
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.Fixed)      # Payment
        self.table.horizontalHeader().setSectionResizeMode(8, QHeaderView.Fixed)      # PDF button
        self.table.horizontalHeader().setSectionResizeMode(9, QHeaderView.Fixed)      # Details button
        self.table.horizontalHeader().setSectionResizeMode(10, QHeaderView.Fixed)     # Delete button
        
        # Set fixed widths for button columns
        self.table.setColumnWidth(7, 90)   # Payment column
        self.table.setColumnWidth(8, 90)   # PDF/Edit column
        self.table.setColumnWidth(9, 90)   # Details column
        self.table.setColumnWidth(10, 90)  # Delete column
        
        # Align headers to match data alignment
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)    # Default left alignment
        
        self.table.horizontalHeader().setMinimumSectionSize(100)
        
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 50)
        
        self.table.horizontalHeader().setVisible(True)
        self.table.horizontalHeader().show()
        
        self.table.setSortingEnabled(False)
        QTimer.singleShot(100, lambda: self.table.setSortingEnabled(True))

    def search_orders_by_name(self):
        name = self.search_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Input Error", "Please enter a customer name.")
            return

        results = list(self.collection.find({"customer_name": {"$regex": name, "$options": "i"}}))
        if not results:
            QMessageBox.information(self, "No Results", f"No orders found for '{name}'.")
            return

        self.populate_table(results)
        
    def load_data(self):
        records = list(self.collection.find())
        self.populate_table(records)
    
    def refresh_records(self):
        self.load_data()

    def edit_draft(self, record):
        if self.main_window:
            self.main_window.open_place_order(draft_data=record)
            self.close()
        else:
            QMessageBox.warning(self, "Context Error", "Cannot edit drafts from this window context.")
            
    def update_payment(self, record):
        dialog = PaymentDialog(record, self)
        if dialog.exec_():
            data = dialog.get_data()
            self.collection.update_one({"_id": record["_id"]}, {"$set": data})
            QMessageBox.information(self, "Success", "Payment status updated successfully!")
            self.refresh_records()

    def generate_invoice(self, record):
        try:
            filename = generate_invoice_pdf(record)
            QMessageBox.information(
                self,
                "✅ Invoice Generated Successfully!",
                f"Invoice PDF has been generated successfully!\n\n📄 File saved as: {filename}\n\n👤 Customer: {record.get('customer_name', '')}\n📋 Invoice No: {record.get('invoice_no', 'N/A')}"
            )
            return filename
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Invoice Generation Failed",
                f"Failed to generate invoice PDF.\n\nError: {str(e)}\n\nPlease check if the template file exists and try again."
            )
            return None

    def delete_record(self, record):
        if hasattr(self, 'auth_service') and self.auth_service:
            dialog = AdminLoginDialog(self.auth_service, self)
            if not dialog.exec_():
                return
                
        reply = QMessageBox.question(
            self, "⚠️ Confirm Delete",
            f"Are you sure you want to delete the record for:\n\n'{record.get('customer_name', '')}'?\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.collection.delete_one({"_id": record["_id"]})
            QMessageBox.information(self, "✅ Deleted", "Record deleted successfully.")
            self.load_data()
