import sys
import requests
import logging
from datetime import datetime
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from app.auth.login_manager import login
from app.gui.dashboard_window import DashboardWindow
from app.gui.frameless_window import FramelessWindow
from app.sync.sync_manager import sync_manager
from app.db.postgrey_handler import db_handler
from app.startup import startup_manager
from app.config import API_URL

logger = logging.getLogger(__name__)

class LoginWindow(FramelessWindow):
    def __init__(self):
        super().__init__()
        # self.setAttribute(Qt.WA_StyledBackground, True)

        # Check startup status
        self.startup_status = startup_manager.get_status()
        
        # Window setup
        self.setWindowTitle("ColdStore Desktop - Login")
        self.resize(580, 650)
        self.center_on_screen()
        
        # Setup login UI based on startup status
        if self.startup_status['has_local_users']:
            self.setup_login_ui()
        else:
            self.setup_first_time_ui()
        
        # Focus on email field
        if hasattr(self, 'email_input'):
            self.email_input.setFocus()
        
        # Check for saved credentials
        self.check_saved_credentials()
        
        # Setup network status
        self.setup_status_indicator()
        
        # Start network check timer
        self.network_timer = QTimer()
        self.network_timer.timeout.connect(self.check_network_status)
        self.network_timer.start(5000)
        
        # Initial network check
        QTimer.singleShot(1000, self.check_network_status)
    
    def setup_first_time_ui(self):
        """Show first-time setup UI when no local users exist"""
        # Clear any existing widgets
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Main container
        container = QWidget()
        container.setObjectName("firstTimeContainer")
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Icon
        icon_label = QLabel("🚀")
        icon_label.setObjectName("firstTimeIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        
        # Title
        title_label = QLabel("Welcome to ColdStore Desktop")
        title_label.setObjectName("firstTimeTitle")
        title_label.setAlignment(Qt.AlignCenter)
        
        # Message
        message_label = QLabel(
            "This is your first time using the application.\n"
            "You need to connect to the server to download user data."
        )
        message_label.setObjectName("firstTimeMessage")
        message_label.setAlignment(Qt.AlignCenter)
        message_label.setWordWrap(True)
        
        # Server status
        self.server_status_label = QLabel("Checking server connection...")
        self.server_status_label.setObjectName("serverStatusLabel")
        self.server_status_label.setAlignment(Qt.AlignCenter)
        
        # Options
        options_widget = QWidget()
        options_layout = QVBoxLayout(options_widget)
        options_layout.setSpacing(15)
        
        # Option 1: Connect to server
        server_option = QWidget()
        server_layout = QVBoxLayout(server_option)
        server_layout.setSpacing(8)
        
        server_title = QLabel("🔗 Connect to Server")
        server_title.setObjectName("optionTitle")
        
        server_desc = QLabel("Download user data from the main server")
        server_desc.setObjectName("optionDesc")
        
        self.connect_server_btn = QPushButton("Connect to Server")
        self.connect_server_btn.setObjectName("connectServerBtn")
        self.connect_server_btn.clicked.connect(self.show_server_login)
        
        server_layout.addWidget(server_title)
        server_layout.addWidget(server_desc)
        server_layout.addWidget(self.connect_server_btn)
        
        # Option 2: Manual entry (for demo)
        manual_option = QWidget()
        manual_layout = QVBoxLayout(manual_option)
        manual_layout.setSpacing(8)
        
        manual_title = QLabel("👤 Create Demo User")
        manual_title.setObjectName("optionTitle")
        
        manual_desc = QLabel("Create a local demo user (limited functionality)")
        manual_desc.setObjectName("optionDesc")
        
        self.create_demo_btn = QPushButton("Create Demo User")
        self.create_demo_btn.setObjectName("createDemoBtn")
        self.create_demo_btn.clicked.connect(self.create_demo_user)
        
        manual_layout.addWidget(manual_title)
        manual_layout.addWidget(manual_desc)
        manual_layout.addWidget(self.create_demo_btn)
        
        options_layout.addWidget(server_option)
        options_layout.addWidget(manual_option)
        
        layout.addStretch()
        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addWidget(message_label)
        layout.addWidget(self.server_status_label)
        layout.addSpacing(20)
        layout.addWidget(options_widget)
        layout.addStretch()
        
        self.content_layout.addWidget(container)
        self.set_first_time_styles()
        
        # Check server status
        QTimer.singleShot(500, self.update_server_status)
    
    def set_first_time_styles(self):
        """Set styles for first-time UI"""
        style = """
            #firstTimeContainer {
                background-color: #ffffff;
            }
            
            #firstTimeIcon {
                font-size: 80px;
                margin-bottom: 20px;
            }
            
            #firstTimeTitle {
                color: #2c3e50;
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 10px;
                font-family: 'Roboto', sans-serif;
            }
            
            #firstTimeMessage {
                color: #7f8c8d;
                font-size: 16px;
                line-height: 1.5;
                margin-bottom: 30px;
                font-family: 'Roboto', sans-serif;
            }
            
            #serverStatusLabel {
                font-size: 14px;
                margin-bottom: 30px;
                font-family: 'Roboto', sans-serif;
            }
            
            #optionTitle {
                color: #2c3e50;
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 5px;
                font-family: 'Roboto', sans-serif;
            }
            
            #optionDesc {
                color: #7f8c8d;
                font-size: 14px;
                margin-bottom: 15px;
                font-family: 'Roboto', sans-serif;
            }
            
            #connectServerBtn {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                min-height: 50px;
            }
            
            #connectServerBtn:hover {
                background-color: #2980b9;
            }
            
            #connectServerBtn:disabled {
                background-color: #bdc3c7;
                cursor: not-allowed;
            }
            
            #createDemoBtn {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                min-height: 50px;
            }
            
            #createDemoBtn:hover {
                background-color: #7f8c8d;
            }
        """
        self.setStyleSheet(style)
    
    def update_server_status(self):
        """Update server status in first-time UI"""
        if sync_manager.check_server_status():
            self.server_status_label.setText("OK Server is available")
            self.server_status_label.setStyleSheet("""
                #serverStatusLabel {
                    color: #27ae60;
                    font-weight: bold;
                }
            """)
            self.connect_server_btn.setEnabled(True)
        else:
            self.server_status_label.setText("FAIL Server is not available")
            self.server_status_label.setStyleSheet("""
                #serverStatusLabel {
                    color: #e74c3c;
                    font-weight: bold;
                }
            """)
            self.connect_server_btn.setEnabled(False)
    
    def show_server_login(self):
        """Show server login form"""
        # Transition to normal login UI
        self.setup_login_ui()
        
        # Show message that we need to login to sync
        QMessageBox.information(self, "Server Login Required",
            "Please login with your server credentials to download user data.")
    
    def create_demo_user(self):
        """Create a demo user for testing"""
        try:
            # Create a demo user
            demo_user = {
                'email': 'demo@coldstore.com',
                'password': 'pbkdf2_sha256$260000$abc123$demo_hash',  # Hash for 'demo123'
                'fullname': 'Demo User',
                'is_active': True,
                'is_superuser': False,
                'is_staff': True,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            # Save demo user
            user_id = db_handler.save_user_data(demo_user)
            
            if user_id:
                QMessageBox.information(self, "Demo User Created",
                    "Demo user created successfully.\n"
                    "Email: demo@coldstore.com\n"
                    "Password: demo123")
                
                # Switch to normal login UI
                self.setup_login_ui()
                self.email_input.setText('demo@coldstore.com')
                self.password_input.setText('demo123')
            else:
                QMessageBox.warning(self, "Error", "Failed to create demo user")
                
        except Exception as e:
            logger.error(f"Error creating demo user: {e}")
            QMessageBox.critical(self, "Error", f"Failed to create demo user: {str(e)}")
    
    def setup_login_ui(self):
        """Setup normal login UI"""
        logger.info("Setting up login UI...")
        
        # Clear any existing widgets
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Main container for login
        login_container = QWidget()
        login_container.setObjectName("loginContainer")
        
        # Main layout with proper spacing
        main_layout = QVBoxLayout(login_container)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create a scroll area for responsiveness
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setFrameShape(QFrame.NoFrame)
        
        # Content widget inside scroll area
        content_widget = QWidget()
        content_widget.setObjectName("contentWidget")
        scroll_area.setWidget(content_widget)
        
        # Content layout
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(50, 40, 50, 40)
        content_layout.setSpacing(25)
        
        # App logo/header
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setSpacing(15)
        
        app_logo = QLabel("🏬 ColdStore Desktop")
        app_logo.setObjectName("appLogo")
        app_logo.setAlignment(Qt.AlignCenter)
        
        welcome_label = QLabel("Welcome Back")
        welcome_label.setObjectName("welcomeLabel")
        welcome_label.setAlignment(Qt.AlignCenter)
        
        header_layout.addWidget(app_logo)
        header_layout.addWidget(welcome_label)
        
        # Form container
        form_container = QWidget()
        form_container.setObjectName("formContainer")
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(30, 30, 30, 30)
        form_layout.setSpacing(20)
        
        # Email field
        email_label = QLabel("Email Address")
        email_label.setObjectName("fieldLabel")
        
        self.email_input = QLineEdit()
        self.email_input.setObjectName("emailInput")
        self.email_input.setPlaceholderText("Enter your email")
        self.email_input.setClearButtonEnabled(True)
        
        # Password field
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")
        
        self.password_input = QLineEdit()
        self.password_input.setObjectName("passwordInput")
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setClearButtonEnabled(True)
        
        # Show password toggle
        self.show_password_check = QCheckBox("Show Password")
        self.show_password_check.setObjectName("showPasswordCheck")
        self.show_password_check.toggled.connect(self.toggle_password_visibility)
        
        # Remember me and auto-sync
        options_widget = QWidget()
        options_layout = QHBoxLayout(options_widget)
        options_layout.setContentsMargins(0, 0, 0, 0)
        
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setObjectName("rememberCheck")
        
        self.auto_sync_check = QCheckBox("Auto-sync")
        self.auto_sync_check.setObjectName("autoSyncCheck")
        self.auto_sync_check.setChecked(True)
        
        options_layout.addWidget(self.remember_check)
        options_layout.addStretch()
        options_layout.addWidget(self.auto_sync_check)
        
        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.hide()
        
        # Login button
        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("loginBtn")
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        
        # Network status
        self.network_status = QLabel("Checking network...")
        self.network_status.setObjectName("networkStatus")
        self.network_status.setAlignment(Qt.AlignCenter)
        self.network_status.setWordWrap(True)
        
        # Form layout
        form_layout.addWidget(email_label)
        form_layout.addWidget(self.email_input)
        form_layout.addSpacing(10)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.show_password_check)
        form_layout.addSpacing(10)
        form_layout.addWidget(options_widget)
        form_layout.addWidget(self.error_label)
        form_layout.addSpacing(10)
        form_layout.addWidget(self.login_btn)
        form_layout.addWidget(self.network_status)
        
        # Add widgets to content layout
        content_layout.addWidget(header_widget)
        content_layout.addWidget(form_container)
        content_layout.addStretch()
        
        # Add scroll area to main layout
        main_layout.addWidget(scroll_area)
        
        # Set content layout
        self.content_layout.addWidget(login_container)
        
        # Apply styles
        self.set_login_styles()
        
        # Check if we just switched from first-time UI
        if not self.startup_status['has_local_users']:
            # Check if we should auto-attempt sync
            QTimer.singleShot(500, self.attempt_auto_sync)
    
    def set_login_styles(self):
        """Set styles for login UI"""
        style = """
            #loginContainer {
                background-color: #f8f9fa;
            }
            
            #appLogo {
                font-size: 28px;
                font-weight: bold;
                color: #2c3e50;
                font-family: 'Roboto', sans-serif;
            }
            
            #welcomeLabel {
                font-size: 18px;
                color: #7f8c8d;
                font-family: 'Roboto', sans-serif;
            }
            
            #formContainer {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e0e0e0;
            }
            
            #fieldLabel {
                color: #495057;
                font-size: 14px;
                font-weight: 500;
                font-family: 'Roboto', sans-serif;
            }
            
            #emailInput, #passwordInput {
                padding: 12px 16px;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                font-size: 16px;
                font-family: 'Roboto', sans-serif;
                background-color: #f8f9fa;
            }
            
            #emailInput:focus, #passwordInput:focus {
                border-color: #3498db;
                background-color: white;
            }
            
            #showPasswordCheck, #rememberCheck, #autoSyncCheck {
                color: #6c757d;
                font-size: 14px;
                font-family: 'Roboto', sans-serif;
            }
            
            #errorLabel {
                color: #e74c3c;
                font-size: 14px;
                padding: 10px;
                background-color: #fdedec;
                border-radius: 6px;
                border: 1px solid #f5c6cb;
            }
            
            #loginBtn {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                font-family: 'Roboto', sans-serif;
            }
            
            #loginBtn:hover {
                background-color: #2980b9;
            }
            
            #loginBtn:disabled {
                background-color: #bdc3c7;
                cursor: not-allowed;
            }
            
            #networkStatus {
                color: #6c757d;
                font-size: 13px;
                padding: 8px;
                border-radius: 6px;
                font-family: 'Roboto', sans-serif;
            }
            
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            
            QScrollBar:vertical {
                border: none;
                background: #f1f1f1;
                width: 8px;
                border-radius: 4px;
            }
            
            QScrollBar::handle:vertical {
                background: #c1c1c1;
                border-radius: 4px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background: #a8a8a8;
            }
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """
        self.setStyleSheet(style)
    
    def toggle_password_visibility(self, checked):
        """Toggle password visibility"""
        if checked:
            self.password_input.setEchoMode(QLineEdit.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
    
    def show_error(self, message):
        """Show error message"""
        self.error_label.setText(message)
        self.error_label.show()
        self.login_btn.setEnabled(True)
    
    def show_loading(self, show, message=""):
        """Show/hide loading state"""
        if show:
            self.login_btn.setEnabled(False)
            self.login_btn.setText(message)
        else:
            self.login_btn.setEnabled(True)
            self.login_btn.setText("Login")
    
    def attempt_auto_sync(self):
        """Attempt to auto-sync if server is available and we have stored credentials"""
        if sync_manager.check_server_status():
            stored_email = db_handler.get_app_config('last_login_email')
            stored_password = db_handler.get_app_config('stored_password')
            
            if stored_email and stored_password:
                logger.info("Attempting auto-sync with stored credentials...")
                
                # Show loading
                if hasattr(self, 'show_loading'):
                    self.show_loading(True, "Auto-syncing data...")
                
                # Attempt sync in background
                QTimer.singleShot(100, lambda: self.perform_auto_sync(stored_email, stored_password))
    
    def perform_auto_sync(self, email: str, password: str):
        """Perform auto-sync with stored credentials"""
        try:
            if sync_manager.login_to_api(email, password):
                if sync_manager.full_sync():
                    logger.info("Auto-sync completed successfully")
                    
                    # Update UI to show users are now available
                    self.startup_status['has_local_users'] = True
                    
                    # Fill email field
                    if hasattr(self, 'email_input'):
                        self.email_input.setText(email)
                else:
                    logger.warning("Auto-sync failed")
            else:
                logger.warning("Auto-login failed")
                
        except Exception as e:
            logger.error(f"Auto-sync error: {e}")
        finally:
            if hasattr(self, 'show_loading'):
                self.show_loading(False)
    
    def check_saved_credentials(self):
        """Check if there are saved credentials"""
        try:
            if not hasattr(self, 'email_input'):
                return
                
            email = db_handler.get_app_config('last_login_email')
            remember_me = db_handler.get_app_config('remember_me')
            
            if email and remember_me == 'true':
                self.email_input.setText(email)
                self.remember_check.setChecked(True)
                self.password_input.setFocus()
        except:
            pass
    
    def setup_status_indicator(self):
        """Setup online/offline status indicator"""
        if not hasattr(self, 'status_label'):
            self.status_label = QLabel()
            self.status_label.setObjectName("statusLabel")
            self.status_label.setAlignment(Qt.AlignRight)
        
        # Add to title bar if exists
        if hasattr(self, 'title_layout'):
            for i in range(self.title_layout.count()):
                widget = self.title_layout.itemAt(i).widget()
                if widget and widget.objectName() == "statusLabel":
                    self.title_layout.removeWidget(widget)
                    widget.deleteLater()
            
            self.title_layout.insertWidget(1, self.status_label)
    
    def check_network_status(self):
        """Check network status and update UI"""
        try:
            if sync_manager.check_server_status():
                status_text = "🟢 Server Online"
                if hasattr(self, 'status_label'):
                    self.status_label.setText(status_text)
                    self.status_label.setStyleSheet("""
                        #statusLabel {
                            color: #27ae60;
                            background-color: #e8f8f0;
                            padding: 2px 8px;
                            border-radius: 10px;
                            font-size: 11px;
                            font-weight: 500;
                        }
                    """)
                
                # Update network status in login form if exists
                if hasattr(self, 'network_status'):
                    self.network_status.setText("🟢 Server Online - Sync Available")
                    self.network_status.setStyleSheet("""
                        #networkStatus {
                            color: #27ae60;
                            background-color: #e8f8f0;
                        }
                    """)
                    
                if hasattr(self, 'connect_server_btn'):
                    self.connect_server_btn.setEnabled(True)
                    
                return True
            else:
                status_text = "🔴 Server Offline"
                if hasattr(self, 'status_label'):
                    self.status_label.setText(status_text)
                    self.status_label.setStyleSheet("""
                        #statusLabel {
                            color: #e74c3c;
                            background-color: #fdedec;
                            padding: 2px 8px;
                            border-radius: 10px;
                            font-size: 11px;
                            font-weight: 500;
                        }
                    """)
                
                if hasattr(self, 'network_status'):
                    self.network_status.setText("🔴 Server Offline - Local Mode Only")
                    self.network_status.setStyleSheet("""
                        #networkStatus {
                            color: #e74c3c;
                            background-color: #fdedec;
                        }
                    """)
                    
                if hasattr(self, 'connect_server_btn'):
                    self.connect_server_btn.setEnabled(False)
                    
                return False
        except Exception as e:
            logger.error(f"Error checking network status: {e}")
            return False
    
    def handle_login(self):
        """Handle login button click"""
        if not hasattr(self, 'email_input') or not hasattr(self, 'password_input'):
            return
            
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        
        # Validation
        if not email or not password:
            self.show_error("Please enter email and password")
            return
        
        self.show_loading(True, "Logging in...")
        self.error_label.hide()
        
        # Perform login in background
        QTimer.singleShot(100, lambda: self.perform_login(email, password))
    
    def perform_login(self, email: str, password: str):
        try:
            # Always try local login first
            result = login(email, password)
            
            if result['success']:
                self.handle_successful_login(result, email, password)
            else:
                # If local login failed, try to get from server if available
                if sync_manager.check_server_status():
                    logger.info("Local login failed, trying server...")
                    self.attempt_server_login_for_new_user(email, password)
                else:
                    self.show_loading(False)
                    self.show_error(result.get('error', 'Invalid credentials'))
                    self.password_input.clear()
                    self.password_input.setFocus()
                    
        except Exception as e:
            self.show_loading(False)
            self.show_error(f"Login error: {str(e)}")
    
    def attempt_server_login_for_new_user(self, email: str, password: str):
        """Attempt to login via server for new user"""
        try:
            if sync_manager.login_to_api(email, password):
                # Get user data from server
                user_data = self.get_user_data_from_server(email)
                
                if user_data:
                    # Save user to local database
                    db_handler.save_user_data(user_data)
                    
                    # Now try local login again
                    result = login(email, password)
                    if result['success']:
                        self.handle_successful_login(result, email, password)
                    else:
                        self.show_loading(False)
                        self.show_error("Failed to save user data locally")
                else:
                    self.show_loading(False)
                    self.show_error("User not found on server")
            else:
                self.show_loading(False)
                self.show_error("Invalid email/password")
                
        except Exception as e:
            logger.error(f"Server login error: {e}")
            self.show_loading(False)
            self.show_error("Server login failed")
    
    def get_user_data_from_server(self, email: str):
        """Get user data from server API"""
        try:
            headers = {
                "Authorization": f"Bearer {sync_manager.access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(
                f"{API_URL}/users/",
                headers=headers,
                params={"email": email},
                timeout=10,
                verify=False
            )
            
            if response.status_code == 200:
                users = response.json()
                if users and len(users) > 0:
                    return users[0]
            return None
            
        except Exception as e:
            logger.error(f"Error getting user data from server: {e}")
            return None
    
    def handle_successful_login(self, result: dict, email: str, password: str):
        """Handle successful login"""
        try:
            user = result['user']
            is_online = result.get('is_online', False)
            
            # Store remember me preference
            if hasattr(self, 'remember_check'):
                remember_me = 'true' if self.remember_check.isChecked() else 'false'
                db_handler.set_app_config('remember_me', remember_me)
                
                if self.remember_check.isChecked():
                    db_handler.set_app_config('stored_password', password)
            
            # Try to sync if server is available
            if sync_manager.check_server_status() and not sync_manager.access_token:
                self.show_loading(True, "Syncing data from server...")
                
                QTimer.singleShot(100, lambda: self.perform_sync_and_open_dashboard(
                    user, email, password, is_online
                ))
            else:
                # Open dashboard directly
                self.show_loading(True, "Loading dashboard...")
                QTimer.singleShot(500, lambda: self.open_dashboard(user, is_online))
            
        except Exception as e:
            logger.error(f"Error in handle_successful_login: {e}")
            self.show_loading(False)
            self.show_error(f"Failed to process login: {str(e)}")
    
    def perform_sync_and_open_dashboard(self, user: dict, email: str, password: str, is_online: bool):
        """Perform sync and then open dashboard"""
        try:
            # Get API token
            if sync_manager.login_to_api(email, password):
                # Perform sync
                sync_manager.full_sync()
                
                # Update is_online status
                is_online = True
                
                # Start auto-sync if enabled
                if hasattr(self, 'auto_sync_check') and self.auto_sync_check.isChecked():
                    sync_manager.start_auto_sync()
            
            # Open dashboard
            self.open_dashboard(user, is_online)
            
        except Exception as e:
            logger.error(f"Sync error: {e}")
            # Open dashboard even if sync fails
            self.open_dashboard(user, False)
    
    def open_dashboard(self, user_data: dict,is_online: bool = False):
        """Open dashboard window"""
        self.dashboard = DashboardWindow(user_data,is_online)
        self.dashboard.show()
        
        # Fade out animation
        self.fade_out = QPropertyAnimation(self, b"windowOpacity")
        self.fade_out.setDuration(300)
        self.fade_out.setStartValue(1)
        self.fade_out.setEndValue(0)
        self.fade_out.finished.connect(self.close)
        self.fade_out.start()
    
    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        window_geometry = self.geometry()
        x = (screen.width() - window_geometry.width()) // 2
        y = (screen.height() - window_geometry.height()) // 2
        self.move(x, y)
    
    def closeEvent(self, event):
        """Handle window close"""
        if hasattr(self, 'network_timer'):
            self.network_timer.stop()
        
        sync_manager.stop_auto_sync()
        db_handler.close_connection()
        
        event.accept()