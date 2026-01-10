from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

class ContentArea(QWidget):
    def __init__(self):
        super().__init__()
        self.current_page_widget = None
        self.init_ui()
        
    def init_ui(self):
        self.setObjectName("contentArea")
        self.layout_main = QVBoxLayout(self)
        self.layout_main.setContentsMargins(24, 24, 24, 24)
        self.layout_main.setSpacing(20)
        
        # Stacked widget for different pages
        self.stacked_widget = QStackedWidget()
        self.layout_main.addWidget(self.stacked_widget)
        
        # Register different page widgets
        self.register_pages()
        
    def register_pages(self):
        """Register all available pages"""
        self.pages = {
            "dashboard": self.create_dashboard_page(),
            "inventory": self.create_inventory_page(),
            "sales": self.create_sales_page(),
            "customers": self.create_customers_page(),
            "reports": self.create_reports_page(),
            "settings": self.create_settings_page()
        }
        
        for page_name, widget in self.pages.items():
            self.stacked_widget.addWidget(widget)
            
    def load_page(self, page_name, user_data=None):
        """Load specific page by name"""
        if page_name in self.pages:
            index = self.stacked_widget.indexOf(self.pages[page_name])
            self.stacked_widget.setCurrentIndex(index)
            
            # Pass user data if needed
            if user_data and hasattr(self.pages[page_name], 'update_data'):
                self.pages[page_name].update_data(user_data)
                
    def create_dashboard_page(self):
        """Create dashboard page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # Welcome card
        welcome_card = self.create_welcome_card()
        layout.addWidget(welcome_card)
        
        # Stats cards
        stats_widget = self.create_stats_cards()
        layout.addWidget(stats_widget)
        
        # Charts and tables area
        charts_tables = self.create_charts_tables_area()
        layout.addWidget(charts_tables, 1)
        
        return widget
        
    def create_inventory_page(self):
        """Create inventory page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📦 Inventory Management - Coming Soon"))
        return widget
        
    def create_sales_page(self):
        """Create sales page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("💰 Sales Management - Coming Soon"))
        return widget
        
    def create_customers_page(self):
        """Create customers page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("👥 Customer Management - Coming Soon"))
        return widget
        
    def create_reports_page(self):
        """Create reports page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("📈 Reports & Analytics - Coming Soon"))
        return widget
        
    def create_settings_page(self):
        """Create settings page content"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("⚙️ Settings - Coming Soon"))
        return widget
        
    def create_welcome_card(self):
        """Create welcome card"""
        card = QWidget()
        card.setObjectName("welcomeCard")
        card.setMinimumHeight(120)
        
        layout = QHBoxLayout(card)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Text content
        text_widget = QWidget()
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        
        welcome_title = QLabel("Welcome back!")
        welcome_title.setObjectName("welcomeTitle")
        
        welcome_message = QLabel("Here's what's happening with your store today.")
        welcome_message.setObjectName("welcomeMessage")
        
        text_layout.addWidget(welcome_title)
        text_layout.addWidget(welcome_message)
        text_layout.addStretch()
        
        # Stats
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        
        today_stats = [
            ("Today's Sales", "$1,240", "+12%"),
            ("New Orders", "24", "+5%"),
            ("Visitors", "128", "+8%"),
        ]
        
        for title, value, change in today_stats:
            stat = self.create_mini_stat(title, value, change)
            stats_layout.addWidget(stat)
            
        text_layout.addWidget(stats_widget)
        
        layout.addWidget(text_widget, 2)
        
        return card
        
    def create_mini_stat(self, title, value, change):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        value_label = QLabel(value)
        value_label.setObjectName("miniStatValue")
        
        title_label = QLabel(title)
        title_label.setObjectName("miniStatTitle")
        
        change_label = QLabel(change)
        change_label.setObjectName("miniStatChange")
        
        layout.addWidget(value_label)
        layout.addWidget(title_label)
        layout.addWidget(change_label)
        
        return widget
        
    def create_stats_cards(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        stats = [
            ("Total Revenue", "$45,670", "+15.3%", "💰", "#4CAF50"),
            ("Total Orders", "1,248", "+8.7%", "📦", "#2196F3"),
            ("Products Sold", "5,423", "+12.5%", "📊", "#FF9800"),
            ("Customer Growth", "24%", "+5.2%", "👥", "#9C27B0"),
        ]
        
        for title, value, change, icon, color in stats:
            card = self.create_stat_card(title, value, change, icon, color)
            layout.addWidget(card)
            
        return widget
        
    def create_stat_card(self, title, value, change, icon, color):
        card = QWidget()
        card.setObjectName("statCard")
        card.setMinimumHeight(140)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("statIcon")
        
        title_label = QLabel(title)
        title_label.setObjectName("statTitle")
        
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        
        change_label = QLabel(change)
        change_label.setObjectName("statChange")
        
        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(change_label)
        
        return card
        
    def create_charts_tables_area(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        # Left column - Charts
        left_column = QWidget()
        left_layout = QVBoxLayout(left_column)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(20)
        
        sales_chart = self.create_chart_widget("Sales Overview")
        left_layout.addWidget(sales_chart, 1)
        
        # Right column - Tables
        right_column = QWidget()
        right_layout = QVBoxLayout(right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(20)
        
        recent_orders = self.create_table_widget("Recent Orders")
        right_layout.addWidget(recent_orders, 1)
        
        layout.addWidget(left_column, 2)
        layout.addWidget(right_column, 1)
        
        return widget
        
    def create_chart_widget(self, title):
        widget = QWidget()
        widget.setObjectName("chartWidget")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel(title)
        title_label.setObjectName("widgetTitle")
        
        chart_placeholder = QLabel("📈 Chart visualization area")
        chart_placeholder.setObjectName("chartPlaceholder")
        chart_placeholder.setAlignment(Qt.AlignCenter)
        chart_placeholder.setMinimumHeight(300)
        
        layout.addWidget(title_label)
        layout.addWidget(chart_placeholder, 1)
        
        return widget
        
    def create_table_widget(self, title):
        widget = QWidget()
        widget.setObjectName("tableWidget")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel(title)
        title_label.setObjectName("widgetTitle")
        
        table = QTableWidget(5, 4)
        table.setObjectName("dataTable")
        table.setHorizontalHeaderLabels(["Order ID", "Customer", "Amount", "Status"])
        
        sample_data = [
            ["#ORD-001", "John Doe", "$240.00", "Completed"],
            ["#ORD-002", "Jane Smith", "$180.50", "Processing"],
            ["#ORD-003", "Bob Johnson", "$320.00", "Pending"],
            ["#ORD-004", "Alice Brown", "$95.75", "Completed"],
            ["#ORD-005", "Charlie Wilson", "$420.00", "Processing"],
        ]
        
        for i, row in enumerate(sample_data):
            for j, cell in enumerate(row):
                item = QTableWidgetItem(cell)
                table.setItem(i, j, item)
                
        layout.addWidget(title_label)
        layout.addWidget(table, 1)
        
        return widget