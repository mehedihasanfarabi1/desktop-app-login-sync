from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import sqlite3

class Sidebar(QWidget):
    menu_clicked = Signal(str)
    logout_clicked = Signal()
    
    def __init__(self, user_data, is_online=False):
        super().__init__()
        self.user_data = user_data
        self.is_online = is_online
        self.menu_buttons = []
        self.init_ui()
        
    def init_ui(self):
        self.setObjectName("sidebar")
        self.setMinimumWidth(260)
        self.setMaximumWidth(320)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # User profile section
        profile_widget = self.create_profile_widget()
        layout.addWidget(profile_widget)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setObjectName("separator")
        
        # Menu section
        menu_widget = self.create_menu_widget()
        layout.addWidget(separator)
        layout.addWidget(menu_widget, 1)
        
    def create_profile_widget(self):
        profile_widget = QWidget()
        profile_widget.setObjectName("profileWidget")
        profile_layout = QVBoxLayout(profile_widget)
        profile_layout.setContentsMargins(5, 5, 5, 5)
        profile_layout.setSpacing(2)
        profile_layout.setAlignment(Qt.AlignCenter)
        
        # User info
        user_name = self.user_data.get('email', 'User').split('@')[0].title()
        name_label = QLabel(user_name)
        name_label.setObjectName("userName")
        name_label.setAlignment(Qt.AlignCenter)
        
        email_label = QLabel(self.user_data.get('email', ''))
        email_label.setObjectName("userEmail")
        email_label.setAlignment(Qt.AlignCenter)
        
        # Network status
        network_status = "🟢 Online" if self.is_online else "🔴 Offline"
        network_label = QLabel(network_status)
        network_label.setObjectName("sidebarNetworkStatus")
        network_label.setAlignment(Qt.AlignCenter)
        
        profile_layout.addWidget(name_label)
        profile_layout.addWidget(email_label)
        profile_layout.addWidget(network_label)
        
        return profile_widget
        
    def create_menu_widget(self):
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
            ("📊 Dashboard", "dashboard", True),
            ("📦 Inventory", "inventory", False),
            ("💰 Sales", "sales", False),
            ("👥 Customers", "customers", False),
            ("📈 Reports", "reports", False),
            ("⚙️ Settings", "settings", False),
        ]
        
        self.menu_buttons = []
        for text, page_id, active in menu_items:
            btn = self.create_menu_button(text, page_id, active)
            menu_layout.addWidget(btn)
            self.menu_buttons.append(btn)
            
        menu_layout.addStretch()
        
        # Logout button
        logout_btn = self.create_logout_button()
        menu_layout.addWidget(logout_btn)
        
        return menu_widget
        
    def create_menu_button(self, text, page_id, active=False):
        btn = QPushButton(text)
        btn.setObjectName("menuButton")
        btn.setProperty("page_id", page_id)
        if active:
            btn.setProperty("active", True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(30)
        btn.clicked.connect(lambda: self.on_menu_button_click(btn))
        return btn
        
    def create_logout_button(self):
        btn = QPushButton("🚪 Logout")
        btn.setObjectName("logoutButton")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(44)
        btn.clicked.connect(self.logout_clicked.emit)
        return btn
        
    def on_menu_button_click(self, button):
        for btn in self.menu_buttons:
            btn.setProperty("active", False)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
            btn.update()

        button.setProperty("active", True)
        button.style().unpolish(button)
        button.style().polish(button)
        button.update()

        self.menu_clicked.emit(button.text())
