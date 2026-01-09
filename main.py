import sys
import traceback
import logging
import logging.config
from PySide6.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PySide6.QtCore import Qt, QTimer, QCoreApplication
from PySide6.QtGui import QFont, QPixmap, QPainter, QColor
from app.gui.login_window import LoginWindow
from app.config import LOGGING_CONFIG
from app.startup import startup_manager
import warnings
from setup_local_db import create_database_if_not_exists

create_database_if_not_exists()

# Suppress warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

def setup_logging():
    """Setup logging configuration"""
    logging.config.dictConfig(LOGGING_CONFIG)

    # Reduce PySide6 logging
    logging.getLogger("PySide6").setLevel(logging.WARNING)

    # Fix Windows console encoding (ONLY if stdout exists)
    if sys.platform == "win32":
        import codecs
        if sys.stdout and hasattr(sys.stdout, "buffer"):
            sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, errors="replace")
        if sys.stderr and hasattr(sys.stderr, "buffer"):
            sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, errors="replace")

# def setup_logging():
#     """Setup logging configuration"""
#     logging.config.dictConfig(LOGGING_CONFIG)
#     # Reduce PySide6 logging
#     logging.getLogger("PySide6").setLevel(logging.WARNING)
    
#     # Fix Windows console encoding
#     if sys.platform == "win32":
#         import codecs
#         sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, errors='replace')
#         sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, errors='replace')

def create_splash_screen():
    """Create and show splash screen"""
    # Create a simple pixmap for splash screen
    splash_pix = QPixmap(400, 300)
    splash_pix.fill(QColor(255, 255, 255))
    
    # Draw some text on the pixmap
    painter = QPainter(splash_pix)
    painter.setPen(QColor(52, 152, 219))
    painter.setFont(QFont("Arial", 16, QFont.Bold))
    painter.drawText(splash_pix.rect(), Qt.AlignCenter, "Desktop Application\nLoading...")
    painter.end()
    
    splash = QSplashScreen(splash_pix, Qt.WindowStaysOnTopHint)
    splash.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
    
    return splash

def show_error_dialog(error_msg, detailed_msg=None):
    """Show error dialog in a safe way"""
    try:
        error_dialog = QMessageBox()
        error_dialog.setIcon(QMessageBox.Critical)
        error_dialog.setWindowTitle("Application Error")
        error_dialog.setText(f"Application failed to start: {error_msg}")
        if detailed_msg:
            error_dialog.setDetailedText(detailed_msg)
        error_dialog.exec()
    except:
        # If we can't show GUI, print to console
        print(f"Error: {error_msg}")
        if detailed_msg:
            print(f"Details: {detailed_msg}")

def main():
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set application name
    app.setApplicationName("Desktop Application")
    app.setOrganizationName("Desktop")
    
    # Set font
    font = QFont("Arial", 10)
    app.setFont(font)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show splash screen
    splash = create_splash_screen()
    splash.show()
    
    # Process events to show splash immediately
    app.processEvents()
    
    # Initialize application in background
    def initialize_app():
        try:
            logger.info("Starting application initialization...")
            
            # Perform startup initialization
            startup_manager.initialize()
            
            # Close splash
            splash.close()
            
            # Create and show login window
            try:
                logger.info("Creating login window...")
                window = LoginWindow()
                window.show()
                window.raise_()
                window.activateWindow()
                logger.info("Login window created successfully")
                
                # Keep reference to window to prevent garbage collection
                app.main_window = window
                
            except Exception as window_error:
                logger.error(f"Failed to create login window: {window_error}")
                traceback.print_exc()
                show_error_dialog(str(window_error), traceback.format_exc())
                sys.exit(1)
            
        except Exception as e:
            logger.error(f"Error during initialization: {e}")
            traceback.print_exc()
            splash.close()
            
            # Show error message
            show_error_dialog(str(e), traceback.format_exc())
            sys.exit(1)
    
    # Start initialization after short delay
    QTimer.singleShot(100, initialize_app)
    
    # Execute application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()