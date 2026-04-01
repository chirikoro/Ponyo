import os

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QGroupBox,
    QCheckBox,
    QSpinBox,
    QGridLayout,
    QScrollArea,
    QProgressBar,
    QFileDialog,
    QMessageBox,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap

from converter import ICON_SIZES, ICON_PRESETS, IconGeneratorWorker


class IconSizeCheckbox(QWidget):
    def __init__(self, name: str, size: tuple, parent=None):
        super().__init__(parent)
        self.name = name
        self.size = size
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)

        self.checkbox = QCheckBox(name)
        self.checkbox.setStyleSheet("font-size: 13px; color: #cccccc;")
        layout.addWidget(self.checkbox, 1)

        if size:
            size_label = QLabel(f"{size[0]}x{size[1]}")
            size_label.setStyleSheet("font-size: 12px; color: #6366f1; font-weight: bold;")
            size_label.setFixedWidth(80)
            size_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            layout.addWidget(size_label)

    def is_checked(self) -> bool:
        return self.checkbox.isChecked()

    def set_checked(self, checked: bool):
        self.checkbox.setChecked(checked)


class IconPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._input_path = None
        self._worker = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        # 左側: プレビュー
        left = QVBoxLayout()

        preview_label = QLabel("元画像プレビュー")
        preview_label.setObjectName("sectionTitle")
        left.addWidget(preview_label)

        self._preview_area = QLabel()
        self._preview_area.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_area.setMinimumSize(400, 400)
        self._preview_area.setStyleSheet(
            "background-color: #111118; border: 1px solid #222233; border-radius: 12px;"
        )
        left.addWidget(self._preview_area, 1)

        self._image_info = QLabel("")
        self._image_info.setObjectName("fileInfo")
        self._image_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left.addWidget(self._image_info)

        # 結果グリッド
        result_label = QLabel("生成結果")
        result_label.setObjectName("sectionTitle")
        left.addWidget(result_label)

        result_scroll = QScrollArea()
        result_scroll.setWidgetResizable(True)
        result_scroll.setMinimumHeight(200)
        result_scroll.setStyleSheet(
            "QScrollArea { background-color: #111118; border: 1px solid #222233; border-radius: 12px; }"
        )
        self._result_container = QWidget()
        self._result_container.setStyleSheet("background: transparent;")
        self._result_grid = QGridLayout(self._result_container)
        self._result_grid.setSpacing(12)
        self._result_grid.setContentsMargins(12, 12, 12, 12)
        result_scroll.setWidget(self._result_container)
        left.addWidget(result_scroll, 1)

        layout.addLayout(left, 1)

        # 右側: 設定
        right = QVBoxLayout()
        right_widget = QWidget()
        right_widget.setFixedWidth(360)
        right_inner = QVBoxLayout(right_widget)
        right_inner.setContentsMargins(0, 0, 0, 0)
        right_inner.setSpacing(12)

        # プリセット選択
        preset_group = QGroupBox("プリセット")
        preset_layout = QVBoxLayout(preset_group)
        self._preset_combo = QComboBox()
        self._preset_combo.addItem("選択してください...")
        self._preset_combo.addItems(list(ICON_PRESETS.keys()))
        self._preset_combo.currentTextChanged.connect(self._apply_preset)
        preset_layout.addWidget(self._preset_combo)
        right_inner.addWidget(preset_group)

        # サイズ選択
        size_group = QGroupBox("出力サイズ")
        size_layout = QVBoxLayout(size_group)

        # 全選択/全解除ボタン
        btn_row = QHBoxLayout()
        select_all = QPushButton("全選択")
        select_all.setObjectName("secondary")
        select_all.setFixedHeight(32)
        select_all.clicked.connect(lambda: self._set_all_checked(True))
        btn_row.addWidget(select_all)

        deselect_all = QPushButton("全解除")
        deselect_all.setObjectName("secondary")
        deselect_all.setFixedHeight(32)
        deselect_all.clicked.connect(lambda: self._set_all_checked(False))
        btn_row.addWidget(deselect_all)
        size_layout.addLayout(btn_row)

        size_scroll = QScrollArea()
        size_scroll.setWidgetResizable(True)
        size_scroll.setMaximumHeight(280)
        size_inner = QWidget()
        size_inner.setStyleSheet("background: transparent;")
        size_inner_layout = QVBoxLayout(size_inner)
        size_inner_layout.setContentsMargins(0, 0, 0, 0)
        size_inner_layout.setSpacing(2)

        self._size_checkboxes = {}
        for name, size in ICON_SIZES.items():
            if name == "カスタムサイズ":
                continue
            cb = IconSizeCheckbox(name, size)
            size_inner_layout.addWidget(cb)
            self._size_checkboxes[name] = cb

        size_inner_layout.addStretch()
        size_scroll.setWidget(size_inner)
        size_layout.addWidget(size_scroll)
        right_inner.addWidget(size_group)

        # カスタムサイズ
        custom_group = QGroupBox("カスタムサイズ")
        custom_layout = QHBoxLayout(custom_group)

        self._custom_w = QSpinBox()
        self._custom_w.setRange(1, 4096)
        self._custom_w.setValue(256)
        self._custom_w.setPrefix("幅: ")
        self._custom_w.setSuffix("px")
        self._custom_w.setStyleSheet(
            "QSpinBox { background: #1a1a2e; color: #e0e0e0; border: 1px solid #333; "
            "border-radius: 6px; padding: 6px; font-size: 13px; }"
        )
        custom_layout.addWidget(self._custom_w)

        x_label = QLabel("x")
        x_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        x_label.setFixedWidth(20)
        custom_layout.addWidget(x_label)

        self._custom_h = QSpinBox()
        self._custom_h.setRange(1, 4096)
        self._custom_h.setValue(256)
        self._custom_h.setPrefix("高: ")
        self._custom_h.setSuffix("px")
        self._custom_h.setStyleSheet(
            "QSpinBox { background: #1a1a2e; color: #e0e0e0; border: 1px solid #333; "
            "border-radius: 6px; padding: 6px; font-size: 13px; }"
        )
        custom_layout.addWidget(self._custom_h)

        self._custom_check = QCheckBox("")
        self._custom_check.setFixedWidth(24)
        custom_layout.addWidget(self._custom_check)

        right_inner.addWidget(custom_group)

        # 出力形式
        fmt_group = QGroupBox("出力形式")
        fmt_layout = QHBoxLayout(fmt_group)
        self._fmt_combo = QComboBox()
        self._fmt_combo.addItems(["PNG", "ICO"])
        fmt_layout.addWidget(self._fmt_combo)
        right_inner.addWidget(fmt_group)

        # 生成ボタン
        self._generate_btn = QPushButton("アイコンを生成")
        self._generate_btn.setMinimumHeight(48)
        self._generate_btn.setStyleSheet("QPushButton { font-size: 16px; font-weight: bold; }")
        self._generate_btn.setEnabled(False)
        self._generate_btn.clicked.connect(self._start_generation)
        right_inner.addWidget(self._generate_btn)

        # プログレス
        self._progress = QProgressBar()
        self._progress.setVisible(False)
        self._progress.setFixedHeight(8)
        right_inner.addWidget(self._progress)

        self._status_label = QLabel("")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet("font-size: 12px; color: #888888;")
        right_inner.addWidget(self._status_label)

        right_inner.addStretch()
        right.addWidget(right_widget)
        layout.addLayout(right)

    def set_input_image(self, file_path: str):
        self._input_path = file_path
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            display = pixmap.scaled(
                400, 400,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self._preview_area.setPixmap(display)
            size_kb = os.path.getsize(file_path) / 1024
            self._image_info.setText(
                f"{pixmap.width()}x{pixmap.height()}px  |  {size_kb:.1f} KB"
            )
        self._generate_btn.setEnabled(True)
        self._clear_results()

    def _apply_preset(self, name: str):
        sizes = ICON_PRESETS.get(name)
        if not sizes:
            return
        self._set_all_checked(False)
        for size_name in sizes:
            if size_name in self._size_checkboxes:
                self._size_checkboxes[size_name].set_checked(True)

    def _set_all_checked(self, checked: bool):
        for cb in self._size_checkboxes.values():
            cb.set_checked(checked)

    def _get_selected_sizes(self) -> dict:
        sizes = {}
        for name, cb in self._size_checkboxes.items():
            if cb.is_checked():
                sizes[name] = cb.size
        if self._custom_check.isChecked():
            w = self._custom_w.value()
            h = self._custom_h.value()
            sizes[f"カスタム {w}x{h}"] = (w, h)
        return sizes

    def _clear_results(self):
        while self._result_grid.count():
            item = self._result_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _start_generation(self):
        if not self._input_path:
            return

        sizes = self._get_selected_sizes()
        if not sizes:
            QMessageBox.warning(self, "サイズ未選択", "少なくとも1つのサイズを選択してください。")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "保存先フォルダを選択")
        if not output_dir:
            return

        self._clear_results()
        self._generate_btn.setEnabled(False)
        self._progress.setVisible(True)
        self._progress.setRange(0, len(sizes))
        self._progress.setValue(0)
        self._status_label.setText("生成中...")

        fmt = self._fmt_combo.currentText()
        self._worker = IconGeneratorWorker(self._input_path, sizes, output_dir, fmt)
        self._worker.progress.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    def _on_progress(self, current: int, total: int):
        self._progress.setValue(current)

    def _on_finished(self, results: list):
        self._progress.setVisible(False)
        self._generate_btn.setEnabled(True)
        self._status_label.setText(f"{len(results)} 個のアイコンを生成しました!")

        self._clear_results()
        col_count = 4
        for i, (name, path, w, h) in enumerate(results):
            card = self._create_result_card(name, path, w, h)
            row = i // col_count
            col = i % col_count
            self._result_grid.addWidget(card, row, col)

    def _on_error(self, msg: str):
        self._progress.setVisible(False)
        self._generate_btn.setEnabled(True)
        self._status_label.setText("")
        QMessageBox.critical(self, "エラー", msg)

    def _create_result_card(self, name: str, path: str, w: int, h: int) -> QWidget:
        card = QWidget()
        card.setStyleSheet(
            "QWidget { background-color: #1a1a2e; border-radius: 8px; padding: 8px; }"
        )
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(8, 8, 8, 8)
        card_layout.setSpacing(4)

        thumb = QLabel()
        thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        thumb.setFixedSize(80, 80)
        thumb.setStyleSheet("background: transparent;")
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            display = pixmap.scaled(
                72, 72,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            thumb.setPixmap(display)
        card_layout.addWidget(thumb, 0, Qt.AlignmentFlag.AlignCenter)

        size_text = QLabel(f"{w}x{h}")
        size_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        size_text.setStyleSheet(
            "font-size: 11px; color: #6366f1; font-weight: bold; background: transparent;"
        )
        card_layout.addWidget(size_text)

        size_kb = os.path.getsize(path) / 1024
        info = QLabel(f"{size_kb:.1f} KB")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info.setStyleSheet("font-size: 10px; color: #888; background: transparent;")
        card_layout.addWidget(info)

        return card
