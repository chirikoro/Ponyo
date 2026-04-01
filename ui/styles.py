DARK_THEME = """
QMainWindow, QWidget {
    background-color: #0a0a0a;
    color: #e0e0e0;
    font-family: "Segoe UI", "Hiragino Sans", "Meiryo", "Noto Sans JP", sans-serif;
    font-size: 14px;
}

QLabel {
    color: #e0e0e0;
    background: transparent;
}

QLabel#title {
    font-size: 24px;
    font-weight: bold;
    color: #ffffff;
}

QLabel#subtitle {
    font-size: 13px;
    color: #888888;
}

QLabel#sectionTitle {
    font-size: 16px;
    font-weight: bold;
    color: #ffffff;
    padding: 4px 0;
}

QLabel#fileInfo {
    font-size: 12px;
    color: #aaaaaa;
}

QPushButton {
    background-color: #6366f1;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-size: 14px;
    font-weight: bold;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #7c7ff7;
}

QPushButton:pressed {
    background-color: #4f46e5;
}

QPushButton:disabled {
    background-color: #333333;
    color: #666666;
}

QPushButton#secondary {
    background-color: #1e1e2e;
    border: 1px solid #333333;
}

QPushButton#secondary:hover {
    background-color: #2a2a3e;
    border-color: #6366f1;
}

QPushButton#danger {
    background-color: #dc2626;
}

QPushButton#danger:hover {
    background-color: #ef4444;
}

QComboBox {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #333333;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 14px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #6366f1;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #888888;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #1a1a2e;
    color: #e0e0e0;
    border: 1px solid #333333;
    selection-background-color: #6366f1;
    selection-color: #ffffff;
    padding: 4px;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #333333;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #6366f1;
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::handle:horizontal:hover {
    background: #7c7ff7;
}

QSlider::sub-page:horizontal {
    background: #6366f1;
    border-radius: 3px;
}

QGroupBox {
    background-color: #111118;
    border: 1px solid #222233;
    border-radius: 12px;
    margin-top: 16px;
    padding: 20px 16px 16px 16px;
    font-size: 14px;
    font-weight: bold;
    color: #ffffff;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 8px;
    color: #ffffff;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: #111111;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #333333;
    border-radius: 4px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #555555;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QProgressBar {
    background-color: #1a1a2e;
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #6366f1;
    border-radius: 4px;
}

QStatusBar {
    background-color: #0a0a0a;
    color: #888888;
    font-size: 12px;
}
"""
