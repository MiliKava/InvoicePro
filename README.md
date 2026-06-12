# 🧾 InvoicePro — Invoice Management System

A professional, feature-rich **Desktop Application** built with **Python & PyQt5** for managing invoices, customers, products, and monthly revenue. Designed for small businesses and manufacturers, with automated GST calculation, PDF generation, and a modern dashboard.

---

## 📸 Screenshots

| Dashboard | New Order | Invoice PDF |
|:---------:|:---------:|:-----------:|
| ![Dashboard](screenshots/dashboard.png) | ![New Order](screenshots/new_order.png) | ![Invoice](screenshots/invoice.png) |

| Customer Records | Edit Invoice | Manage Products |
|:----------------:|:----------------:|:---------------:|
| ![Records](screenshots/records.png) | ![History](screenshots/edit_invoice.png) | ![Products](screenshots/products.png) |

---

## ✨ Features

### 📊 Dashboard
- Live **KPI cards** showing Total Customers, Total Orders, Current Month Revenue, and MoM Growth
- **Revenue** is locked behind an Admin PIN for privacy
- Interactive **bar and line charts** for monthly order trends and revenue visualization
- One-click **Refresh** and **Unlock Dashboard** buttons

### 🧾 Invoice Generation
- Create professional, **GST-compliant PDF invoices** using customizable HTML/CSS Jinja2 templates
- Support for **multi-item orders** with auto-calculated subtotals
- Automated **CGST/SGST** (intra-state) and **IGST** (inter-state) calculations based on company and customer GSTINs
- Amount auto-converted to words (e.g., "Rupees Twelve Thousand Five Hundred Only")
- Invoices are exported to the `exports/` folder automatically
- Editable fields: Invoice No, Challan No, PO No, LR No, Vehicle No, Delivery Address, Payment Terms

### 👥 Customer Management
- Add, edit, and delete customer records
- **Validated** email and phone number fields (regex-checked on save)
- Store Name, Email, Phone, Address, and GSTIN per customer
- Duplicate customer name prevention

### 📦 Product Management
- Maintain a product/inventory catalog with Name, HSN Code, and Base Price
- Product dropdown in the New Order screen auto-fills price on selection

### 📋 Order & Records Management
- **View all orders** in a searchable, sortable table
- Filter by customer name with live search
- Per-order **Payment Status** tracking: Paid, Partial, Unpaid
- Save orders as **Drafts** and resume editing later
- Generate PDF invoices directly from the records view

### 📜 Customer History
- View complete order history per customer
- Filterable and sortable by date, amount, and status

### 💾 Data Backup
- Export all customer and invoice data to **Excel** for offline record keeping

### 🔐 Admin Authentication (Action-Based)
- No sign-up required — single admin PIN system
- Sensitive actions are **PIN-protected**:
  - Viewing the Revenue figure on the Dashboard
  - Editing invoice templates
  - Deleting any invoice record
- Default PIN: `admin123` (changeable from the sidebar)

### ✏️ Template Editor
- Edit company name, bank details, GSTIN, and terms & conditions from within the app
- All settings are stored in `templates/invoice_settings.json`

---

## 🛠️ Tech Stack

<div align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PyQt5-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5" />
  <img src="https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB" />
  <img src="https://img.shields.io/badge/Jinja2-B41717?style=for-the-badge&logo=jinja&logoColor=white" alt="Jinja2" />
</div>
<br/>

| Layer | Technology |
|-------|------------|
| **Language** | Python 3.9+ |
| **UI Framework** | PyQt5 |
| **Database** | MongoDB (via PyMongo) |
| **PDF Generation** | WeasyPrint + Jinja2 HTML templates |
| **Charts** | Matplotlib (embedded via Qt5Agg backend) |
| **Amount to Words** | num2words (Indian locale) |
| **Auth** | SHA-256 password hashing (hashlib) |

---

## 🏗️ Project Architecture

```text
Desktop APP/
├── main.py                         # Application entry point
├── requirements.txt
├── .gitignore
│
├── templates/                      # Invoice HTML templates & settings
│   ├── invoice_settings.json       # Company name, bank details, GSTIN
│   ├── invoice_template.html       # Primary invoice template
│   └── invoice_template_1.html     # Alternate invoice template
│
├── assets/                         # App icons and images
│   ├── images/
│   └── icons/
│
├── exports/                        # All generated PDF invoices saved here
│
└── src/
    ├── helpers.py                  # Utility functions (sanitize, num-to-words)
    ├── services/
    │   ├── pdf_service.py          # PDF generation logic (Jinja2 + WeasyPrint)
    │   └── auth_service.py         # Admin PIN hashing and verification
    └── ui/
        ├── theme.py                # Global stylesheet / design tokens
        ├── widgets.py              # Reusable custom widgets (ModernButton etc.)
        └── windows/
            ├── main_window.py          # Main app window & dashboard
            ├── place_order_window.py   # New order / invoice creation
            ├── view_records_window.py  # View, search & manage all orders
            ├── add_customer_window.py  # Add new customer
            ├── edit_customer_window.py # Edit existing customer
            ├── customer_history_window.py # Per-customer order history
            ├── manage_products_window.py  # Product/inventory catalog
            ├── edit_template_window.py    # Edit invoice template settings
            ├── backup_window.py           # Excel export/backup
            └── login_dialog.py            # Admin PIN dialogs
```

---

## 🚀 Setup & Installation

### Step 1 — Prerequisites

Before cloning, make sure you have the following installed:

1. **Python 3.9+** → [Download](https://www.python.org/downloads/)
2. **MongoDB Community Server** → [Download](https://www.mongodb.com/try/download/community)
   - Install with default settings (port `27017`)
   - Optionally install **MongoDB Compass** for a visual database browser
3. **GTK3 for Windows** (required by WeasyPrint for PDF generation) → Follow the [WeasyPrint Windows Guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows)

---

### Step 2 — Clone the Repository

```bash
git clone https://github.com/MiliKava/InvoicePro.git
cd "Desktop APP"
```

---

### Step 3 — Create a Virtual Environment

```bash
python -m venv myenv
```

**Activate it:**

- **Windows (CMD):** `myenv\Scripts\activate`
- **Windows (PowerShell):** `myenv\Scripts\Activate.ps1`

---

### Step 4 — Install Dependencies

```bash
pip install -r requirements.txt
```

---

### Step 5 — Start MongoDB

Make sure your local MongoDB service is running. It usually starts automatically after installation. You can verify by opening **MongoDB Compass** and connecting to `mongodb://localhost:27017`.

> **No manual database setup required.** The application automatically creates the `invoice_db` database and all collections (`invoices`, `customers`, `products`, `counters`, `admin_settings`) on its first run.

---

### Step 6 — Run the Application

```bash
python main.py
```

---

## ⚙️ Configuration

### MongoDB Connection
The default connection string is `mongodb://localhost:27017/`. To use a remote or cloud database (e.g., MongoDB Atlas):

1. Open `src/ui/windows/main_window.py`
2. Find the `setup_database()` method
3. Replace the connection string:
   ```python
   self.client = MongoClient("your-atlas-connection-string-here")
   ```

### Invoice Template Settings
Edit company name, bank details, GSTIN, and terms & conditions from within the app via **Quick Actions → Edit Template** (Admin PIN required), or directly in `templates/invoice_settings.json`.

---

## 🔐 Default Admin PIN

```text
admin123
```

> **Change it immediately** after first run via **Quick Actions → Change Admin PIN** in the sidebar.

---

## ⚠️ Important Notice

This project is **not for public use** and cannot be used by anyone. It is specifically developed for a client (**XYZ**) for now.

---

## 👨‍💻 Authors

- **Nigam Vaghani**
- **Milii Kava**
