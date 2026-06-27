# ui/components/status_indicator.py
from PyQt6.QtWidgets import QLabel, QGraphicsOpacityEffect
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve
from ui.styles import STATUS_LABEL_STYLE

class StatusIndicator(QLabel):
    """
    A sleek indicator badge showing the current intent or status (e.g., [Intent: open_browser], Thinking...).
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(STATUS_LABEL_STYLE + "background-color: #1a1a24; border: 1px solid #2e2e3e;")
        self.hide()
        
        # Opacity effect for fade transitions
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
    def show_status(self, text: str, status_type: str = "default"):
        colors = {
            "default": "#1a1a24; border: 1px solid #2e2e3e;",
            "intent": "#251b40; border: 1px solid #5d3ebc;",
            "active": "#0f2d1e; border: 1px solid #228b22;",
            "error": "#3b1313; border: 1px solid #8b0000;"
        }
        bg_border = colors.get(status_type, colors["default"])
        self.setStyleSheet(STATUS_LABEL_STYLE + f"background-color: {bg_border}")
        self.setText(text)
        
        if not self.isVisible():
            self.show()
            self.fade(0.0, 1.0, 200)
            
    def clear_status(self):
        if self.isVisible():
            self.fade(1.0, 0.0, 200, hide_on_finished=True)

    def fade(self, start: float, end: float, duration: int, hide_on_finished: bool = False):
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(duration)
        self.anim.setStartValue(start)
        self.anim.setEndValue(end)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        if hide_on_finished:
            self.anim.finished.connect(self.hide)
        self.anim.start()
