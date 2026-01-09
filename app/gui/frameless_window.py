import sys
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

class FramelessWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        # self.setAttribute(Qt.WA_TranslucentBackground, True)
        
        # Window state
        self._is_maximized = False
        self._is_resizing = False
        self._drag_position = QPoint()
        self._resize_direction = None
        self._resize_margin = 8
        
        # Setup UI
        self.setup_ui()
        
        # Set minimum size
        self.setMinimumSize(400, 300)
        
        # Apply styles
        self.apply_styles()
        
        # Track mouse for resizing
        self.setMouseTracking(True)
        
    def setup_ui(self):
        # Main container with shadow
        self.main_container = QWidget(self)
        self.main_container.setObjectName("mainContainer")
        
        # Shadow effect
        shadow = QGraphicsDropShadowEffect(self.main_container)
        shadow.setBlurRadius(25)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 2)
        self.main_container.setGraphicsEffect(shadow)
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.main_container)
        
        # Container layout
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        
        # Title bar
        self.title_bar = QWidget()
        self.title_bar.setObjectName("titleBar")
        self.title_bar.setFixedHeight(40)
        self.title_bar.setMouseTracking(True)
        
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(15, 0, 10, 0)
        title_layout.setSpacing(0)
        
        # Title label
        self.title_label = QLabel("ColdStore Desktop")
        self.title_label.setObjectName("titleLabel")
        
        # Spacer
        spacer = QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum)
        
        # Window control buttons
        self.minimize_btn = QPushButton("−")
        self.minimize_btn.setObjectName("minimizeBtn")
        self.minimize_btn.setFixedSize(40, 28)
        self.minimize_btn.setCursor(Qt.PointingHandCursor)
        self.minimize_btn.clicked.connect(self.showMinimized)
        
        self.maximize_btn = QPushButton("□")
        self.maximize_btn.setObjectName("maximizeBtn")
        self.maximize_btn.setFixedSize(40, 28)
        self.maximize_btn.setCursor(Qt.PointingHandCursor)
        self.maximize_btn.clicked.connect(self.toggle_maximize_restore)
        
        self.close_btn = QPushButton("×")
        self.close_btn.setObjectName("closeBtn")
        self.close_btn.setFixedSize(40, 28)
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.clicked.connect(self.close)
        
        # Add to title bar
        title_layout.addWidget(self.title_label)
        title_layout.addItem(spacer)
        title_layout.addWidget(self.minimize_btn)
        title_layout.addWidget(self.maximize_btn)
        title_layout.addWidget(self.close_btn)
        
        # Content area
        self.content_widget = QWidget()
        self.content_widget.setObjectName("contentWidget")
        self.content_widget.setMouseTracking(True)
        
        # Content area layout
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        
        # Add to container
        container_layout.addWidget(self.title_bar)
        container_layout.addWidget(self.content_widget, 1)
        
    def apply_styles(self):
        style = """
            #mainContainer {
                background-color: #ffffff;
                border-radius: 8px;
                border: 1px solid #e0e0e0;
            }
            
            #titleBar {
                background-color: #f8f9fa;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                border-bottom: 1px solid #e9ecef;
            }
            
            #titleLabel {
                color: #495057;
                font-weight: 600;
                font-size: 14px;
                padding: 10px 0;
                font-family: 'Roboto', 'Segoe UI', sans-serif;
            }
            
            #minimizeBtn, #maximizeBtn {
                background-color: transparent;
                color: #495057;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: 400;
                margin: 0;
                padding: 0;
            }
            
            #minimizeBtn:hover {
                background-color: #e9ecef;
                color: #495057;
            }
            
            #maximizeBtn:hover {
                background-color: #e9ecef;
                color: #495057;
            }
            
            #closeBtn {
                background-color: transparent;
                color: #495057;
                border: none;
                border-radius: 4px;
                font-size: 18px;
                font-weight: 300;
                margin: 0;
                padding: 0;
            }
            
            #closeBtn:hover {
                background-color: #dc3545;
                color: #ffffff;
            }
            
            #contentWidget {
                background-color: #ffffff;
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
            }
        """
        self.setStyleSheet(style)
        
    def toggle_maximize_restore(self, event=None):
        if self.isMaximized():
            self.showNormal()
            self.maximize_btn.setText("□")
            self._is_maximized = False
        else:
            self.showMaximized()
            self.maximize_btn.setText("❐")
            self._is_maximized = True
            
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.position().toPoint()
            rect = self.rect()
            
            # Check if mouse is in resize area
            self._resize_direction = self.get_resize_direction(pos, rect)
            
            if self._resize_direction:
                self._resize_start_pos = event.globalPosition().toPoint()
                self._resize_start_geometry = self.geometry()
                self._is_resizing = True
                event.accept()
                return
                
            # Check if mouse is on title bar for dragging
            elif self.title_bar.underMouse():
                self._drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                self._is_resizing = False
                event.accept()
                return
                
        super().mousePressEvent(event)
        
    def get_resize_direction(self, pos, rect):
        """Get resize direction based on mouse position"""
        margin = self._resize_margin
        
        left = pos.x() <= margin
        right = pos.x() >= rect.width() - margin
        top = pos.y() <= margin
        bottom = pos.y() >= rect.height() - margin
        
        # Corners
        if left and top:
            return 'top-left'
        elif right and top:
            return 'top-right'
        elif left and bottom:
            return 'bottom-left'
        elif right and bottom:
            return 'bottom-right'
        # Edges
        elif left:
            return 'left'
        elif right:
            return 'right'
        elif top:
            return 'top'
        elif bottom:
            return 'bottom'
        else:
            return None
            
    def mouseMoveEvent(self, event):
        pos = event.position().toPoint()
        rect = self.rect()
        
        # Update cursor based on position
        resize_direction = self.get_resize_direction(pos, rect)
        
        if resize_direction:
            self.update_cursor(resize_direction)
        else:
            self.setCursor(Qt.ArrowCursor)
            
        # Handle resizing
        if self._is_resizing and self._resize_direction:
            self.handle_resize(event.globalPosition().toPoint())
            event.accept()
            return
            
        # Handle dragging
        elif event.buttons() == Qt.LeftButton and self.title_bar.underMouse() and not self._is_resizing:
            self.move(event.globalPosition().toPoint() - self._drag_position)
            event.accept()
            return
            
        super().mouseMoveEvent(event)
        
    def update_cursor(self, direction):
        """Update cursor based on resize direction"""
        cursors = {
            'left': Qt.SizeHorCursor,
            'right': Qt.SizeHorCursor,
            'top': Qt.SizeVerCursor,
            'bottom': Qt.SizeVerCursor,
            'top-left': Qt.SizeFDiagCursor,
            'top-right': Qt.SizeBDiagCursor,
            'bottom-left': Qt.SizeBDiagCursor,
            'bottom-right': Qt.SizeFDiagCursor
        }
        self.setCursor(cursors.get(direction, Qt.ArrowCursor))
        
    def mouseReleaseEvent(self, event):
        self._is_resizing = False
        self._resize_direction = None
        self.setCursor(Qt.ArrowCursor)
        super().mouseReleaseEvent(event)
        
    def handle_resize(self, global_pos):
        """Handle window resizing"""
        if not hasattr(self, '_resize_start_pos') or not hasattr(self, '_resize_start_geometry'):
            return
            
        geometry = self._resize_start_geometry
        new_geometry = QRect(geometry)
        
        dx = global_pos.x() - self._resize_start_pos.x()
        dy = global_pos.y() - self._resize_start_pos.y()
        
        if self._resize_direction == 'left':
            new_geometry.setLeft(geometry.left() + dx)
        elif self._resize_direction == 'right':
            new_geometry.setRight(geometry.right() + dx)
        elif self._resize_direction == 'top':
            new_geometry.setTop(geometry.top() + dy)
        elif self._resize_direction == 'bottom':
            new_geometry.setBottom(geometry.bottom() + dy)
        elif self._resize_direction == 'top-left':
            new_geometry.setTopLeft(geometry.topLeft() + QPoint(dx, dy))
        elif self._resize_direction == 'top-right':
            new_geometry.setTopRight(geometry.topRight() + QPoint(dx, dy))
        elif self._resize_direction == 'bottom-left':
            new_geometry.setBottomLeft(geometry.bottomLeft() + QPoint(dx, dy))
        elif self._resize_direction == 'bottom-right':
            new_geometry.setBottomRight(geometry.bottomRight() + QPoint(dx, dy))
            
        # Apply minimum size constraints
        min_width = self.minimumWidth()
        min_height = self.minimumHeight()
        
        if new_geometry.width() < min_width:
            if self._resize_direction in ['left', 'top-left', 'bottom-left']:
                new_geometry.setLeft(new_geometry.right() - min_width)
            elif self._resize_direction in ['right', 'top-right', 'bottom-right']:
                new_geometry.setRight(new_geometry.left() + min_width)
                
        if new_geometry.height() < min_height:
            if self._resize_direction in ['top', 'top-left', 'top-right']:
                new_geometry.setTop(new_geometry.bottom() - min_height)
            elif self._resize_direction in ['bottom', 'bottom-left', 'bottom-right']:
                new_geometry.setBottom(new_geometry.top() + min_height)
                
        self.setGeometry(new_geometry)
        
    def resizeEvent(self, event):
        """Handle resize events"""
        super().resizeEvent(event)
        # Update maximize button text based on window state
        if self.isMaximized():
            self.maximize_btn.setText("❐")
        else:
            self.maximize_btn.setText("□")
            
    def setWindowTitle(self, title):
        super().setWindowTitle(title)
        self.title_label.setText(title)