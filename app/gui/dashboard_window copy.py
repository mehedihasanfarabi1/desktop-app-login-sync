from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from app.gui.frameless_window import FramelessWindow
import random
import sqlite3

class DashboardWindow(FramelessWindow):
    def __init__(self, user_data, is_online=False):
        super().__init__()
        self.user_data = user_data
        self.is_online = is_online
        
        # Window setup
        self.setWindowTitle(f"Dashboard - {user_data.get('email', 'User')}")
        self.setup_responsive_window()
        self.center_on_screen()
        
        # Setup dashboard UI
        self.setup_dashboard_ui()
        
        # Add online/offline status indicator in title bar
        self.setup_network_status()
        
        # Fade in animation
        self.setWindowOpacity(0)
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
        self.fade_animation.start()
        
    def setup_network_status(self):
        """Setup network status indicator in title bar"""
        self.network_status_label = QLabel()
        self.network_status_label.setObjectName("networkStatusLabel")
        self.network_status_label.setAlignment(Qt.AlignCenter)
        self.update_network_status()
        
        # Add to title bar if exists
        if hasattr(self, 'title_layout'):
            self.title_layout.insertWidget(1, self.network_status_label)
            
    def update_network_status(self):
        """Update network status display"""
        if self.is_online:
            self.network_status_label.setText("🟢 Online")
            self.network_status_label.setStyleSheet("""
                #networkStatusLabel {
                    color: #27ae60;
                    background-color: #e8f8f0;
                    padding: 2px 8px;
                    border-radius: 10px;
                    font-size: 11px;
                    font-weight: 500;
                }
            """)
        else:
            self.network_status_label.setText("🔴 Offline")
            self.network_status_label.setStyleSheet("""
                #networkStatusLabel {
                    color: #e74c3c;
                    background-color: #fdedec;
                    padding: 2px 8px;
                    border-radius: 10px;
                    font-size: 11px;
                    font-weight: 500;
                }
            """)
        
    def setup_responsive_window(self):
        screen = QGuiApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()

        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()

        # -------------------------
        # Screen-based logic
        # -------------------------
        if screen_width <= 1366:  
            # Laptop (HD / small screens)
            self.resize(
                int(screen_width * 0.95),
                int(screen_height * 0.90)
            )

        elif screen_width <= 1920:
            # Desktop / Full HD
            self.resize(
                int(screen_width * 0.90),
                int(screen_height * 0.88)
            )

        else:
            # Large / 2K / 4K monitors
            self.resize(
                int(screen_width * 0.85),
                int(screen_height * 0.85)
            )

        # Safety minimum
        self.setMinimumSize(900, 600)
        
    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        window_geometry = self.geometry()
        x = (screen.width() - window_geometry.width()) // 2
        y = (screen.height() - window_geometry.height()) // 2
        self.move(x, y)
        
    def setup_dashboard_ui(self):
        # Clear any existing widgets
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Main layout
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Create main content
        content_widget = self.create_content_widget()
        main_layout.addWidget(content_widget, 1)
        
        # Add to content layout
        self.content_layout.addWidget(main_widget)
        
        # Apply dashboard styles
        self.set_dashboard_styles()
        
    def create_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(260)
        sidebar.setMaximumWidth(320)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # User profile section
        profile_widget = QWidget()
        profile_widget.setObjectName("profileWidget")
        profile_layout = QVBoxLayout(profile_widget)
        profile_layout.setContentsMargins(5, 5, 5, 5)
        profile_layout.setSpacing(2)
        profile_layout.setAlignment(Qt.AlignCenter)
        
        # User avatar
        # avatar_label = QLabel("👤")
        # avatar_label.setObjectName("avatarLabel")
        # avatar_label.setAlignment(Qt.AlignCenter)
        
        # User info
        user_name = self.user_data.get('email', 'User').split('@')[0].title()
        name_label = QLabel(user_name)
        name_label.setObjectName("userName")
        name_label.setAlignment(Qt.AlignCenter)
        
        email_label = QLabel(self.user_data.get('email', ''))
        email_label.setObjectName("userEmail")
        email_label.setAlignment(Qt.AlignCenter)
        
        # User role badge
        # role = "Superuser" if self.user_data.get('is_superuser', False) else "User"
        # role_label = QLabel(role)
        # role_label.setObjectName("userRole")
        # role_label.setAlignment(Qt.AlignCenter)
        
        # Network status in sidebar
        # network_status = "🟢 Online" if self.is_online else "🔴 Offline"
        # network_label = QLabel(network_status)
        # network_label.setObjectName("sidebarNetworkStatus")
        # network_label.setAlignment(Qt.AlignCenter)
        
        # profile_layout.addWidget(avatar_label)
        profile_layout.addWidget(name_label)
        profile_layout.addWidget(email_label)
        # profile_layout.addWidget(role_label)
        # profile_layout.addWidget(network_label)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        
        # Menu section
        menu_widget = QWidget()
        menu_widget.setObjectName("menuWidget")
        menu_layout = QVBoxLayout(menu_widget)
        menu_layout.setContentsMargins(10, 14, 10, 14)
        menu_layout.setSpacing(4)
        
        # Menu title
        menu_title = QLabel("MAIN NAVIGATION")
        menu_title.setObjectName("menuTitle")
        menu_layout.addWidget(menu_title)
        
        # Menu items
        menu_items = [
            ("📊 Dashboard", True),
            ("📦 Inventory", False),
            ("💰 Sales", False),
            ("👥 Customers", False),
            ("📈 Reports", False),
            ("⚙️ Settings", False),
        ]
        
        self.menu_buttons = []
        for text, active in menu_items:
            btn = self.create_menu_button(text, active)
            menu_layout.addWidget(btn)
            self.menu_buttons.append(btn)
            
        menu_layout.addStretch()
        
        # Logout button
        logout_btn = self.create_logout_button()
        menu_layout.addWidget(logout_btn)
        
        # Add to sidebar
        layout.addWidget(profile_widget)
        layout.addWidget(separator)
        layout.addWidget(menu_widget, 1)
        
        return sidebar
        
    def create_menu_button(self, text, active=False):
        btn = QPushButton(text)
        btn.setObjectName("menuButton")
        if active:
            btn.setProperty("active", True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(30)
        
        # Connect click handler
        btn.clicked.connect(lambda: self.on_menu_click(btn))
        
        return btn
        
    def create_logout_button(self):
        btn = QPushButton("🚪 Logout")
        btn.setObjectName("logoutButton")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(44)
        btn.clicked.connect(self.logout)
        return btn
        
    def on_menu_click(self, button):
        # Deactivate all buttons
        for btn in self.menu_buttons:
            btn.setProperty("active", False)
            btn.style().polish(btn)
            
        # Activate clicked button
        button.setProperty("active", True)
        button.style().polish(button)
        
        # Update content based on selected menu
        self.update_content(button.text())
        
    def update_content(self, menu_text):
        # This function would update the main content based on selected menu
        print(f"Menu clicked: {menu_text}")
        
    def create_content_widget(self):
        content = QWidget()
        content.setObjectName("contentArea")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Top bar
        top_bar = self.create_top_bar()
        layout.addWidget(top_bar)
        
        # Welcome card
        welcome_card = self.create_welcome_card()
        layout.addWidget(welcome_card)
        
        # Stats cards
        stats_widget = self.create_stats_cards()
        layout.addWidget(stats_widget)
        
        # Charts and tables area
        charts_tables = self.create_charts_tables_area()
        layout.addWidget(charts_tables, 1)
        
        return content
        
    def create_top_bar(self):
        top_bar = QWidget()
        top_bar.setObjectName("topBar")
        top_bar.setMinimumHeight(60)
        
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Page title and breadcrumb
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)
        
        breadcrumb = QLabel("Dashboard / Overview")
        breadcrumb.setObjectName("breadcrumb")
        
        page_title = QLabel("Dashboard Overview")
        page_title.setObjectName("pageTitle")
        
        title_layout.addWidget(breadcrumb)
        title_layout.addWidget(page_title)
        
        # Search and actions container
        actions_container = QWidget()
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(12)
        
        # Search bar
        search_container = QWidget()
        search_container.setObjectName("searchContainer")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(3, 0, 3, 0)
        
        search_icon = QLabel("🔍")
        search_icon.setObjectName("searchIcon")
        
        search_input = QLineEdit()
        search_input.setObjectName("searchInput")
        search_input.setPlaceholderText("Search...")
        search_input.setMinimumWidth(200)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(search_input, 1)
        
        # Notification button
        notification_btn = QPushButton("🔔")
        notification_btn.setObjectName("notificationButton")
        notification_btn.setFixedSize(44, 44)
        notification_btn.setCursor(Qt.PointingHandCursor)
        
        # User menu button
        user_menu_btn = QPushButton("👤")
        user_menu_btn.setObjectName("userMenuButton")
        user_menu_btn.setFixedSize(44, 44)
        user_menu_btn.setCursor(Qt.PointingHandCursor)
        
        actions_layout.addWidget(search_container)
        actions_layout.addWidget(notification_btn)
        actions_layout.addWidget(user_menu_btn)
        
        layout.addWidget(title_container)
        layout.addStretch()
        layout.addWidget(actions_container)
        
        return top_bar
        
    def create_welcome_card(self):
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
        
        # Action buttons
        buttons_widget = QWidget()
        buttons_layout = QHBoxLayout(buttons_widget)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(12)
        
        quick_actions = ["Add Product", "Create Order", "Generate Report"]
        for action in quick_actions:
            btn = QPushButton(action)
            btn.setObjectName("quickActionBtn")
            btn.setCursor(Qt.PointingHandCursor)
            buttons_layout.addWidget(btn)
            
        text_layout.addWidget(buttons_widget)
        
        # Graphic/Illustration
        graphic_label = QLabel("📈")
        graphic_label.setObjectName("welcomeGraphic")
        graphic_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(text_widget, 2)
        layout.addWidget(graphic_label, 1)
        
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
        
        # Stats data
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
        
        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        icon_label = QLabel(icon)
        icon_label.setObjectName("statIcon")
        
        title_label = QLabel(title)
        title_label.setObjectName("statTitle")
        
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Value
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        
        # Change
        change_label = QLabel(change)
        change_label.setObjectName("statChange")
        
        layout.addWidget(header_widget)
        layout.addWidget(value_label)
        layout.addWidget(change_label)
        layout.addStretch()
        
        # Apply dynamic color
        color_rgba = {
            "#4CAF50": ("rgba(76, 175, 80, 0.08)", "rgba(76, 175, 80, 0.2)", "rgba(76, 175, 80, 1)"),
            "#2196F3": ("rgba(33, 150, 243, 0.08)", "rgba(33, 150, 243, 0.2)", "rgba(33, 150, 243, 1)"),
            "#FF9800": ("rgba(255, 152, 0, 0.08)", "rgba(255, 152, 0, 0.2)", "rgba(255, 152, 0, 1)"),
            "#9C27B0": ("rgba(156, 39, 176, 0.08)", "rgba(156, 39, 176, 0.2)", "rgba(156, 39, 176, 1)"),
        }
        bg, border, text_color = color_rgba.get(color, ("rgba(76, 175, 80, 0.08)", "rgba(76, 175, 80, 0.2)", "rgba(76, 175, 80, 1)"))
        card_style = f"""
            #statCard {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 12px;
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }}

            #statCard:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1);
            }}

            #statIcon {{
                font-size: 20px;
                color: {text_color};
            }}

            #statTitle {{
                color: #5a6c7d;
                font-size: 14px;
                font-weight: 600;
                font-family: 'Roboto', sans-serif;
            }}

            #statValue {{
                color: #2c3e50;
                font-size: 32px;
                font-weight: 700;
                margin: 8px 0 4px 0;
                font-family: 'Roboto', sans-serif;
            }}

            #statChange {{
                color: {text_color};
                font-size: 13px;
                font-weight: 500;
                font-family: 'Roboto', sans-serif;
            }}
        """
        card.setStyleSheet(card_style)
        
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
        
        sales_chart = self.create_chart_widget("Sales Overview", True)
        left_layout.addWidget(sales_chart, 1)
        
        # Right column - Tables and activity
        right_column = QWidget()
        right_layout = QVBoxLayout(right_column)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(20)
        
        recent_orders = self.create_table_widget("Recent Orders")
        right_layout.addWidget(recent_orders, 1)
        
        activity_widget = self.create_activity_widget()
        right_layout.addWidget(activity_widget)
        
        layout.addWidget(left_column, 2)
        layout.addWidget(right_column, 1)
        
        return widget
        
    def create_chart_widget(self, title, is_chart=True):
        widget = QWidget()
        widget.setObjectName("chartWidget")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_label.setObjectName("widgetTitle")
        
        period_combo = QComboBox()
        period_combo.addItems(["Today", "This Week", "This Month", "This Year"])
        period_combo.setObjectName("periodCombo")
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(period_combo)
        
        # Chart placeholder
        chart_placeholder = QLabel("📈 Chart visualization area")
        chart_placeholder.setObjectName("chartPlaceholder")
        chart_placeholder.setAlignment(Qt.AlignCenter)
        chart_placeholder.setMinimumHeight(300)
        
        layout.addWidget(header_widget)
        layout.addWidget(chart_placeholder, 1)
        
        return widget
        
    def create_table_widget(self, title):
        widget = QWidget()
        widget.setObjectName("tableWidget")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_label.setObjectName("widgetTitle")
        
        view_all_btn = QPushButton("View All →")
        view_all_btn.setObjectName("viewAllBtn")
        view_all_btn.setCursor(Qt.PointingHandCursor)
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(view_all_btn)
        
        # Table
        table = QTableWidget(5, 4)
        table.setObjectName("dataTable")
        table.setHorizontalHeaderLabels(["Order ID", "Customer", "Amount", "Status"])
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        
        # Sample data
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
                
        layout.addWidget(header_widget)
        layout.addWidget(table, 1)
        
        return widget
        
    def create_activity_widget(self):
        widget = QWidget()
        widget.setObjectName("activityWidget")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title_label = QLabel("Recent Activity")
        title_label.setObjectName("widgetTitle")
        
        # Activity list
        activities = [
            ("New order #ORD-006 received", "5 minutes ago", "📦"),
            ("Product 'iPhone 15' added to inventory", "1 hour ago", "📱"),
            ("Customer registration: Sarah Connor", "2 hours ago", "👤"),
            ("Monthly sales report generated", "1 day ago", "📊"),
            ("Inventory restocked: 50 units", "2 days ago", "📦"),
        ]
        
        layout.addWidget(title_label)
        layout.addSpacing(12)
        
        for activity, time, icon in activities:
            activity_item = self.create_activity_item(activity, time, icon)
            layout.addWidget(activity_item)
            
        layout.addStretch()
        
        return widget
        
    def create_activity_item(self, text, time, icon):
        widget = QWidget()
        widget.setObjectName("activityItem")
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setObjectName("activityIcon")
        icon_label.setFixedWidth(24)
        
        # Text
        text_widget = QWidget()
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        
        text_label = QLabel(text)
        text_label.setObjectName("activityText")
        
        time_label = QLabel(time)
        time_label.setObjectName("activityTime")
        
        text_layout.addWidget(text_label)
        text_layout.addWidget(time_label)
        
        layout.addWidget(icon_label)
        layout.addWidget(text_widget, 1)
        
        return widget
        
    def set_dashboard_styles(self):
        style = """
            #sidebar {
                background-color: #f8f9fa;
                border-right: 1px solid #e9ecef;
            }
            
            #profileWidget {
                background-color: #ffffff;
                border-bottom: 1px solid #e9ecef;
            }
            
            #avatarLabel {
                font-size: 48px;
                background-color: #e9ecef;
                border-radius: 50%;
                width: 80px;
                height: 80px;
                margin: 0 auto;
                padding: 16px;
            }
            
            #userName {
                color: #2c3e50;
                font-size: 18px;
                font-weight: 700;
                margin-top: 8px;
                font-family: 'Roboto', sans-serif;
            }
            
            #userEmail {
                color: #7f8c8d;
                font-size: 13px;
                font-weight: 400;
                margin-top: 4px;
                font-family: 'Roboto', sans-serif;
            }
            
            #userRole {
                color: #ffffff;
                font-size: 12px;
                font-weight: 600;
                background-color: #3498db;
                padding: 4px 12px;
                border-radius: 12px;
                margin-top: 8px;
                max-width: fit-content;
                align-self: center;
                font-family: 'Roboto', sans-serif;
            }
            
            #sidebarNetworkStatus {
                color: #ffffff;
                font-size: 11px;
                font-weight: 500;
                background-color: #27ae60;
                padding: 4px 12px;
                border-radius: 12px;
                margin-top: 8px;
                max-width: fit-content;
                align-self: center;
                font-family: 'Roboto', sans-serif;
            }
            
            #sidebarNetworkStatus[offline="true"] {
                background-color: #e74c3c;
            }
            
            #separator {
                color: #e9ecef;
                background-color: #e9ecef;
                height: 1px;
                margin: 0;
            }
            
            #menuWidget {
                background-color: #f8f9fa;
            }
            
            #menuTitle {
                color: #95a5a6;
                font-size: 11px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 1px;
                margin-bottom: 12px;
                font-family: 'Roboto', sans-serif;
            }
            
            #menuButton {
                background-color: transparent;
                border: none;
                color: #5a6c7d;
                font-size: 14px;
                font-weight: 500;
                padding: 12px 16px;
                text-align: left;
                border-radius: 8px;
                transition: all 0.2s ease;
                font-family: 'Roboto', sans-serif;
            }
            
            #menuButton[active="true"] {
                background-color: #3498db;
                color: #ffffff;
            }
            
            #menuButton:hover:not([active="true"]) {
                background-color: #e9ecef;
                color: #2c3e50;
            }
            
            #logoutButton {
                background-color: #e74c3c;
                border: none;
                border-radius: 8px;
                color: #ffffff;
                font-size: 14px;
                font-weight: 600;
                padding: 12px 16px;
                text-align: left;
                margin-top: 20px;
                transition: all 0.2s ease;
                font-family: 'Roboto', sans-serif;
            }
            
            #logoutButton:hover {
                background-color: #c0392b;
                transform: translateY(-1px);
                box-shadow: 0 4px 8px rgba(231, 76, 60, 0.2);
            }
            
            #contentArea {
                background-color: #f8f9fa;
            }
            
            #topBar {
                background-color: #ffffff;
                border-radius: 12px;
                padding: 0 20px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
            }
            
            #breadcrumb {
                color: #7f8c8d;
                font-size: 12px;
                font-weight: 400;
                font-family: 'Roboto', sans-serif;
            }
            
            #pageTitle {
                color: #2c3e50;
                font-size: 22px;
                font-weight: 700;
                margin-top: 2px;
                font-family: 'Roboto', sans-serif;
            }
            
            #searchContainer {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                min-width: 280px;
            }
            
            #searchIcon {
                color: #95a5a6;
                font-size: 14px;
            }
            
            #searchInput {
                background-color: transparent;
                border: none;
                color: #2c3e50;
                font-size: 14px;
                padding: 12px 8px;
                font-family: 'Roboto', sans-serif;
            }
            
            #searchInput:focus {
                outline: none;
            }
            
            #notificationButton, #userMenuButton {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                color: #5a6c7d;
                font-size: 18px;
                transition: all 0.2s ease;
            }
            
            #notificationButton:hover, #userMenuButton:hover {
                background-color: #e9ecef;
                color: #2c3e50;
                transform: translateY(-1px);
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.05);
            }
            
            #welcomeCard {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border-radius: 16px;
                color: #ffffff;
                box-shadow: 0 8px 32px rgba(102, 126, 234, 0.2);
            }
            
            #welcomeTitle {
                color: #ffffff;
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 4px;
                font-family: 'Roboto', sans-serif;
            }
            
            #welcomeMessage {
                color: rgba(255, 255, 255, 0.9);
                font-size: 15px;
                font-weight: 400;
                margin-bottom: 16px;
                font-family: 'Roboto', sans-serif;
            }
            
            #miniStatValue {
                color: #ffffff;
                font-size: 20px;
                font-weight: 700;
                font-family: 'Roboto', sans-serif;
            }
            
            #miniStatTitle {
                color: rgba(255, 255, 255, 0.8);
                font-size: 12px;
                font-weight: 500;
                margin-top: 2px;
                font-family: 'Roboto', sans-serif;
            }
            
            #miniStatChange {
                color: #a3e4d7;
                font-size: 11px;
                font-weight: 600;
                margin-top: 2px;
                font-family: 'Roboto', sans-serif;
            }
            
            #quickActionBtn {
                background-color: rgba(255, 255, 255, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 6px;
                color: #ffffff;
                font-size: 13px;
                font-weight: 500;
                padding: 8px 16px;
                margin-top: 12px;
                transition: all 0.2s ease;
                font-family: 'Roboto', sans-serif;
            }
            
            #quickActionBtn:hover {
                background-color: rgba(255, 255, 255, 0.3);
                transform: translateY(-1px);
            }
            
            #welcomeGraphic {
                font-size: 80px;
                opacity: 0.8;
            }
            
            #chartWidget, #tableWidget, #activityWidget {
                background-color: #ffffff;
                border: 1px solid #e9ecef;
                border-radius: 16px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            }
            
            #widgetTitle {
                color: #2c3e50;
                font-size: 16px;
                font-weight: 700;
                font-family: 'Roboto', sans-serif;
            }
            
            #periodCombo, #viewAllBtn {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 6px;
                color: #5a6c7d;
                font-size: 13px;
                padding: 8px 12px;
                min-height: 36px;
                font-family: 'Roboto', sans-serif;
            }
            
            #periodCombo:hover, #viewAllBtn:hover {
                border-color: #bdc3c7;
            }
            
            #viewAllBtn {
                background-color: transparent;
                color: #3498db;
                font-weight: 600;
            }
            
            #viewAllBtn:hover {
                background-color: #f8f9fa;
                color: #2980b9;
            }
            
            #chartPlaceholder {
                color: #95a5a6;
                font-size: 14px;
                background-color: #f8f9fa;
                border-radius: 8px;
                padding: 40px 20px;
                font-family: 'Roboto', sans-serif;
            }
            
            #dataTable {
                border: none;
                background-color: transparent;
                font-size: 13px;
                font-family: 'Roboto', sans-serif;
            }
            
            #dataTable::item {
                padding: 12px 8px;
            }
            
            #dataTable::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
            
            QHeaderView::section {
                background-color: #f8f9fa;
                color: #5a6c7d;
                font-weight: 600;
                padding: 12px 8px;
                border: none;
                border-bottom: 1px solid #e9ecef;
                font-family: 'Roboto', sans-serif;
            }
            
            #activityItem {
                border-bottom: 1px solid #f1f1f1;
                padding: 8px 0;
            }
            
            #activityItem:last-child {
                border-bottom: none;
            }
            
            #activityIcon {
                font-size: 16px;
                color: #95a5a6;
            }
            
            #activityText {
                color: #2c3e50;
                font-size: 14px;
                font-weight: 500;
                font-family: 'Roboto', sans-serif;
            }
            
            #activityTime {
                color: #95a5a6;
                font-size: 12px;
                font-weight: 400;
                margin-top: 2px;
                font-family: 'Roboto', sans-serif;
            }
        """
        
        self.setStyleSheet(self.styleSheet() + style)
        
    def logout(self):
        reply = QMessageBox.question(
            self, 'Logout',
            'Are you sure you want to logout?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Update SQLite database
            try:
                conn = sqlite3.connect("database.db")
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE users 
                    SET is_logged_in = 0 
                    WHERE email = ?
                """, (self.user_data.get('email'),))
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Error updating logout status: {e}")
            
            # Fade out animation
            self.fade_out = QPropertyAnimation(self, b"windowOpacity")
            self.fade_out.setDuration(300)
            self.fade_out.setStartValue(1)
            self.fade_out.setEndValue(0)
            self.fade_out.finished.connect(self.close_window_and_show_login)
            self.fade_out.start()
            
    def close_window_and_show_login(self):
        """Close dashboard and show login window"""
        from app.gui.login_window import LoginWindow
        self.close()
        self.login_window = LoginWindow()
        self.login_window.show()