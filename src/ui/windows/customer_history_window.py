import os
import sys
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QMessageBox, QInputDialog, QLineEdit
)
from PyQt5.QtCore import Qt
from src.helpers import is_float
from src.ui.widgets import ModernButton, ModernLineEdit, ModernLabel
from src.ui.windows.edit_customer_window import EditCustomerWindow
from src.ui.windows.view_records_window import ViewRecordsWindow

class CustomerHistoryWindow(QWidget):
    def __init__(self, customers_collection, orders_collection):
        super().__init__()
        self.customers_collection = customers_collection
        self.orders_collection = orders_collection
        self.setWindowTitle("Customer History")
        self.setGeometry(150, 100, 1200, 800)
        self.setMinimumSize(1000, 600)
        
        self.setObjectName("CustomerHistoryWindow")
        self.setStyleSheet("""
            #CustomerHistoryWindow {
                background-color: #f0f4f8;
            }
        """)
        
        self.setup_ui()
        self.load_customers()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Title
        title = ModernLabel("Customer History", "title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1a202c;")
        main_layout.addWidget(title)

        # Search Bar Section
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setSpacing(10)
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_name_input = ModernLineEdit("Enter customer name...")
        self.search_name_input.setMinimumHeight(40)
        self.search_name_input.setStyleSheet("")
        
        self.search_button = ModernButton("Search", color="primary")
        self.refresh_button = ModernButton("Refresh", color="success")

        self.search_button.setMinimumSize(100, 40)
        self.refresh_button.setMinimumSize(100, 40)

        self.search_button.clicked.connect(self.search_customers_by_name)
        self.refresh_button.clicked.connect(self.load_customers)

        search_layout.addWidget(self.search_name_input, 4)
        search_layout.addWidget(self.search_button, 1)
        search_layout.addWidget(self.refresh_button, 1)
        main_layout.addWidget(search_container)

        # Table Section
        self.table = QTableWidget()
        self.setup_table_style()
        main_layout.addWidget(self.table)

    def setup_table_style(self):
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                background-color: #ffffff;
                alternate-background-color: #f8fafc;
                font-size: 13px;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                color: #64748b;
                font-size: 12px;
                font-weight: 700;
                padding: 12px 10px;
                border: none;
                border-bottom: 2px solid #e2e8f0;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f1f5f9;
                color: #2d3748;
            }
            QTableWidget::item:selected {
                background-color: #e6fffa;
                color: #0f766e;
            }
        """)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setVisible(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Customer Name", "Phone Number", "GSTIN", "Address", "Edit", "History"])

    def load_customers(self):
        customers = list(self.customers_collection.find())
        self.populate_table(customers)
    
    def search_customers_by_name(self):
        name = self.search_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Input Error", "Please enter a customer name.")
            return

        # Use MongoDB's regex search with proper syntax
        results = list(self.customers_collection.find({"customer_name": {"$regex": name, "$options": "i"}}))
        
        if not results:
            QMessageBox.information(self, "No Results", f"No customers found with name '{name}'.")
            return
        
        self.populate_table(results)

    def populate_table(self, customers):
        self.table.setRowCount(len(customers))
        self.table.setColumnCount(7)  # Name, Phone, GSTIN, Address, Edit, History, Delete
        
        headers = ["Customer Name", "Phone Number", "GSTIN Number", "Address","Edit Details", "History", "Delete"]
        self.table.setHorizontalHeaderLabels(headers)

        for row, customer in enumerate(customers):
            # Customer Name
            name_item = QTableWidgetItem(customer.get("customer_name", ""))
            name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 0, name_item)
            
            # Phone Number
            phone_item = QTableWidgetItem(customer.get("phone", ""))
            phone_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 1, phone_item)
            
            # GSTIN Number
            gstin_item = QTableWidgetItem(customer.get("gstin", "N/A"))
            gstin_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.table.setItem(row, 2, gstin_item)
            
            # Address (shortened)
            address = customer.get("address", "")
            if len(address) > 30:
                address = address[:30] + "..."
            address_item = QTableWidgetItem(address)
            address_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.table.setItem(row, 3, address_item)
            
            # Edit button
            edit_btn = ModernButton("Edit", color="primary")
            edit_btn.setFixedSize(100, 35)
            edit_btn.clicked.connect(lambda _, c=customer: self.open_edit_dialog(c))
            self.table.setCellWidget(row, 4, edit_btn)

            # History button
            history_btn = ModernButton("History", color="warning")
            history_btn.setFixedSize(100, 35)
            history_btn.clicked.connect(lambda _, c=customer: self.view_customer_history(c))
            self.table.setCellWidget(row, 5, history_btn)

            # Delete button
            delete_btn = ModernButton("Delete", color="danger")
            delete_btn.setFixedSize(100, 35)
            delete_btn.clicked.connect(lambda _, c=customer: self.delete_customer_with_auth(c))
            self.table.setCellWidget(row, 6, delete_btn)

        # Configure column widths
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)  # Name
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Phone
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # GSTIN
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)  # Address
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)  # Edit Details button
        self.table.setColumnWidth(4, 110)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Fixed)  # History button
        self.table.setColumnWidth(5, 110)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)  # Delete button
        self.table.setColumnWidth(6, 110)
        
        # Set row heights
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 50)

    def delete_customer_with_auth(self, customer):
        # Admin verification
        admin_verify = QMessageBox.question(
            self, "🔐 Admin Verification Required", 
            "This action requires administrator privileges.\n\nAre you an administrator?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if admin_verify != QMessageBox.Yes:
            return
        
        # Ask for admin password
        password, ok = QInputDialog.getText(
            self, 
            '🔑 Admin Password Required', 
            'Enter administrator password:',
            QLineEdit.Password
        )
        
        if not ok:
            return
        
        if password != 'admin123':  # Use same password as reset function
            QMessageBox.critical(
                self, 
                "❌ Access Denied", 
                "Incorrect password! Access denied."
            )
            return
        
        # Final confirmation
        final_confirm = QMessageBox.question(
            self, "⚠️ Delete Customer", 
            f"Are you sure you want to delete customer:\n\n'{customer.get('customer_name', '')}'?\n\nThis will also delete all their order history!\n\nThis action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if final_confirm == QMessageBox.Yes:
            try:
                # Delete customer
                self.customers_collection.delete_one({"_id": customer["_id"]})
                # Delete all orders for this customer
                self.orders_collection.delete_many({"customer_name": customer["customer_name"]})
                
                QMessageBox.information(
                    self, 
                    "✅ Deleted", 
                    "Customer and all associated orders deleted successfully."
                )
                self.load_customers()  # Refresh the table
            except Exception as e:
                QMessageBox.critical(
                    self, 
                    "❌ Delete Failed", 
                    f"Failed to delete customer.\n\nError: {str(e)}"
                )

    def open_edit_dialog(self, customer):
        dialog = EditCustomerWindow(customer, self.customers_collection, self.load_customers)
        dialog.exec_()

    def view_customer_history(self, customer):
        # Find orders for this customer
        customer_name = customer.get("customer_name")
        
        orders = list(self.orders_collection.find({"customer_name": customer_name}))
        
        if not orders:
            QMessageBox.information(self, "No History", f"No order history found for {customer_name}.")
            return
        
        # Sort orders by date (most recent first)
        orders.sort(key=lambda x: x.get("timestamp", datetime.min), reverse=True)
        
        # Create history dialog
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Order History - {customer_name}")
        dialog.setModal(True)
        dialog.resize(900, 600)
        dialog.setObjectName("HistoryDialog")
        dialog.setStyleSheet("""
            #HistoryDialog {
                background-color: #f0f4f8;
            }
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        header = ModernLabel(f"Order History for {customer_name}", "title")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Customer info summary
        info_text = f"Phone: {customer.get('phone', 'N/A')} | GSTIN: {customer.get('gstin', 'N/A')}"
        info_label = ModernLabel(info_text, "subtitle")
        info_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(info_label)
        
        # Orders table
        table = QTableWidget()
        table.setStyleSheet(self.table.styleSheet())
        table.setRowCount(len(orders))
        table.setColumnCount(7)  # Date, Invoice#, Items, Qty, Price, Total, Details
        
        headers = ["Order Date", "Invoice #", "Products", "Total Qty", "Amount (₹)", "Status", "Details"]
        table.setHorizontalHeaderLabels(headers)
        
        for row, order in enumerate(orders):
            # Date
            timestamp = order.get("timestamp")
            date_str = timestamp.strftime("%d/%m/%Y") if hasattr(timestamp, 'strftime') else str(timestamp)
            date_item = QTableWidgetItem(date_str)
            date_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            table.setItem(row, 0, date_item)
            
            # Invoice #
            invoice_item = QTableWidgetItem(order.get("invoice_no", "N/A"))
            invoice_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            table.setItem(row, 1, invoice_item)
            
            # Products summary
            if 'items' in order and order['items']:
                items = order['items']
                if len(items) == 1:
                    items_summary = items[0]['product_name']
                elif len(items) <= 3:
                    items_summary = ", ".join([item['product_name'] for item in items])
                else:
                    first_two = ", ".join([item['product_name'] for item in items[:2]])
                    items_summary = f"{first_two} + {len(items)-2} more"
            else:
                # Handle old single-item format
                items_summary = order.get("product_name", "")
            
            products_item = QTableWidgetItem(items_summary)
            products_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            table.setItem(row, 2, products_item)
            
            # Total Quantity
            if 'items' in order and order['items']:
                total_qty = sum(item['quantity'] for item in order['items'])
            else:
                total_qty = order.get('quantity', 0)
            
            qty_item = QTableWidgetItem(str(total_qty))
            qty_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            table.setItem(row, 3, qty_item)
            
            # Total Amount
            if 'items' in order and order['items']:
                total_amount = sum(item['quantity'] * item['price'] for item in order['items'])
            else:
                price = order.get("price", 0)
                price = float(price) if isinstance(price, (int, float, str)) and is_float(str(price)) else 0.0
                total_amount = order.get('quantity', 0) * price
            
            amount_item = QTableWidgetItem(f"₹{total_amount:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            table.setItem(row, 4, amount_item)
            
            # Status (placeholder for future enhancement)
            status_item = QTableWidgetItem("Completed")
            status_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            table.setItem(row, 5, status_item)
            
            # Details button
            details_btn = ModernButton("Details", color="primary")
            details_btn.setFixedSize(80, 35)
            details_btn.clicked.connect(lambda _, o=order: self.view_order_details(o))
            table.setCellWidget(row, 6, details_btn)
        
        # Configure table
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Date
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Invoice
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)  # Products
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Qty
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Amount
        table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Status
        table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)  # Details
        table.setColumnWidth(6, 90)  # Details button width
        
        # Set row heights
        for row in range(table.rowCount()):
            table.setRowHeight(row, 50)
        
        layout.addWidget(table)
        
        # Footer with count
        footer = ModernLabel(f"Total Orders: {len(orders)}", "subtitle")
        footer.setAlignment(Qt.AlignRight)
        layout.addWidget(footer)
        
        # Close button
        close_btn = ModernButton("Close", color="danger")
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn)
        
        dialog.exec_()
    
    def view_order_details(self, order):
        # Reuse the same view_invoice_details function
        # Create a temporary ViewRecordsWindow just to use its method
        temp_view = ViewRecordsWindow(self.orders_collection)
        temp_view.view_invoice_details(order)
