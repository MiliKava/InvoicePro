import os
import sys
from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QScrollArea, QComboBox, QDateEdit, QListWidget, QListWidgetItem,
    QTextEdit, QFrame
)
from PyQt5.QtCore import Qt, QTimer, QDate
from src.services.pdf_service import generate_invoice_pdf

class PlaceOrderWindow(QWidget):
    def __init__(self, collection, customers_collection, main_window, draft_data=None):
        super().__init__()
        self.collection = collection
        self.customers_collection = customers_collection
        self.main_window = main_window
        self.draft_data = draft_data
        self.draft_id = draft_data.get("_id") if draft_data else None
        self.setWindowTitle("Place New Order" if not draft_data else "Edit Draft Order")
        self.setGeometry(200, 150, 1000, 900)
        self.setMinimumSize(650, 800)

        # Modern dark theme background
        self.setObjectName("PlaceOrderWindow")
        self.setStyleSheet("""
            #PlaceOrderWindow {
                background-color: #f0f4f8;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        
        self.selected_customer = None
        self.setup_ui()
        if self.draft_data:
            self.load_draft_data(self.draft_data)

    def load_draft_data(self, draft_data):
        self.selected_customer = {
            "customer_name": draft_data.get("customer_name", ""),
            "_id": draft_data.get("customer_id", ""),
            "email": draft_data.get("customer_email", ""),
            "phone": draft_data.get("customer_phone", ""),
            "address": draft_data.get("customer_address", ""),
            "gstin": draft_data.get("customer_gstin", ""),
        }
        self.customer_search.setText(self.selected_customer["customer_name"])
        details = f"Customer: {self.selected_customer['customer_name']}\nEmail: {self.selected_customer['email']}\nPhone: {self.selected_customer['phone']}\nAddress: {self.selected_customer['address']}\nGSTIN: {self.selected_customer.get('gstin', 'N/A')}"
        self.customer_details.setText(details)
        
        while len(self.items) > 0:
            self.remove_item_row(self.items[-1]['widget'])
            
        for item in draft_data.get("items", []):
            self.add_item_row()
            last_item = self.items[-1]
            last_item['product_input'].setEditText(item.get("product_name", ""))
            last_item['quantity_input'].setText(str(item.get("quantity", "")))
            last_item['price_input'].setText(str(item.get("price", "")))
            
        self.challan_no.setText(draft_data.get("challan_no", ""))
        self.po_no.setText(draft_data.get("po_no", ""))
        self.lr_no.setText(draft_data.get("lr_no", ""))
        self.vehicle_no.setText(draft_data.get("vehicle_no", ""))
        self.payment_terms_input.setText(draft_data.get("payment_terms", ""))
        self.Add_del.setCurrentText(draft_data.get("delivery_address", ""))

    def setup_ui(self):
        # Main layout for the window
        window_layout = QVBoxLayout()
        window_layout.setContentsMargins(20, 20, 20, 20)
        window_layout.setSpacing(0)

        # Header - outside scroll area
        header = QLabel("Place New Order")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            QLabel {
                color: #1a202c;
                font-size: 28px;
                font-weight: bold;
                margin-bottom: 20px;
                background: none;
            }
        """)
        window_layout.addWidget(header)

        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Create the main content widget that will be scrollable
        scroll_content = QWidget()
        scroll_content.setStyleSheet("QWidget { background: transparent; }")
        
        # Main content layout
        main_layout = QVBoxLayout(scroll_content)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(30)

        # Main container with Slate 800 background and rounded corners
        container = QWidget()
        container.setObjectName("FormContainer")
        container.setStyleSheet("""
            #FormContainer {
                background-color: #ffffff;
                border-radius: 16px;
                border: 1.5px solid #e2e8f0;
            }
        """)
        
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(40, 40, 40, 40)
        container_layout.setSpacing(25)

        # Customer selection section
        self.create_customer_section(container_layout)
        
        # Items section
        self.create_items_section(container_layout)
        
        # Invoice details section
        self.create_invoice_section(container_layout)
        
        # Buttons section
        self.create_buttons_section(container_layout)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                margin: 10px 0;
                padding: 10px;
                border-radius: 8px;
                background: none;
            }
        """)
        container_layout.addWidget(self.status_label)

        # Add container to main layout
        main_layout.addWidget(container)
        
        # Add some bottom spacing to ensure content isn't cut off
        main_layout.addStretch()
        
        # Set the scroll content
        scroll_area.setWidget(scroll_content)
        
        # Add scroll area to window layout
        window_layout.addWidget(scroll_area)
        
        # Set the main layout
        self.setLayout(window_layout)

    def create_customer_section(self, parent_layout):
        # Customer search
        search_container = self.create_field_row("Customer Name *", "Enter full customer name")
        self.customer_search = search_container.findChild(QLineEdit)
        self.customer_search.textChanged.connect(self.search_customers)
        
        # Add load button to the search row
        self.load_customer_btn = QPushButton("Load")
        self.load_customer_btn.setStyleSheet(self.get_small_button_style("#28a745"))
        search_container.layout().addWidget(self.load_customer_btn)
        self.load_customer_btn.clicked.connect(self.load_selected_customer)
        
        parent_layout.addWidget(search_container)
        
        # Customer dropdown
        self.create_customer_dropdown()
        parent_layout.addWidget(self.customer_dropdown)
        
        # Customer details display
        self.customer_details = QTextEdit()
        self.customer_details.setMaximumHeight(150)
        self.customer_details.setReadOnly(True)
        self.customer_details.setStyleSheet("""
            QTextEdit {
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background-color: #f8fafc;
                color: #2d3748;
            }
        """)
        parent_layout.addWidget(self.customer_details)

    def create_items_section(self, parent_layout):
        items_label = QLabel("Order Items")
        items_label.setStyleSheet("""
            QLabel {
                color: #1a202c;
                font-size: 16px;
                font-weight: 700;
                margin-top: 20px;
                margin-bottom: 10px;
                background: none;
            }
        """)
        parent_layout.addWidget(items_label)

        # Container for all items
        self.items_container = QWidget()
        self.items_container_layout = QVBoxLayout(self.items_container)
        parent_layout.addWidget(self.items_container)

        # Add item button
        self.add_item_btn = QPushButton("➕ Add Another Item")
        self.add_item_btn.setStyleSheet(self.get_button_style("#28a745"))
        self.add_item_btn.clicked.connect(self.add_item_row)

        # Add first item
        self.items = []
        self.add_item_row()
        parent_layout.addWidget(self.add_item_btn)

    def create_invoice_section(self, parent_layout):
        invoice_label = QLabel("Invoice Details")
        invoice_label.setStyleSheet("""
            QLabel {
                color: #1a202c;
                font-size: 16px;
                font-weight: 700;
                margin-top: 20px;
                margin-bottom: 10px;
                background: none;
            }
        """)
        parent_layout.addWidget(invoice_label)
        
        # Create invoice fields
        invoice_container = QWidget()
        invoice_layout = QVBoxLayout(invoice_container)
        invoice_layout.setSpacing(10)
        
        # Row 0
        row0 = QHBoxLayout()
        payment_terms = self.create_field_row("Payment terms: ", "Enter payment terms")
        self.payment_terms_input = payment_terms.findChild(QLineEdit)
        row0.addWidget(payment_terms)
        invoice_layout.addLayout(row0)
        
        # Row 1
        row1 = QHBoxLayout()
        invoice_field = self.create_field_row("Invoice No.", "Auto-generated")
        self.invoice_no_input = invoice_field.findChild(QLineEdit)
        self.invoice_no_input.setReadOnly(True)
        self.invoice_no_input.setStyleSheet(self.invoice_no_input.styleSheet() + """
            QLineEdit:read-only {
                background-color: #f1f5f9;
                color: #64748b;
            }
        """)
        invoice_date = self.create_field_row("Date: ", field_type="date")
        self.Date_invoice = invoice_date.findChild(QDateEdit)
        row1.addWidget(invoice_field)
        row1.addWidget(invoice_date)
        invoice_layout.addLayout(row1)
        
        # Row 2
        row2 = QHBoxLayout()
        challan_field = self.create_field_row("Challan No.", "Enter challan number")  
        self.challan_no = challan_field.findChild(QLineEdit)
        challan_date = self.create_field_row("Date: ", field_type="date")
        self.Date_challan = challan_date.findChild(QDateEdit)
        row2.addWidget(challan_field)
        row2.addWidget(challan_date)
        invoice_layout.addLayout(row2)
        
        # Row 3
        row3 = QHBoxLayout()
        po_field = self.create_field_row("PO No.", "Enter PO number")
        self.po_no = po_field.findChild(QLineEdit)
        po_date = self.create_field_row("Date: ", field_type="date")
        self.Date_po = po_date.findChild(QDateEdit)
        row3.addWidget(po_field)
        row3.addWidget(po_date)
        invoice_layout.addLayout(row3)

        # Row 4
        row4 = QHBoxLayout()
        lr_field = self.create_field_row("LR No.", "Enter LR number")
        self.lr_no = lr_field.findChild(QLineEdit)
        lr_date = self.create_field_row("Date: ", field_type="date")
        self.Date_lr = lr_date.findChild(QDateEdit)
        row4.addWidget(lr_field)
        row4.addWidget(lr_date)
        invoice_layout.addLayout(row4)        
        
        # Row 5
        row5 = QHBoxLayout()
        vehicle_field = self.create_field_row("Vehicle No.", "Enter vehicle number")
        self.vehicle_no = vehicle_field.findChild(QLineEdit)
        date_field = self.create_field_row("Supply Date", field_type="date")
        self.supply_date = date_field.findChild(QDateEdit)
        row5.addWidget(vehicle_field)
        row5.addWidget(date_field)
        invoice_layout.addLayout(row5)

        # Row 6
        row6 = QHBoxLayout()
        Del_address = self.create_field_row("Delivery Address", field_type="combo")
        self.Add_del = Del_address.findChild(QComboBox)
        row6.addWidget(Del_address)
        invoice_layout.addLayout(row6)
        
        parent_layout.addWidget(invoice_container)
        
        # Auto-populate invoice number
        self.auto_populate_invoice_number()

    def create_buttons_section(self, parent_layout):
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)
        btn_layout.setContentsMargins(0, 20, 0, 0)
        
        self.clear_button = QPushButton("Clear Form") 
        self.clear_button.setStyleSheet(self.get_button_style("warning"))
        self.clear_button.clicked.connect(self.clear_form)
        
        self.draft_button = QPushButton("Save as Draft")
        self.draft_button.setStyleSheet(self.get_button_style("primary"))
        self.draft_button.clicked.connect(self.save_draft)
        
        self.save_button = QPushButton("Place Order")
        self.save_button.setStyleSheet(self.get_button_style("success"))
        self.save_button.clicked.connect(self.save_order)
        
        btn_layout.addWidget(self.clear_button)
        btn_layout.addWidget(self.draft_button)
        btn_layout.addWidget(self.save_button)
        parent_layout.addLayout(btn_layout)

    def create_field_row(self, label_text, placeholder="", field_type="text"):
        """Create a field row with a label and input field, combo, or date picker."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Label
        label_box = QLabel(label_text)
        label_box.setStyleSheet("""
            QLabel {
                background-color: #f1f5f9;
                color: #4a5568;
                padding: 12px 15px;
                font-size: 13px;
                font-weight: 600;
                border: 1.5px solid #e2e8f0;
                border-top-left-radius: 8px;
                border-bottom-left-radius: 8px;
                border-right: none;
                min-width: 120px;
                max-width: 120px;
            }
        """)
        label_box.setAlignment(Qt.AlignCenter)

        # Input Field
        if field_type == "combo":
            input_field = QComboBox()
            input_field.setEditable(True)
            input_field.setStyleSheet("""
                QComboBox {
                    border: 1.5px solid #e2e8f0;
                    border-top-right-radius: 8px;
                    border-bottom-right-radius: 8px;
                    padding: 12px 15px;
                    font-size: 13px;
                    background-color: #ffffff;
                    color: #2d3748;
                }
                QComboBox:focus {
                    border-color: #0d9488;
                }
            """)
            input_field.addItems(["As Above"])

        elif field_type == "date":
            input_field = QDateEdit()
            input_field.setCalendarPopup(True)
            input_field.setDate(QDate.currentDate())
            input_field.setDisplayFormat("dd/MM/yyyy")
            input_field.setStyleSheet("""
                QDateEdit {
                    border: 1.5px solid #e2e8f0;
                    border-top-right-radius: 8px;
                    border-bottom-right-radius: 8px;
                    padding: 12px 15px;
                    font-size: 13px;
                    background-color: #ffffff;
                    color: #2d3748;
                    min-width: 150px;
                    min-height: 40px;
                }
                QDateEdit::drop-down {
                    subcontrol-origin: padding;
                    subcontrol-position: top right;
                    width: 30px;
                    border-left: 1.5px solid #e2e8f0;
                    background-color: #f8fafc;
                }
                QDateEdit::down-arrow {
                    image: none;
                    border: none;
                    width: 0px;
                    height: 0px;
                    border-left: 5px solid transparent;
                    border-right: 5px solid transparent;
                    border-top: 8px solid #64748b;
                    margin: 0px;
                }
            """)

        else:
            input_field = QLineEdit()
            input_field.setPlaceholderText(placeholder)
            input_field.setStyleSheet("""
                QLineEdit {
                    border: 1.5px solid #e2e8f0;
                    border-top-right-radius: 8px;
                    border-bottom-right-radius: 8px;
                    padding: 12px 15px;
                    font-size: 13px;
                    background-color: #ffffff;
                    color: #2d3748;
                }
                QLineEdit:focus {
                    border-color: #0d9488;
                }
                QLineEdit::placeholder {
                    color: #94a3b8;
                }
            """)

        layout.addWidget(label_box)
        layout.addWidget(input_field)

        return container

    def get_button_style(self, role):
        colors = {
            "primary": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0d9488, stop:1 #0f766e)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #14b8a6, stop:1 #0d9488)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0f766e, stop:1 #115e59)",
                "border": "#0f766e"
            },
            "success": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #34d399, stop:1 #10b981)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #059669, stop:1 #047857)",
                "border": "#059669"
            },
            "warning": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f59e0b, stop:1 #d97706)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #fbbf24, stop:1 #f59e0b)",
                "pressed": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d97706, stop:1 #b45309)",
                "border": "#d97706"
            }
        }
        c = colors.get(role, colors["primary"])
        return f"""
            QPushButton {{
                background: {c["bg"]};
                border: 1px solid {c["border"]};
                color: #f8fafc;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
                min-height: 20px;
            }}
            QPushButton:hover {{
                background: {c["hover"]};
            }}
            QPushButton:pressed {{
                background: {c["pressed"]};
            }}
        """

    def get_small_button_style(self, role):
        colors = {
            "primary": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0d9488, stop:1 #0f766e)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #14b8a6, stop:1 #0d9488)",
                "border": "#0f766e"
            },
            "success": {
                "bg": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #10b981, stop:1 #059669)",
                "hover": "qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #34d399, stop:1 #10b981)",
                "border": "#059669"
            }
        }
        c = colors.get(role, colors["primary"])
        return f"""
            QPushButton {{
                background: {c["bg"]};
                border: 1px solid {c["border"]};
                color: #f8fafc;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: bold;
                margin-left: 10px;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background: {c["hover"]};
            }}
        """

    def auto_populate_invoice_number(self):
        """Auto-populate the next invoice number"""
        try:
            next_invoice = self.main_window.get_next_invoice_number_preview()
            self.invoice_no_input.setText(str(next_invoice))
        except Exception as e:
            self.invoice_no_input.setText("1")
            print(f"Error getting invoice number: {e}")

    def create_customer_dropdown(self):
        """Create and configure the customer dropdown list widget"""
        self.customer_dropdown = QListWidget()
        self.customer_dropdown.setStyleSheet("""
            QListWidget {
                border: 1.5px solid #e2e8f0;
                border-radius: 8px;
                padding: 5px;
                font-size: 14px;
                background-color: #ffffff;
                color: #2d3748;
                selection-background-color: #0d9488;
                selection-color: white;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #f1f5f9;
                border-radius: 4px;
                margin: 2px;
                color: #2d3748;
            }
            QListWidget::item:hover {
                background-color: #f0fdfa;
            }
            QListWidget::item:selected {
                background-color: #0d9488;
                color: white;
            }
        """)
        self.customer_dropdown.setMaximumHeight(200)
        self.customer_dropdown.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.customer_dropdown.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.customer_dropdown.itemClicked.connect(self.select_customer_from_dropdown)
        self.customer_dropdown.hide()

    def search_customers(self):
        """Search for customers as user types and update dropdown"""
        search_text = self.customer_search.text().strip()
        if len(search_text) >= 2:
            customers = list(self.customers_collection.find(
                {"customer_name": {"$regex": search_text, "$options": "i"}}
            ).limit(10))
            
            self.customer_dropdown.clear()
            if customers:
                for customer in customers:
                    name = customer.get('customer_name', '')
                    email = customer.get('email', '')
                    display_text = f"{name} - EMAIL: {email}"
                    item = QListWidgetItem(display_text)
                    item.setData(Qt.UserRole, customer)
                    self.customer_dropdown.addItem(item)
                
                self.customer_dropdown.show()
            else:
                self.customer_dropdown.hide()
        else:
            self.customer_dropdown.hide()

    def select_customer_from_dropdown(self, item):
        customer = item.data(Qt.UserRole)
        if customer:
            self.customer_search.setText(customer.get('customer_name', ''))
            self.selected_customer = customer
            details = f"""Customer: {customer.get('customer_name', '')}
            Email: {customer.get('email', '')}
            Phone: {customer.get('phone', '')}
            Address: {customer.get('address', '')}
            GSTIN: {customer.get('gstin', 'N/A')}"""
            self.customer_details.setText(details)
            self.set_status("✅ Customer loaded successfully!", error=False)
            self.customer_dropdown.hide()

    def load_selected_customer(self):
        customer_name = self.customer_search.text().strip()
        if not customer_name:
            self.set_status("⚠️ Please enter a customer name.", error=True)
            return
        
        customer = self.customers_collection.find_one(
            {"customer_name": {"$regex": f"^{customer_name}$", "$options": "i"}}
        )
        
        if not customer:
            self.set_status("⚠️ Customer not found. Please check the name.", error=True)
            return
        
        self.selected_customer = customer
        details = f"""Customer: {customer['customer_name']}
        Email: {customer['email']}
        Phone: {customer['phone']}
        Address: {customer['address']}
        GSTIN: {customer.get('gstin', 'N/A')}"""
        self.customer_details.setText(details)
        self.set_status("✅ Customer loaded successfully!", error=False)

    def add_item_row(self):
        if len(self.items) >= 10:
            QMessageBox.warning(self, "Limit Reached", "Maximum 10 items allowed per invoice.")
            return
        
        item_widget = QWidget()
        item_widget.setObjectName(f"ItemRowWidget_{len(self.items)}")
        item_widget.setStyleSheet(f"""
            #ItemRowWidget_{len(self.items)} {{
                background: #f8fafc;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
                margin-bottom: 10px;
            }}
        """)
        
        item_layout = QVBoxLayout(item_widget)
        
        # Item header
        header_layout = QHBoxLayout()
        item_label = QLabel(f"Item {len(self.items) + 1}")
        item_label.setStyleSheet("QLabel { font-size: 15px; font-weight: 700; background: none; }")
        header_layout.addWidget(item_label)
        
        if len(self.items) > 0:
            remove_btn = QPushButton("🗑️")
            remove_btn.setStyleSheet("QPushButton { background-color: #f43f5e; color: white; border: none; border-radius: 6px; padding: 8px; }")
            remove_btn.clicked.connect(lambda: self.remove_item_row(item_widget))
            header_layout.addStretch()
            header_layout.addWidget(remove_btn)
        
        item_layout.addLayout(header_layout)
        
        # Product selector
        product_container = self.create_field_row("Product Name *", "")
        old_input = product_container.findChild(QLineEdit)
        product_container.layout().removeWidget(old_input)
        old_input.deleteLater()
        
        product_input = QComboBox()
        product_input.setEditable(True)
        product_input.setStyleSheet("QComboBox { padding: 10px; border: 1.5px solid #cbd5e1; border-radius: 8px; background: white; }")
        
        products = list(self.main_window.products_collection.find())
        product_input.addItem("Select product...", userData=None)
        for p in products:
            product_input.addItem(p.get("name", ""), userData=p)
            
        product_container.layout().addWidget(product_input)
        item_layout.addWidget(product_container)
        
        # Price and quantity
        price_qty_layout = QHBoxLayout()
        qty_container = self.create_field_row("Quantity *", "0")
        quantity_input = qty_container.findChild(QLineEdit)
        price_container = self.create_field_row("Price *", "0.00")
        price_input = price_container.findChild(QLineEdit)
        
        price_qty_layout.addWidget(qty_container)
        price_qty_layout.addWidget(price_container)
        item_layout.addLayout(price_qty_layout)
        
        def on_product_changed(index):
            if index > 0:
                p_data = product_input.itemData(index)
                if p_data:
                    price_input.setText(f"{p_data.get('price', 0.0):.2f}")
        product_input.currentIndexChanged.connect(on_product_changed)
        
        item_data = {
            'widget': item_widget,
            'product_input': product_input,
            'quantity_input': quantity_input,
            'price_input': price_input
        }
        self.items.append(item_data)
        self.items_container_layout.addWidget(item_widget)
        self.update_item_labels()

    def remove_item_row(self, item_widget):
        for i, item in enumerate(self.items):
            if item['widget'] == item_widget:
                self.items_container_layout.removeWidget(item_widget)
                item_widget.deleteLater()
                self.items.pop(i)
                break
        self.update_item_labels()

    def update_item_labels(self):
        for i, item in enumerate(self.items):
            header = item['widget'].layout().itemAt(0).layout()
            label = header.itemAt(0).widget()
            if isinstance(label, QLabel):
                label.setText(f"Item {i + 1}")

    def validate_inputs(self):
        if not self.selected_customer:
            self.set_status("⚠️ Please select a customer first.", error=True)
            return None
        
        items_data = []
        for i, item in enumerate(self.items):
            try:
                if isinstance(item['product_input'], QComboBox):
                    prod_name = item['product_input'].currentText().strip()
                    idx = item['product_input'].currentIndex()
                    hsn_code = "8459"
                    if idx > 0:
                        p_data = item['product_input'].itemData(idx)
                        if p_data:
                            hsn_code = p_data.get("hsn_code", "8459")
                else:
                    prod_name = item['product_input'].text().strip()
                    hsn_code = "8459"
                    
                qty = float(item['quantity_input'].text() or 0)
                price = float(item['price_input'].text() or 0)
                
                if prod_name and qty > 0 and price >= 0:
                    items_data.append({
                        "product_name": prod_name,
                        "hsn_code": hsn_code,
                        "quantity": qty,
                        "price": price
                    })
                else:
                    self.set_status(f"⚠️ Please fill valid details for Item {i + 1}.", error=True)
                    return None
            except ValueError:
                self.set_status(f"⚠️ Invalid quantity or price for Item {i + 1}.", error=True)
                return None
        
        return {
            "customer_name": self.selected_customer["customer_name"],
            "customer_id": self.selected_customer["_id"],
            "customer_email": self.selected_customer["email"],
            "customer_phone": self.selected_customer["phone"],
            "customer_address": self.selected_customer["address"],
            "customer_gstin": self.selected_customer.get("gstin", ""),
            "items": items_data,
            "timestamp": datetime.now(),
            "invoice_no": self.invoice_no_input.text().strip(),
            "invoice_date": self.Date_invoice.date().toString("dd/MM/yyyy"),
            "challan_no": self.challan_no.text().strip(),
            "challan_date": self.Date_challan.text().strip(),
            "po_no": self.po_no.text().strip(),
            "po_date": self.Date_po.text().strip(),
            "lr_no": self.lr_no.text().strip(),
            "lr_date": self.Date_lr.text().strip(),
            "vehicle_no": self.vehicle_no.text().strip(),
            "supply_date": self.supply_date.text().strip(),
            "payment_terms": self.payment_terms_input.text().strip(),
            "delivery_address": self.Add_del.currentText().strip(),
        }

    def save_draft(self):
        order = self.validate_inputs()
        if not order:
            return

        order["is_draft"] = True
        order["invoice_no"] = "DRAFT"

        try:
            if self.draft_id:
                self.collection.update_one({"_id": self.draft_id}, {"$set": order})
                self.set_status("✅ Draft updated successfully!", error=False)
            else:
                inserted = self.collection.insert_one(order)
                self.draft_id = inserted.inserted_id
                self.set_status("✅ Saved as draft successfully!", error=False)
        except Exception as e:
            self.set_status(f"❌ Error saving draft: {str(e)}", error=True)

    def save_order(self):
        order = self.validate_inputs()
        if not order:
            return

        try:
            order["is_draft"] = False
            # Get the actual next invoice number and increment counter
            actual_invoice_no = self.main_window.get_next_invoice_number()
            order["invoice_no"] = str(actual_invoice_no)  # Update the order with actual number
            
            if self.draft_id:
                self.collection.update_one({"_id": self.draft_id}, {"$set": order})
            else:
                self.collection.insert_one(order)
            self.set_status("✅ Order placed successfully!", error=False)

            reply = QMessageBox.question(
                self, "🎉 Success!", 
                "Order placed successfully!\n\nWould you like to generate the invoice now?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                filename = self.generate_invoice(order)
                if filename:
                    QMessageBox.information(self, "✅ Invoice Generated",
                        f"Invoice PDF has been generated successfully!\n\nSaved as: {filename}")
                else:
                    QMessageBox.warning(self, "⚠️ Invoice Not Generated",
                        "Invoice generation failed. Please try again.")
            else:
                self.clear_form()
                
        except Exception as e:
            self.set_status(f"❌ Error placing order: {str(e)}", error=True)

    def generate_invoice(self, order):
        try:
            return generate_invoice_pdf(order)
        except Exception as e:
            QMessageBox.critical(
                self,
                "❌ Invoice Generation Failed",
                f"Failed to generate invoice PDF.\n\nError: {str(e)}"
            )
            return None

    def clear_form(self):
        self.customer_search.clear()
        self.customer_details.clear()
        self.selected_customer = None
        self.challan_no.clear()
        self.po_no.clear()
        self.lr_no.clear()
        self.vehicle_no.clear()
        self.supply_date.clear()
        self.status_label.clear()
        self.payment_terms_input.clear()
        self.Add_del.clear()
        
        # Clear all items except the first one
        while len(self.items) > 1:
            self.remove_item_row(self.items[-1]['widget'])
        
        # Reset date fields to current date
        if hasattr(self.Date_invoice, 'setDate'):
            self.Date_invoice.setDate(QDate.currentDate())
        if hasattr(self.Date_challan, 'setDate'):
            self.Date_challan.setDate(QDate.currentDate())
        if hasattr(self.Date_po, 'setDate'):
            self.Date_po.setDate(QDate.currentDate())
        if hasattr(self.Date_lr, 'setDate'):
            self.Date_lr.setDate(QDate.currentDate())
        if hasattr(self.supply_date, 'setDate'):
            self.supply_date.setDate(QDate.currentDate())
        
        self.status_label.clear()
        self.payment_terms_input.clear()
        self.Add_del.clear()
        
        # Clear the first item
        if self.items:
            self.items[0]['product_input'].clear()
            self.items[0]['quantity_input'].clear()
            self.items[0]['price_input'].clear()
        
        # Refresh invoice number for next order
        self.auto_populate_invoice_number()
        
        self.set_status("🧹 Form cleared successfully!", error=False)
        QTimer.singleShot(3000, lambda: self.status_label.clear())

    def set_status(self, message, error=False):
        """Set status message with appropriate styling"""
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
