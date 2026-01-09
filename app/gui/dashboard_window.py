from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from app.gui.frameless_window import FramelessWindow
from app.gui.layouts.sidebar import Sidebar
from app.gui.layouts.topbar import Topbar
from app.gui.layouts.content_area import ContentArea
import sqlite3
import json
from app.styles import load_widget_styles

class DashboardWindow(FramelessWindow):
    def __init__(self, user_data, is_online=False):
        super().__init__()
        self.user_data = user_data
        self.is_online = is_online
        self.current_page = "dashboard"
        
        # Window setup
        self.setWindowTitle(f"ColdStore Desktop - Dashboard")
        self.setup_responsive_window()
        self.center_on_screen()
        
        # Setup dashboard UI with separate components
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
        
        # Load initial page
        self.load_page("dashboard")
        self.load_styles()
        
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

        if screen_width <= 1366:
            self.resize(int(screen_width * 0.95), int(screen_height * 0.90))
        elif screen_width <= 1920:
            self.resize(int(screen_width * 0.90), int(screen_height * 0.88))
        else:
            self.resize(int(screen_width * 0.85), int(screen_height * 0.85))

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
        self.sidebar = Sidebar(self.user_data, self.is_online)
        self.sidebar.menu_clicked.connect(self.on_menu_click)
        self.sidebar.logout_clicked.connect(self.logout)
        main_layout.addWidget(self.sidebar)
        
        # Create main content area
        self.content_widget = QWidget()
        self.content_layout_main = QVBoxLayout(self.content_widget)
        self.content_layout_main.setContentsMargins(0, 0, 0, 0)
        self.content_layout_main.setSpacing(0)
        
        # Create topbar
        self.topbar = Topbar()
        self.content_layout_main.addWidget(self.topbar)
        
        # Create content area
        self.content_area = ContentArea()
        self.content_layout_main.addWidget(self.content_area, 1)
        
        main_layout.addWidget(self.content_widget, 1)
        
        # Add to content layout
        self.content_layout.addWidget(main_widget)
        
        # Apply dashboard styles
        self.load_styles()
        
    def load_styles(self):
        """Load styles from QSS file"""
        try:
            with open("app/styles/main.qss", "r") as f:
                self.setStyleSheet(f.read())
        except:
            # Fallback to embedded styles
            self.set_dashboard_styles()
    
    def set_dashboard_styles(self):
        """Fallback styles if QSS file not found"""
        # You can keep your existing styles here as backup
        style = """
            /* Your existing styles */
        """
        self.setStyleSheet(self.styleSheet() + style)
        
    def on_menu_click(self, menu_name):
        """Handle menu click from sidebar"""
        self.current_page = menu_name.lower().replace("📊 ", "").replace("📦 ", "").replace("💰 ", "").replace("👥 ", "").replace("📈 ", "").replace("⚙️ ", "").strip()
        self.load_page(self.current_page)
        
    def load_page(self, page_name):
        """Load different pages dynamically"""
        # Update topbar
        page_titles = {
            "dashboard": "Dashboard Overview",
            "inventory": "Inventory Management",
            "sales": "Sales Management",
            "customers": "Customer Management",
            "reports": "Reports & Analytics",
            "settings": "Settings"
        }
        
        self.topbar.update_page_title(page_titles.get(page_name, page_name.title()))
        
        # Load page content
        self.content_area.load_page(page_name, self.user_data)
        
    def logout(self):
        """Handle logout"""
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