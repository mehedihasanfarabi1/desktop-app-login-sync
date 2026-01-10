from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QStackedWidget
)
from PySide6.QtCore import Qt

class ContentArea(QWidget):
    def __init__(self):
        super().__init__()
        self.pages = {}
        self.init_ui()

    def init_ui(self):
        self.setObjectName("contentArea")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Page container
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.register_pages()

    def register_pages(self):
        """Register all pages"""
        self.pages = {
            "dashboard": self.simple_page("📊 Dashboard"),
            "inventory": self.simple_page("📦 Inventory"),
            "sales": self.simple_page("💰 Sales"),
            "customers": self.simple_page("👥 Customers"),
            "reports": self.simple_page("📈 Reports"),
            "settings": self.simple_page("⚙️ Settings"),
        }

        for widget in self.pages.values():
            self.stacked_widget.addWidget(widget)

        # default page
        self.load_page("dashboard")

    def load_page(self, page_name, user_data=None):
        """Load page safely"""
        if page_name not in self.pages:
            return

        widget = self.pages[page_name]
        index = self.stacked_widget.indexOf(widget)
        self.stacked_widget.setCurrentIndex(index)

        # future support
        if user_data and hasattr(widget, "set_user_data"):
            widget.set_user_data(user_data)

    def simple_page(self, text):
        """Create a simple page with text starting from top"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(24, 24, 24, 24)  # margin optional
        layout.setSpacing(0)

        label = QLabel(text)
        label.setAlignment(Qt.AlignLeft | Qt.AlignTop)  # ← start from top-left
        label.setObjectName("pageTitle")
        label.setStyleSheet("""
            QLabel#pageTitle {
                font-size: 28px;
                font-weight: 600;
            }
        """)

        layout.addWidget(label)  # no stretch, top aligned

        return widget
