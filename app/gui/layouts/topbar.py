from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

class Topbar(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setObjectName("topBar")
        self.setMinimumHeight(60)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        
        # Page title and breadcrumb
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)
        
        # self.breadcrumb = QLabel("Dashboard / Overview")
        # self.breadcrumb.setObjectName("breadcrumb")
        
        self.page_title = QLabel("Dashboard Overview")
        self.page_title.setObjectName("pageTitle")
        
        # title_layout.addWidget(self.breadcrumb)
        title_layout.addWidget(self.page_title)
        
        # Search and actions container
        actions_container = QWidget()
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(12)
        
        # Search bar
        search_container = QWidget()
        search_container.setObjectName("searchContainer")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(12, 0, 12, 0)
        
        search_icon = QLabel("🔍")
        search_icon.setObjectName("searchIcon")
        
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("Search...")
        self.search_input.setMinimumWidth(200)
        
        search_layout.addWidget(search_icon)
        search_layout.addWidget(self.search_input, 1)
        
        # Notification button
        self.notification_btn = QPushButton("🔔")
        self.notification_btn.setObjectName("notificationButton")
        self.notification_btn.setFixedSize(44, 44)
        self.notification_btn.setCursor(Qt.PointingHandCursor)
        
        # User menu button
        self.user_menu_btn = QPushButton("👤")
        self.user_menu_btn.setObjectName("userMenuButton")
        self.user_menu_btn.setFixedSize(44, 44)
        self.user_menu_btn.setCursor(Qt.PointingHandCursor)
        
        actions_layout.addWidget(search_container)
        actions_layout.addWidget(self.notification_btn)
        actions_layout.addWidget(self.user_menu_btn)
        
        layout.addWidget(title_container)
        layout.addStretch()
        layout.addWidget(actions_container)
        
    def update_page_title(self, title):
        """Update page title dynamically"""
        self.page_title.setText(title)
        
    # def update_breadcrumb(self, breadcrumb):
    #     """Update breadcrumb dynamically"""
    #     self.breadcrumb.setText(breadcrumb)