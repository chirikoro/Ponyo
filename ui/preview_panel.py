import os

from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QByteArray
from PySide6.QtGui import QPixmap
from PySide6.QtSvgWidgets import QSvgWidget


class ImagePreview(QWidget):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header = QHBoxLayout()
        self._title_label = QLabel(title)
        self._title_label.setObjectName("sectionTitle")
        header.addWidget(self._title_label)

        self._info_label = QLabel("")
        self._info_label.setObjectName("fileInfo")
        self._info_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        header.addWidget(self._info_label)
        layout.addLayout(header)

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._scroll.setStyleSheet(
            "QScrollArea { background-color: #111118; border: 1px solid #222233; border-radius: 12px; }"
        )
        self._scroll.setMinimumHeight(300)

        self._container = QWidget()
        self._container.setStyleSheet("background: transparent;")
        self._container_layout = QVBoxLayout(self._container)
        self._container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._scroll.setWidget(self._container)

        layout.addWidget(self._scroll)

    def clear(self):
        while self._container_layout.count():
            item = self._container_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self._info_label.setText("")

    def show_pixmap(self, file_path: str):
        self.clear()
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            return

        label = QLabel()
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("background: transparent;")

        display = pixmap.scaled(
            600, 600,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        label.setPixmap(display)
        self._container_layout.addWidget(label)

        size_kb = os.path.getsize(file_path) / 1024
        w, h = pixmap.width(), pixmap.height()
        self._info_label.setText(f"{w}x{h}px  |  {size_kb:.1f} KB")

    def show_svg(self, file_path: str):
        self.clear()
        svg_widget = QSvgWidget()
        svg_widget.setStyleSheet("background: transparent;")

        with open(file_path, "rb") as f:
            svg_data = f.read()
        svg_widget.load(QByteArray(svg_data))

        renderer = svg_widget.renderer()
        if renderer and renderer.isValid():
            default_size = renderer.defaultSize()
            w, h = default_size.width(), default_size.height()
            max_dim = 600
            if w > max_dim or h > max_dim:
                scale = min(max_dim / w, max_dim / h)
                w = int(w * scale)
                h = int(h * scale)
            svg_widget.setFixedSize(w, h)

        self._container_layout.addWidget(svg_widget)

        size_kb = os.path.getsize(file_path) / 1024
        self._info_label.setText(f"SVG  |  {size_kb:.1f} KB")


class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        self.original = ImagePreview("元画像")
        self.result = ImagePreview("変換結果 (SVG)")

        layout.addWidget(self.original, 1)
        layout.addWidget(self.result, 1)

    def show_original(self, file_path: str):
        self.original.show_pixmap(file_path)
        self.result.clear()

    def show_result(self, file_path: str):
        self.result.show_svg(file_path)
