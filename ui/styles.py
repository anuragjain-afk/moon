# ui/styles.py
# Stylesheet and UI Theme Constants for Moon

THEME_STYLESHEET = """
QMainWindow {
    background-color: #0c0c0f;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

#scrollAreaWidgetContents {
    background-color: transparent;
}

QScrollBar:vertical {
    border: none;
    background: #141419;
    width: 6px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #3e3e4a;
    min-height: 20px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #625df5;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

#InputArea {
    background-color: #121218;
    border-top: 1px solid #1f1f2a;
}

QLineEdit {
    background-color: #171721;
    color: #ffffff;
    border: 1px solid #282837;
    border-radius: 20px;
    padding: 10px 15px;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
}

QLineEdit:focus {
    border: 1px solid #7c4dff;
}

QPushButton#SendButton {
    background-color: #7c4dff;
    color: #ffffff;
    border: none;
    border-radius: 20px;
    font-weight: bold;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
    padding: 10px;
    min-width: 40px;
    min-height: 40px;
}

QPushButton#SendButton:hover {
    background-color: #6c3bee;
}

QPushButton#SendButton:pressed {
    background-color: #5b2bdc;
}

QPushButton#VoiceButton {
    background-color: #1c1c28;
    border: 1px solid #2c2c3e;
    border-radius: 20px;
    min-width: 40px;
    min-height: 40px;
}

QPushButton#VoiceButton:hover {
    background-color: #2c2c3e;
    border-color: #7c4dff;
}

QPushButton#VoiceButton[recording="true"] {
    background-color: #ff3b30;
    border-color: #ff3b30;
}

#TitleBar {
    background-color: #07070a;
    border-bottom: 1px solid #14141e;
}

#TitleLabel {
    color: #ffffff;
    font-family: 'Segoe UI', sans-serif;
    font-weight: bold;
    font-size: 15px;
}

QPushButton#CloseButton {
    background: transparent;
    color: #a0a0a5;
    border: none;
    font-size: 16px;
    font-family: Arial;
}

QPushButton#CloseButton:hover {
    background-color: #e81123;
    color: white;
}

QPushButton#MinimizeButton {
    background: transparent;
    color: #a0a0a5;
    border: none;
    font-size: 16px;
    font-family: Arial;
}

QPushButton#MinimizeButton:hover {
    background-color: #2c2c3e;
    color: white;
}
"""

BUBBLE_USER_STYLE = """
QFrame {
    background-color: #1e1e2f;
    border: 1px solid #2e2e42;
    border-radius: 16px;
    padding: 12px;
}
QLabel {
    color: #f1f1f6;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
    background-color: transparent;
}
"""

BUBBLE_MOON_STYLE = """
QFrame {
    background-color: #131322;
    border: 1px solid #1e1e36;
    border-radius: 16px;
    padding: 12px;
}
QLabel {
    color: #e2e2e9;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
    background-color: transparent;
}
"""

STATUS_LABEL_STYLE = """
border-radius: 10px;
padding: 4px 8px;
font-family: 'Segoe UI', sans-serif;
font-size: 11px;
font-weight: bold;
color: #ffffff;
"""
