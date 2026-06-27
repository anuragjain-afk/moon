# ui/app.py
import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QLabel, QPushButton, QFrame, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QIcon, QMouseEvent

from ui.styles import THEME_STYLESHEET
from ui.components.chat_bubble import ChatBubble
from ui.components.input_bar import InputBar
from ui.components.status_indicator import StatusIndicator
from ui.worker import MoonWorker
from modules.memory import load_memory
from config import ASSISTANT_NAME

class TitleBar(QWidget):
    """
    Custom title bar for frameless window.
    Allows dragging the window and contains close/minimize buttons.
    """
    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.parent_window = parent_window
        self.setObjectName("TitleBar")
        self.setFixedHeight(45)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 10, 0)
        
        # Window Title/Logo
        self.title_label = QLabel(f"🌙  {ASSISTANT_NAME}", self)
        self.title_label.setObjectName("TitleLabel")
        layout.addWidget(self.title_label)
        
        layout.addStretch()
        
        # Minimize button
        self.min_btn = QPushButton("—", self)
        self.min_btn.setObjectName("MinimizeButton")
        self.min_btn.setFixedSize(35, 35)
        self.min_btn.clicked.connect(self.parent_window.showMinimized)
        layout.addWidget(self.min_btn)
        
        # Close button
        self.close_btn = QPushButton("✕", self)
        self.close_btn.setObjectName("CloseButton")
        self.close_btn.setFixedSize(35, 35)
        self.close_btn.clicked.connect(self.parent_window.close)
        layout.addWidget(self.close_btn)
        
        self.drag_position = QPoint()

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.parent_window.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.parent_window.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()


class MoonWindow(QMainWindow):
    """
    The main window for the Moon Desktop AI Assistant.
    """
    def __init__(self):
        super().__init__()
        
        # Window configurations
        self.setWindowTitle(ASSISTANT_NAME)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowMinMaxButtonsHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.resize(500, 680)
        self.setMinimumSize(400, 500)
        
        # Load theme stylesheet
        self.setStyleSheet(THEME_STYLESHEET)
        
        # Set app icon if exists
        icon_path = os.path.join("assets", "moon_icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
            
        # Main layout container
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 1. Custom Title Bar
        self.title_bar = TitleBar(self)
        main_layout.addWidget(self.title_bar)
        
        # 2. Chat Scroll Area
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.scroll_widget = QWidget()
        self.scroll_widget.setObjectName("scrollAreaWidgetContents")
        self.chat_layout = QVBoxLayout(self.scroll_widget)
        self.chat_layout.setContentsMargins(15, 15, 15, 15)
        self.chat_layout.setSpacing(12)
        
        # Spacer that pushes messages to the top
        self.chat_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        self.chat_layout.addItem(self.chat_spacer)
        
        self.scroll_area.setWidget(self.scroll_widget)
        main_layout.addWidget(self.scroll_area)
        
        # 3. Status Indicator Row (placed between Chat and Input)
        self.status_container = QWidget(self)
        status_layout = QHBoxLayout(self.status_container)
        status_layout.setContentsMargins(15, 5, 15, 5)
        self.status_indicator = StatusIndicator(self.status_container)
        status_layout.addWidget(self.status_indicator)
        status_layout.addStretch()
        main_layout.addWidget(self.status_container)
        
        # 4. Input Bar
        self.input_bar = InputBar(self)
        self.input_bar.submitted.connect(self.handle_user_submit)
        self.input_bar.voice_toggled.connect(self.handle_voice_toggle)
        main_layout.addWidget(self.input_bar)
        
        # Worker Thread Setup
        self.worker = MoonWorker()
        self.worker.message_received.connect(self.add_message_bubble)
        self.worker.intent_detected.connect(self.show_intent_badge)
        self.worker.recording_state_changed.connect(self.update_recording_ui)
        self.worker.voice_error.connect(self.show_voice_error)
        self.worker.start()
        
        # Initial greeting bubble
        self.show_greeting()

    def show_greeting(self):
        name = load_memory().get("profile", {}).get("name", "")
        if name:
            greeting = f"Welcome back, {name}! How can I help you today?"
        else:
            greeting = f"Hello! I'm {ASSISTANT_NAME}, your personal desktop assistant. How can I help?"
        self.add_message_bubble("assistant", greeting)

    def handle_user_submit(self, text: str):
        self.status_indicator.show_status("Thinking...", "default")
        self.worker.submit_query(text)

    def handle_voice_toggle(self):
        self.status_indicator.show_status("Initializing Microphone...", "default")
        self.worker.trigger_voice()

    def add_message_bubble(self, role: str, text: str):
        is_user = (role == "user")
        
        # Remove "Thinking..." or previous status if assistant is responding
        if not is_user:
            self.status_indicator.clear_status()
            
        bubble = ChatBubble(text, is_user, self)
        # Insert bubble before the bottom spacer
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, bubble)
        
        # Auto scroll down
        self.scroll_to_bottom()

    def show_intent_badge(self, intent: str):
        if intent and intent != "ask_ai":
            self.status_indicator.show_status(f"Action: {intent}", "intent")
        else:
            self.status_indicator.clear_status()

    def update_recording_ui(self, is_recording: bool):
        self.input_bar.set_recording_state(is_recording)
        if is_recording:
            self.status_indicator.show_status("Listening... Speak now!", "active")
        else:
            self.status_indicator.show_status("Processing audio...", "default")

    def show_voice_error(self, message: str):
        self.status_indicator.show_status(message, "error")
        # Automatically clear error status after 3 seconds
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(3000, self.status_indicator.clear_status)

    def scroll_to_bottom(self):
        # Using singleShot ensures layout updates have completed before scrolling
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(50, lambda: self.scroll_area.verticalScrollBar().setValue(
            self.scroll_area.verticalScrollBar().maximum()
        ))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Adjust maximum widths of bubbles dynamically on window resize
        for i in range(self.chat_layout.count()):
            item = self.chat_layout.itemAt(i)
            if item.widget() and isinstance(item.widget(), ChatBubble):
                item.widget().adjust_width(self.width())

    def closeEvent(self, event):
        self.worker.stop()
        self.worker.wait()
        event.accept()


def launch_gui():
    app = QApplication(sys.argv)
    window = MoonWindow()
    window.show()
    sys.exit(app.exec())
