import os
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QLineEdit, QDoubleSpinBox
)
from PyQt5.QtCore import Qt

class ProductDialog(QDialog):
    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.setWindowTitle("Add Product" if not product_data else "Edit Product")
        self.setFixedSize(400, 250)
        
        self.product_data = product_data
        
        layout = QFormLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        self.name_input = QLineEdit()
        self.hsn_input = QLineEdit()
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(10000000)
        self.price_input.setDecimals(2)
        
        self.desc_input = QLineEdit()
        
        if product_data:
            self.name_input.setText(product_data.get("name", ""))
            self.hsn_input.setText(product_data.get("hsn_code", ""))
            self.price_input.setValue(float(product_data.get("price", 0.0)))
            self.desc_input.setText(product_data.get("description", ""))
            
        layout.addRow("Product Name *:", self.name_input)
        layout.addRow("HSN Code:", self.hsn_input)
        layout.addRow("Default Price (₹) *:", self.price_input)
        layout.addRow("Description:", self.desc_input)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addRow(btn_layout)

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "hsn_code": self.hsn_input.text().strip(),
            "price": self.price_input.value(),
            "description": self.desc_input.text().strip()
        }

class ManageProductsWindow(QWidget):
    def __init__(self, products_collection):
        super().__init__()
        self.products_collection = products_collection
        self.setWindowTitle("Manage Products")
        self.setGeometry(250, 150, 800, 600)
        self.setStyleSheet("background-color: #f0f4f8;")
        
        self.setup_ui()
        self.load_products()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("Product Inventory")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b;")
        
        add_btn = QPushButton("Add New Product")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981; color: white;
                font-weight: bold; padding: 8px 15px; border-radius: 6px;
            }
        """)
        add_btn.clicked.connect(self.add_product)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(add_btn)
        main_layout.addLayout(header)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "HSN Code", "Price (₹)", "Description", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; border-radius: 8px; }
            QHeaderView::section { background-color: #f8fafc; font-weight: bold; padding: 5px; }
        """)
        main_layout.addWidget(self.table)
        
    def load_products(self):
        self.table.setRowCount(0)
        products = list(self.products_collection.find())
        for row, prod in enumerate(products):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(prod.get("name", "")))
            self.table.setItem(row, 1, QTableWidgetItem(prod.get("hsn_code", "")))
            self.table.setItem(row, 2, QTableWidgetItem(f"{prod.get('price', 0.0):.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(prod.get("description", "")))
            
            # Action Buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5,2,5,2)
            action_layout.setSpacing(10)
            
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda checked, p=prod: self.edit_product(p))
            
            del_btn = QPushButton("Delete")
            del_btn.setStyleSheet("color: #ef4444;")
            del_btn.clicked.connect(lambda checked, p=prod: self.delete_product(p))
            
            action_layout.addWidget(edit_btn)
            action_layout.addWidget(del_btn)
            self.table.setCellWidget(row, 4, action_widget)
            
    def add_product(self):
        dialog = ProductDialog(self)
        if dialog.exec_():
            data = dialog.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Error", "Product name is required!")
                return
            self.products_collection.insert_one(data)
            self.load_products()
            
    def edit_product(self, prod):
        dialog = ProductDialog(self, prod)
        if dialog.exec_():
            data = dialog.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Error", "Product name is required!")
                return
            self.products_collection.update_one({"_id": prod["_id"]}, {"$set": data})
            self.load_products()
            
    def delete_product(self, prod):
        reply = QMessageBox.question(self, "Confirm Delete", f"Delete product '{prod.get('name')}'?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.products_collection.delete_one({"_id": prod["_id"]})
            self.load_products()
