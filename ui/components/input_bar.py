# ui/components/input_bar.py
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QPushButton
from PyQt6.QtCore import pyqtSignal, Qt

class InputBar(QWidget):
    """
    Input bar containing text entry field, send button, and voice toggle button.
    """
    submitted = pyqtSignal(str)
    voice_toggled = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("InputArea")
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(10)
        
        # Text input field
        self.line_edit = QLineEdit(self)
        self.line_edit.setPlaceholderText("Type a message or command...")
        self.line_edit.returnPressed.connect(self.send_message)
        layout.addWidget(self.line_edit)
        
        # Voice (microphone) button
        self.voice_button = QPushButton("🎤", self)
        self.voice_button.setObjectName("VoiceButton")
        self.voice_button.setToolTip("Toggle Voice Command")
        self.voice_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.voice_button.clicked.connect(self.toggle_voice)
        layout.addWidget(self.voice_button)
        
        # Send button
        self.send_button = QPushButton("➤", self)
        self.send_button.setObjectName("SendButton")
        self.send_button.setToolTip("Send message")
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self.send_message)
        layout.addWidget(self.send_button)

    def send_message(self):
        text = self.line_edit.text().strip()
        if text:
            self.line_edit.clear()
            self.submitted.emit(text)

    def toggle_voice(self):
        self.voice_toggled.emit()
        
    def set_recording_state(self, is_recording: bool):
        self.voice_button.setProperty("recording", "true" if is_recording else "false")
        self.voice_button.setText("🔴" if is_recording else "🎤")
        self.voice_button.style().polish(self.voice_button)
