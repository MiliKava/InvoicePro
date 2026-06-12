import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame, QInputDialog, QSizePolicy,
    QScrollArea, QGridLayout
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QPixmap

# Matplotlib embedded chart
import matplotlib
matplotlib.use("Qt5Agg")
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

from pymongo import MongoClient

# --- Project Modules ---
from src.ui.widgets import ModernButton
from src.ui.windows.backup_window import BackupWindow
from src.ui.windows.add_customer_window import AddCustomerWindow
from src.ui.windows.place_order_window import PlaceOrderWindow
from src.ui.windows.view_records_window import ViewRecordsWindow
from src.ui.windows.customer_history_window import CustomerHistoryWindow
from src.ui.windows.edit_template_window import EditTemplateWindow
from src.ui.windows.manage_products_window import ManageProductsWindow
from src.services.auth_service import AuthService
from src.ui.windows.login_dialog import AdminLoginDialog, ChangePasswordDialog


# ─────────────────────────────────────────────────────────────────────────────
#  Embedded chart widget
# ─────────────────────────────────────────────────────────────────────────────
class OrdersChart(FigureCanvas):
    """Matplotlib bar chart showing monthly orders embedded in Qt."""

    def __init__(self, parent=None, width=6, height=3):
        fig = Figure(figsize=(width, height), dpi=96, facecolor="#ffffff")
        self.axes = fig.add_subplot(111)
        fig.subplots_adjust(left=0.06, right=0.97, top=0.85, bottom=0.18)
        super().__init__(fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def plot(self, labels, values, title="Monthly Orders"):
        ax = self.axes
        ax.clear()
        ax.set_facecolor("#f8fafc")

        colors = ["#0d9488" if v == max(values) else "#99f6e4" for v in values] if values else ["#99f6e4"]
        bars = ax.bar(labels, values, color=colors, width=0.55, zorder=3)

        # Value labels on top of bars
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max(values, default=1) * 0.02,
                str(int(val)),
                ha="center", va="bottom",
                fontsize=9, color="#374151", fontweight="bold"
            )

        ax.set_title(title, fontsize=11, fontweight="bold", color="#111827", pad=10)
        ax.set_ylabel("Orders", fontsize=9, color="#6b7280")
        ax.tick_params(axis="x", labelsize=9, colors="#374151")
        ax.tick_params(axis="y", labelsize=9, colors="#6b7280")
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#e5e7eb")
        ax.spines["bottom"].set_color("#e5e7eb")
        ax.set_ylim(0, max(values, default=1) * 1.25 + 1)

        self.draw()


class RevenueChart(FigureCanvas):
    """Matplotlib line chart showing monthly revenue trend."""

    def __init__(self, parent=None, width=6, height=3):
        fig = Figure(figsize=(width, height), dpi=96, facecolor="#ffffff")
        self.axes = fig.add_subplot(111)
        fig.subplots_adjust(left=0.08, right=0.97, top=0.85, bottom=0.18)
        super().__init__(fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def plot(self, labels, values, title="Monthly Revenue"):
        ax = self.axes
        ax.clear()
        ax.set_facecolor("#f8fafc")

        if values:
            ax.fill_between(range(len(values)), values, alpha=0.15, color="#6366f1")
            ax.plot(range(len(values)), values, color="#6366f1", linewidth=2.5,
                    marker="o", markersize=6, markerfacecolor="#ffffff",
                    markeredgecolor="#6366f1", markeredgewidth=2, zorder=3)
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, fontsize=9)

        ax.set_title(title, fontsize=11, fontweight="bold", color="#111827", pad=10)
        ax.set_ylabel("Revenue (Rs.)", fontsize=9, color="#6b7280")
        ax.tick_params(axis="x", labelsize=9, colors="#374151")
        ax.tick_params(axis="y", labelsize=9, colors="#6b7280")
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#e5e7eb")
        ax.spines["bottom"].set_color("#e5e7eb")
        if values:
            ax.set_ylim(0, max(values, default=1) * 1.25 + 1)

        self.draw()


# ─────────────────────────────────────────────────────────────────────────────
#  Main Window
# ─────────────────────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("InvoicePro — Invoice Management System")
        self.setGeometry(100, 60, 1380, 860)
        self.setMinimumSize(1000, 700)
        self.setObjectName("MainWindow")
        self.setStyleSheet("#MainWindow { background-color: #f0f4f8; }")

        self.setup_database()
        self.setup_ui()
        self.update_current_invoice_display()
        self.refresh_dashboard()

    # ─── Database ────────────────────────────────────────────────────────────
    def setup_database(self):
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["invoice_db"]
        self.collection = self.db["invoices"]
        self.customers_collection = self.db["customers"]
        self.products_collection = self.db["products"]
        self.counters_collection = self.db["counters"]
        self.auth_service = AuthService(self.db)

    # ─── Root layout ─────────────────────────────────────────────────────────
    def setup_ui(self):
        root = QWidget()
        root.setObjectName("RootWidget")
        root.setStyleSheet("#RootWidget { background-color: #f0f4f8; }")
        self.setCentralWidget(root)

        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_sidebar())
        root_layout.addWidget(self._build_content_area(), 1)

    # ═════════════════════════════════════════════════════════════════════════
    #  SIDEBAR
    # ═════════════════════════════════════════════════════════════════════════
    def _build_sidebar(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(230)
        sidebar.setObjectName("Sidebar")
        sidebar.setStyleSheet("""
            #Sidebar {
                background-color: #ffffff;
                border-right: 1px solid #e2e8f0;
            }
        """)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Brand
        brand = QWidget()
        brand.setFixedHeight(68)
        brand.setStyleSheet("background:#ffffff; border-bottom:1px solid #e2e8f0;")
        bl = QHBoxLayout(brand)
        bl.setContentsMargins(20, 0, 20, 0)
        logo = QLabel()
        logo.setFixedSize(34, 34)
        logo.setAlignment(Qt.AlignCenter)
        pixmap = QPixmap("assets/images/logo.png")
        if not pixmap.isNull():
            # Scale pixmap to fit the label, keeping aspect ratio smooth
            logo.setPixmap(pixmap.scaled(34, 34, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo.setText("IN")
            logo.setStyleSheet("""
                QLabel {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #0d9488,stop:1 #10b981);
                    border-radius: 8px;
                    color: #ffffff;
                    font-size: 13px;
                    font-weight: 800;
                    letter-spacing: 0.5px;
                }
            """)
        brand_name = QLabel("InvoicePro")
        brand_name.setStyleSheet("""
            QLabel {
                font-size: 17px; font-weight: 700; color: #111827;
                background: transparent; border: none; margin-left: 8px;
            }
        """)
        bl.addWidget(logo)
        bl.addWidget(brand_name)
        bl.addStretch()
        layout.addWidget(brand)

        # Nav label
        lbl = QLabel("NAVIGATION")
        lbl.setStyleSheet("""
            QLabel {
                color:#94a3b8; font-size:10px; font-weight:700;
                letter-spacing:1.5px; background:transparent; border:none;
                padding:18px 20px 8px 20px;
            }
        """)
        layout.addWidget(lbl)

        # Nav items  (no emojis — use clean text with accent indicator)
        nav = [
            ("Add Customer",     "#0d9488", self.open_add_customer),
            ("Manage Products",  "#ec4899", self.open_manage_products),
            ("New Order",        "#10b981", self.open_place_order),
            ("View Records",     "#6366f1", self.open_view_records),
            ("Customer History", "#f59e0b", self.open_check_history),
            ("Data Backup",      "#64748b", self.open_backup_window),
            ("Edit Template",    "#8b5cf6", self.open_edit_template),
            ("Change Admin PIN", "#ef4444", self.open_change_pin),
        ]
        for label, accent, cb in nav:
            btn = self._nav_btn(label, accent)
            btn.clicked.connect(cb)
            layout.addWidget(btn)

        layout.addStretch()

        # Invoice counter
        inv_card = self._invoice_counter_card()
        layout.addWidget(inv_card)

        # Reset button
        reset_btn = QPushButton("Reset Invoice Number")
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.setFixedHeight(42)
        reset_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #f59e0b,stop:1 #d97706);
                border: none; border-radius: 0;
                color: #ffffff; font-size: 13px; font-weight: 600;
                padding: 0 18px;
            }
            QPushButton:hover { background: #fbbf24; }
            QPushButton:pressed { background: #b45309; }
        """)
        reset_btn.clicked.connect(self.reset_invoice_counter)
        layout.addWidget(reset_btn)

        return sidebar

    def _nav_btn(self, label, accent):
        btn = QPushButton(label)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(46)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                border-left: 3px solid transparent;
                border-radius: 0;
                color: #4b5563;
                font-size: 13px;
                font-weight: 500;
                text-align: left;
                padding: 0 18px;
            }}
            QPushButton:hover {{
                background-color: #f0fdfa;
                border-left: 3px solid {accent};
                color: {accent};
                font-weight: 600;
            }}
        """)
        return btn

    def _invoice_counter_card(self):
        card = QWidget()
        card.setStyleSheet("""
            QWidget {
                background-color: #f0fdfa;
                border-top: 1px solid #e2e8f0;
                border-bottom: 1px solid #e2e8f0;
            }
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 12, 20, 12)
        cl.setSpacing(3)

        top = QLabel("Current Invoice")
        top.setStyleSheet("color:#64748b; font-size:10px; font-weight:600; letter-spacing:0.5px; background:transparent; border:none;")
        cl.addWidget(top)

        self.current_invoice_label = QLabel("—")
        self.current_invoice_label.setStyleSheet("color:#0d9488; font-size:22px; font-weight:700; background:transparent; border:none;")
        cl.addWidget(self.current_invoice_label)

        self.next_invoice_label = QLabel("")
        self.next_invoice_label.setStyleSheet("color:#94a3b8; font-size:11px; background:transparent; border:none;")
        cl.addWidget(self.next_invoice_label)

        return card

    # ═════════════════════════════════════════════════════════════════════════
    #  CONTENT AREA
    # ═════════════════════════════════════════════════════════════════════════
    def _build_content_area(self):
        content = QWidget()
        content.setStyleSheet("background-color: #f0f4f8;")
        vl = QVBoxLayout(content)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(0)

        vl.addWidget(self._build_topbar())

        # Scrollable dashboard body
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        body_wrapper = QWidget()
        body_wrapper.setStyleSheet("background: #f0f4f8;")
        self.body_layout = QVBoxLayout(body_wrapper)
        self.body_layout.setContentsMargins(32, 28, 32, 28)
        self.body_layout.setSpacing(24)

        self._build_dashboard_body()

        scroll.setWidget(body_wrapper)
        vl.addWidget(scroll, 1)
        return content

    def _build_topbar(self):
        bar = QWidget()
        bar.setFixedHeight(68)
        bar.setObjectName("TopBar")
        bar.setStyleSheet("#TopBar { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0d9488,stop:1 #059669); border-bottom:1px solid #e2e8f0; }")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(32, 0, 32, 0)

        title = QLabel("Dashboard")
        title.setStyleSheet("font-size:20px; font-weight:700; color:#111827; background:transparent; border:none;")

        dot = QLabel("·")
        dot.setStyleSheet("color:#d1d5db; font-size:20px; background:transparent; border:none; margin:0 6px;")

        sub = QLabel("Invoice Management System")
        sub.setStyleSheet("font-size:13px; color:#9ca3af; background:transparent; border:none;")

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setFixedHeight(34)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: 1.5px solid #e2e8f0;
                border-radius: 7px; color: #374151; font-size: 12px;
                font-weight: 600; padding: 0 14px;
            }
            QPushButton:hover { background: #f9fafb; border-color: #0d9488; color: #0d9488; }
        """)
        self.refresh_btn.clicked.connect(self.refresh_dashboard)

        self.unlock_btn = QPushButton("Unlock Dashboard")
        self.unlock_btn.setCursor(Qt.PointingHandCursor)
        self.unlock_btn.setFixedHeight(34)
        self.unlock_btn.setStyleSheet("""
            QPushButton {
                background: #f59e0b; border: 1.5px solid #d97706;
                border-radius: 7px; color: #ffffff; font-size: 12px;
                font-weight: 600; padding: 0 14px;
            }
            QPushButton:hover { background: #d97706; }
        """)
        self.unlock_btn.clicked.connect(self.unlock_dashboard)

        bl.addWidget(title)
        bl.addWidget(dot)
        bl.addWidget(sub)
        bl.addStretch()
        bl.addWidget(self.unlock_btn)
        bl.addWidget(self.refresh_btn)
        return bar

    # ─── Dashboard body ───────────────────────────────────────────────────────
    def _build_dashboard_body(self):
        layout = self.body_layout

        # ── Banner ──────────────────────────────────────────────────────────
        banner = self._build_banner()
        layout.addWidget(banner)

        # ── KPI cards ───────────────────────────────────────────────────────
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(16)

        self.kpi_customers  = self._kpi_card("Total Customers",  "—", "#0d9488",  "Registered accounts")
        self.kpi_orders     = self._kpi_card("Total Orders",     "—", "#6366f1",  "All-time invoices")
        self.kpi_revenue    = self._kpi_card("Current Month Revenue", "—", "#10b981",  "Sum of current month invoices")
        self.kpi_this_month = self._kpi_card("This Month Orders",       "—", "#f59e0b",  "Orders placed in current month")
        self.kpi_growth     = self._kpi_card("MoM Growth",       "—", "#ef4444",  "vs previous month")

        for card in [self.kpi_customers, self.kpi_orders, self.kpi_revenue,
                     self.kpi_this_month, self.kpi_growth]:
            kpi_row.addWidget(card)

        layout.addLayout(kpi_row)

        # ── Charts row ──────────────────────────────────────────────────────
        charts_row = QHBoxLayout()
        charts_row.setSpacing(16)

        # Orders bar chart card
        orders_chart_card, self.orders_chart = self._chart_card("Monthly Orders", OrdersChart)
        charts_row.addWidget(orders_chart_card, 3)

        # Revenue line chart card
        rev_chart_card, self.revenue_chart = self._chart_card("Monthly Revenue", RevenueChart)
        charts_row.addWidget(rev_chart_card, 3)

        layout.addLayout(charts_row)

        # ── Quick actions ────────────────────────────────────────────────────
        actions_label = QLabel("Quick Actions")
        actions_label.setStyleSheet("font-size:12px; font-weight:700; color:#64748b; letter-spacing:0.8px; background:transparent;")
        layout.addWidget(actions_label)

        actions_row = QHBoxLayout()
        actions_row.setSpacing(14)

        action_data = [
            ("Add Customer",     "#0d9488", "Register a new customer",         self.open_add_customer),
            ("New Order",        "#10b981", "Create an invoice for a customer", self.open_place_order),
            ("View Records",     "#6366f1", "Browse all invoices & orders",     self.open_view_records),
            ("Customer History", "#f59e0b", "Order history & customer details", self.open_check_history),
            ("Data Backup",      "#64748b", "Export data to Excel",             self.open_backup_window),
            ("Edit Template",    "#8b5cf6", "Edit invoice HTML template",       self.open_edit_template),
        ]
        for title, accent, desc, cb in action_data:
            actions_row.addWidget(self._action_card(title, accent, desc, cb))

        layout.addLayout(actions_row)
        layout.addStretch()

    # ─── Individual builders ──────────────────────────────────────────────────
    def _build_banner(self):
        banner = QWidget()
        banner.setObjectName("Banner")
        banner.setFixedHeight(100)
        banner.setStyleSheet("""
            #Banner {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0d9488,stop:1 #059669);
                border-radius: 14px;
            }
        """)
        bl = QHBoxLayout(banner)
        bl.setContentsMargins(32, 0, 32, 0)

        lc = QVBoxLayout()
        lc.setSpacing(3)
        welcome = QLabel("Welcome back")
        welcome.setStyleSheet("color:rgba(255,255,255,0.75); font-size:12px; background:transparent; border:none;")
        title_lbl = QLabel("Invoice Management System")
        title_lbl.setStyleSheet("color:#ffffff; font-size:21px; font-weight:700; background:transparent; border:none;")
        lc.addWidget(welcome)
        lc.addWidget(title_lbl)

        rc = QVBoxLayout()
        rc.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        today_lbl = QLabel(datetime.now().strftime("%A, %d %B %Y"))
        today_lbl.setStyleSheet("color:rgba(255,255,255,0.8); font-size:12px; background:transparent; border:none;")
        rc.addWidget(today_lbl)

        bl.addLayout(lc)
        bl.addStretch()
        bl.addLayout(rc)
        return banner

    def _kpi_card(self, title, value, accent, subtitle=""):
        card = QFrame()
        card.setObjectName("KPICard")
        card.setStyleSheet("""
            QFrame#KPICard {
                background: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
            }
        """)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        card.setFixedHeight(110)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 16, 20, 16)
        cl.setSpacing(4)

        # Top row: title + accent dot
        top_row = QHBoxLayout()
        lbl = QLabel(title)
        lbl.setStyleSheet(f"color:#6b7280; font-size:11px; font-weight:600; letter-spacing:0.5px; background:transparent; border:none;")
        dot = QLabel()
        dot.setFixedSize(8, 8)
        dot.setStyleSheet(f"background:{accent}; border-radius:4px; border:none;")
        top_row.addWidget(lbl)
        top_row.addStretch()
        top_row.addWidget(dot)
        cl.addLayout(top_row)

        val_lbl = QLabel(value)
        val_lbl.setObjectName("val")
        val_lbl.setStyleSheet(f"color:#111827; font-size:26px; font-weight:700; background:transparent; border:none;")
        cl.addWidget(val_lbl)

        sub_lbl = QLabel(subtitle)
        sub_lbl.setObjectName("sub")
        sub_lbl.setStyleSheet("color:#9ca3af; font-size:11px; background:transparent; border:none;")
        cl.addWidget(sub_lbl)

        # Store references to update later
        card._val_lbl = val_lbl
        card._sub_lbl = sub_lbl
        card._accent  = accent
        return card

    def _update_kpi(self, card, value, subtitle=None, accent=None):
        card._val_lbl.setText(str(value))
        if subtitle is not None:
            card._sub_lbl.setText(subtitle)
        if accent is not None:
            card._val_lbl.setStyleSheet(
                f"color:{accent}; font-size:26px; font-weight:700; background:transparent; border:none;"
            )

    def _chart_card(self, title, ChartClass):
        card = QFrame()
        card.setObjectName("ChartCard")
        card.setStyleSheet("""
            QFrame#ChartCard {
                background: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
            }
        """)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(20, 16, 20, 12)
        cl.setSpacing(8)

        hdr = QLabel(title)
        hdr.setStyleSheet("font-size:13px; font-weight:700; color:#111827; background:transparent; border:none;")
        cl.addWidget(hdr)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color:#f1f5f9;")
        cl.addWidget(sep)

        chart = ChartClass()
        chart.setMinimumHeight(220)
        cl.addWidget(chart)

        return card, chart

    def _action_card(self, title, accent, desc, callback):
        card = QFrame()
        card.setObjectName("ActionCard")
        card.setStyleSheet(f"""
            QFrame#ActionCard {{
                background: #ffffff;
                border: 1.5px solid #e2e8f0;
                border-radius: 12px;
            }}
            QFrame#ActionCard:hover {{
                border-color: {accent};
            }}
        """)
        card.setCursor(Qt.PointingHandCursor)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(18, 18, 18, 16)
        cl.setSpacing(8)

        # Accent bar
        bar = QFrame()
        bar.setFixedSize(32, 4)
        bar.setStyleSheet(f"background:{accent}; border-radius:2px; border:none;")
        cl.addWidget(bar)

        t = QLabel(title)
        t.setStyleSheet(f"color:#111827; font-size:14px; font-weight:700; background:transparent; border:none;")
        t.setWordWrap(True)
        cl.addWidget(t)

        d = QLabel(desc)
        d.setStyleSheet("color:#6b7280; font-size:11px; background:transparent; border:none;")
        d.setWordWrap(True)
        cl.addWidget(d)

        cl.addStretch()

        btn = QPushButton("Open")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(34)
        btn.setStyleSheet(f"""
            QPushButton {{
                background: {accent}1a;
                color: {accent};
                border: 1.5px solid {accent}50;
                border-radius: 7px;
                font-size: 12px; font-weight: 700;
                padding: 0 12px;
            }}
            QPushButton:hover {{
                background: {accent};
                color: #ffffff;
                border-color: {accent};
            }}
        """)
        btn.clicked.connect(callback)
        cl.addWidget(btn)

        return card

    # ═════════════════════════════════════════════════════════════════════════
    #  DATA — refresh dashboard metrics
    # ═════════════════════════════════════════════════════════════════════════
    def refresh_dashboard(self):
        """Pull live stats from MongoDB and update all dashboard widgets."""
        try:
            # ── KPI values ──────────────────────────────────────────────────
            total_customers = self.customers_collection.count_documents({})
            total_orders    = self.collection.count_documents({})

            # This month's orders
            now = datetime.now()
            month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            this_month_orders_cursor = list(self.collection.find(
                {"timestamp": {"$gte": month_start}},
                {"items": 1, "price": 1, "quantity": 1}
            ))
            
            this_month_orders = len(this_month_orders_cursor)
            
            if getattr(self, 'dashboard_unlocked', False):
                current_month_revenue = 0.0
                for order in this_month_orders_cursor:
                    if "items" in order and order["items"]:
                        current_month_revenue += sum(
                            float(i.get("quantity", 0)) * float(i.get("price", 0))
                            for i in order["items"]
                        )
                    else:
                        current_month_revenue += float(order.get("quantity", 0)) * float(order.get("price", 0))
                revenue_display = f"Rs.{current_month_revenue:,.0f}"
            else:
                revenue_display = "Locked (Admin)"

            # Previous month logic
            prev_month_end   = month_start - timedelta(seconds=1)
            prev_month_start = prev_month_end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            prev_month_orders = self.collection.count_documents(
                {"timestamp": {"$gte": prev_month_start, "$lte": prev_month_end}}
            )

            if prev_month_orders > 0:
                growth = ((this_month_orders - prev_month_orders) / prev_month_orders) * 100
                growth_text = f"+{growth:.1f}%" if growth >= 0 else f"{growth:.1f}%"
                growth_accent = "#10b981" if growth >= 0 else "#ef4444"
            elif this_month_orders > 0:
                growth_text = "+100%"
                growth_accent = "#10b981"
            else:
                growth_text = "0%"
                growth_accent = "#64748b"

            # Update KPI cards
            self._update_kpi(self.kpi_customers,  str(total_customers),  "Registered accounts")
            self._update_kpi(self.kpi_orders,     str(total_orders),     "All-time invoices")
            self._update_kpi(self.kpi_revenue,    revenue_display,       f"In {now.strftime('%B %Y')}")
            self._update_kpi(self.kpi_this_month, str(this_month_orders), f"In {now.strftime('%B %Y')}")
            self._update_kpi(self.kpi_growth,     growth_text,
                             f"vs {prev_month_end.strftime('%B %Y')}",
                             accent=growth_accent)

            # ── Chart data (last 7 months) ────────────────────────────────
            labels, order_counts, revenue_vals = self._last_n_months_data(7)

            self.orders_chart.plot(labels, order_counts, title="Monthly Orders")
            self.revenue_chart.plot(labels, revenue_vals, title="Monthly Revenue (Rs.)")

        except Exception as e:
            print(f"Dashboard refresh error: {e}")

    def _last_n_months_data(self, n=7):
        """Return (labels, order_counts, revenue_values) for the last n months."""
        now = datetime.now()
        labels, order_counts, revenue_vals = [], [], []

        for i in range(n - 1, -1, -1):
            # Compute month start/end
            target = now.replace(day=1) - timedelta(days=i * 28)
            target = target.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if target.month == 12:
                next_m = target.replace(year=target.year + 1, month=1)
            else:
                next_m = target.replace(month=target.month + 1)

            labels.append(target.strftime("%b %y"))

            orders = list(self.collection.find(
                {"timestamp": {"$gte": target, "$lt": next_m}},
                {"items": 1, "price": 1, "quantity": 1}
            ))
            order_counts.append(len(orders))

            rev = 0.0
            for o in orders:
                if "items" in o and o["items"]:
                    rev += sum(float(item.get("quantity", 0)) * float(item.get("price", 0))
                               for item in o["items"])
                else:
                    rev += float(o.get("quantity", 0)) * float(o.get("price", 0))
            revenue_vals.append(rev)

        return labels, order_counts, revenue_vals

    # ═════════════════════════════════════════════════════════════════════════
    #  Invoice counter logic (unchanged)
    # ═════════════════════════════════════════════════════════════════════════
    def update_current_invoice_display(self):
        current = self.get_current_invoice_number()
        self.current_invoice_label.setText(f"#{current}")
        self.next_invoice_label.setText(f"Next: #{current + 1}")

    def get_next_invoice_number_preview(self):
        try:
            doc = self.counters_collection.find_one({"_id": "invoice_counter"})
            return (doc["value"] + 1) if doc else 1
        except Exception as e:
            print(f"Error: {e}")
            return 1

    def get_next_invoice_number(self):
        doc = self.counters_collection.find_one({"_id": "invoice_counter"})
        if not doc:
            self.counters_collection.insert_one({"_id": "invoice_counter", "value": 1})
            self.update_current_invoice_display()
            return 1
        new_val = doc["value"] + 1
        self.counters_collection.update_one({"_id": "invoice_counter"}, {"$set": {"value": new_val}})
        self.update_current_invoice_display()
        return new_val

    def get_current_invoice_number(self):
        try:
            doc = self.counters_collection.find_one({"_id": "invoice_counter"})
            return doc["value"] if doc else 0
        except Exception as e:
            print(f"Error: {e}")
            return 0

    def reset_invoice_counter(self):
        verify = QMessageBox.question(
            self, "Admin Verification",
            "This action requires administrator privileges.\n\nAre you an administrator?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if verify != QMessageBox.Yes:
            return
        password, ok = QInputDialog.getText(self, "Admin Password", "Enter administrator password:", QLineEdit.Password)
        if not ok:
            return
        if password != "admin123":
            QMessageBox.critical(self, "Access Denied", "Incorrect password. Access denied.")
            return
        self.proceed_with_reset()

    def proceed_with_reset(self):
        confirm = QMessageBox.question(
            self, "Reset Invoice Counter",
            "Are you sure you want to reset the invoice counter to 1?\n\nThe next invoice will be numbered 1.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                self.counters_collection.update_one(
                    {"_id": "invoice_counter"}, {"$set": {"value": 0}}, upsert=True
                )
                self.update_current_invoice_display()
                QMessageBox.information(self, "Reset Complete", "Invoice counter has been reset to 1.")
            except Exception as e:
                QMessageBox.critical(self, "Reset Failed", f"Failed to reset counter.\n\nError: {str(e)}")

    def darken_color(self, hex_color, factor=0.2):
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        return f"#{int(r*(1-factor)):02x}{int(g*(1-factor)):02x}{int(b*(1-factor)):02x}"

    # ─── Window openers (unchanged) ──────────────────────────────────────────
    def open_backup_window(self):
        self.backup_window = BackupWindow(self.customers_collection, self.collection)
        self.backup_window.show()

    def open_add_customer(self):
        self.add_customer_window = AddCustomerWindow(self.customers_collection)
        self.add_customer_window.show()

    def open_manage_products(self):
        self.manage_products_win = ManageProductsWindow(self.products_collection)
        self.manage_products_win.show()

    def open_place_order(self, draft_data=None):
        self.place_order_window = PlaceOrderWindow(self.collection, self.customers_collection, self, draft_data=draft_data)
        self.place_order_window.show()

    def open_view_records(self):
        self.view_window = ViewRecordsWindow(self.collection, self)
        self.view_window.auth_service = self.auth_service
        self.view_window.show()

    def open_check_history(self):
        self.history_window = CustomerHistoryWindow(self.customers_collection, self.collection)
        self.history_window.show()

    def open_edit_template(self):
        dialog = AdminLoginDialog(self.auth_service, self)
        if dialog.exec_():
            self.edit_template_window = EditTemplateWindow()
            self.edit_template_window.show()

    def open_change_pin(self):
        dialog = ChangePasswordDialog(self.auth_service, self)
        dialog.exec_()

    def unlock_dashboard(self):
        if not getattr(self, 'dashboard_unlocked', False):
            dialog = AdminLoginDialog(self.auth_service, self)
            if dialog.exec_():
                self.dashboard_unlocked = True
                self.refresh_dashboard()
                self.unlock_btn.setText("Dashboard Unlocked")
                self.unlock_btn.setEnabled(False)
