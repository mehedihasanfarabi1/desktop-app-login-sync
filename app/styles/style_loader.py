"""
Style loader for QSS stylesheets
"""

import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QWidget

class StyleManager:
    """Manage application styles"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.base_dir = self.get_base_dir()
            self.styles = {}
            self._initialized = True
    
    def get_base_dir(self):
        """Get base directory based on execution context"""
        if getattr(sys, 'frozen', False):
            # Running as executable
            return Path(sys.executable).parent
        else:
            # Running from source
            return Path(__file__).parent.parent.parent
    
    def load_qss(self, filename="main.qss"):
        """Load QSS file"""
        qss_path = self.base_dir / "app" / "styles" / filename
        
        if qss_path.exists():
            try:
                with open(qss_path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.styles[filename] = content
                print(f"✅ Loaded styles from: {qss_path}")
                return content
            except Exception as e:
                print(f"❌ Error reading QSS file: {e}")
                return ""
        else:
            print(f"⚠️ QSS file not found: {qss_path}")
            return ""
    
    def apply_to_app(self, filename="main.qss"):
        """Apply styles to entire application"""
        qss_content = self.load_qss(filename)
        if qss_content and QApplication.instance():
            QApplication.instance().setStyleSheet(qss_content)
            return True
        return False
    
    def apply_to_widget(self, widget, filename="main.qss"):
        """Apply styles to specific widget"""
        if not isinstance(widget, QWidget):
            raise ValueError("Widget must be a QWidget instance")
        
        qss_content = self.load_qss(filename)
        if qss_content:
            widget.setStyleSheet(qss_content)
            return True
        return False
    
    def get_style(self, filename="main.qss"):
        """Get QSS content without applying"""
        if filename in self.styles:
            return self.styles[filename]
        return self.load_qss(filename)

# Create singleton instance
style_manager = StyleManager()

# Convenience functions
def load_app_styles():
    """Load and apply styles to application"""
    return style_manager.apply_to_app()

def load_widget_styles(widget):
    """Load and apply styles to widget"""
    return style_manager.apply_to_widget(widget)

def get_styles():
    """Get QSS styles content"""
    return style_manager.get_style()