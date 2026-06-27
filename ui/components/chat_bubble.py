# ui/components/chat_bubble.py
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QFrame, QLabel, QVBoxLayout, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from ui.styles import BUBBLE_USER_STYLE, BUBBLE_MOON_STYLE

class ChatBubble(QWidget):
    """
    A widget representing a single message.
    Automatically handles formatting, wrapping, and alignment.
    """
    def __init__(self, text: str, is_user: bool, parent=None):
        super().__init__(parent)
        
        # Main layout for the widget
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(10, 5, 10, 5)
        
        # The bubble frame
        self.frame = QFrame(self)
        self.frame.setStyleSheet(BUBBLE_USER_STYLE if is_user else BUBBLE_MOON_STYLE)
        
        # Frame layout to hold text
        frame_layout = QVBoxLayout(self.frame)
        frame_layout.setContentsMargins(12, 10, 12, 10)
        
        # Message Label
        self.label = QLabel(text, self.frame)
        self.label.setWordWrap(True)
        self.label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        frame_layout.addWidget(self.label)
        
        # Alignment & Spacing
        if is_user:
            self.main_layout.addStretch()
            self.main_layout.addWidget(self.frame)
            # Limit max width of bubble to 70% of parent width roughly
            self.frame.setMaximumWidth(450)
        else:
            self.main_layout.addWidget(self.frame)
            self.main_layout.addStretch()
            self.frame.setMaximumWidth(450)
            
        # Subtle fade-in animation
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(250)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.anim.start()
        
    def adjust_width(self, max_width: int):
        self.frame.setMaximumWidth(int(max_width * 0.75))
