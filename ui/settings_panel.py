from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QSlider,
    QPushButton,
    QGroupBox,
    QProgressBar,
)
from PySide6.QtCore import Qt, Signal

from converter import ConversionParams, PRESETS


class ParamSlider(QWidget):
    value_changed = Signal()

    def __init__(self, label: str, min_val: int, max_val: int, default: int, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)

        self._label = QLabel(label)
        self._label.setFixedWidth(140)
        self._label.setStyleSheet("font-size: 13px; color: #cccccc;")
        layout.addWidget(self._label)

        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(min_val, max_val)
        self._slider.setValue(default)
        self._slider.setMinimumWidth(120)
        layout.addWidget(self._slider, 1)

        self._value_label = QLabel(str(default))
        self._value_label.setFixedWidth(40)
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._value_label.setStyleSheet("font-size: 13px; color: #6366f1; font-weight: bold;")
        layout.addWidget(self._value_label)

        self._slider.valueChanged.connect(self._on_change)

    def _on_change(self, val):
        self._value_label.setText(str(val))
        self.value_changed.emit()

    def value(self) -> int:
        return self._slider.value()

    def set_value(self, val: int):
        self._slider.setValue(val)


class SettingsPanel(QWidget):
    convert_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(360)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # プリセット
        preset_group = QGroupBox("プリセット")
        preset_layout = QVBoxLayout(preset_group)
        self._preset_combo = QComboBox()
        self._preset_combo.addItems(list(PRESETS.keys()))
        self._preset_combo.currentTextChanged.connect(self._apply_preset)
        preset_layout.addWidget(self._preset_combo)
        layout.addWidget(preset_group)

        # 詳細設定
        detail_group = QGroupBox("詳細設定")
        detail_layout = QVBoxLayout(detail_group)
        detail_layout.setSpacing(4)

        self._color_precision = ParamSlider("色の精度", 1, 8, 8)
        self._filter_speckle = ParamSlider("ノイズ除去", 1, 128, 4)
        self._layer_difference = ParamSlider("レイヤー差分", 1, 128, 16)
        self._corner_threshold = ParamSlider("角の閾値", 0, 180, 60)
        self._length_threshold = ParamSlider("長さの閾値", 1, 20, 4)
        self._max_iterations = ParamSlider("最大反復回数", 1, 20, 10)
        self._splice_threshold = ParamSlider("接合閾値", 1, 180, 45)
        self._path_precision = ParamSlider("パス精度", 1, 8, 8)

        for slider in [
            self._color_precision,
            self._filter_speckle,
            self._layer_difference,
            self._corner_threshold,
            self._length_threshold,
            self._max_iterations,
            self._splice_threshold,
            self._path_precision,
        ]:
            detail_layout.addWidget(slider)

        # カーブモード
        mode_layout = QHBoxLayout()
        mode_label = QLabel("カーブモード")
        mode_label.setFixedWidth(140)
        mode_label.setStyleSheet("font-size: 13px; color: #cccccc;")
        mode_layout.addWidget(mode_label)
        self._mode_combo = QComboBox()
        self._mode_combo.addItems(["spline", "polygon", "none"])
        mode_layout.addWidget(self._mode_combo, 1)
        detail_layout.addLayout(mode_layout)

        layout.addWidget(detail_group)

        # 変換ボタン
        self._convert_btn = QPushButton("SVGに変換")
        self._convert_btn.setMinimumHeight(48)
        self._convert_btn.setStyleSheet(
            "QPushButton { font-size: 16px; font-weight: bold; }"
        )
        self._convert_btn.clicked.connect(self.convert_requested.emit)
        self._convert_btn.setEnabled(False)
        layout.addWidget(self._convert_btn)

        # プログレスバー
        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        self._progress.setVisible(False)
        self._progress.setFixedHeight(8)
        layout.addWidget(self._progress)

        # ステータス
        self._status_label = QLabel("")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet("font-size: 12px; color: #888888;")
        layout.addWidget(self._status_label)

        layout.addStretch()

    def _apply_preset(self, name: str):
        preset = PRESETS.get(name)
        if not preset:
            return
        self._color_precision.set_value(preset.color_precision)
        self._filter_speckle.set_value(preset.filter_speckle)
        self._layer_difference.set_value(preset.layer_difference)
        self._corner_threshold.set_value(preset.corner_threshold)
        self._length_threshold.set_value(int(preset.length_threshold))
        self._max_iterations.set_value(preset.max_iterations)
        self._splice_threshold.set_value(preset.splice_threshold)
        self._path_precision.set_value(preset.path_precision)
        idx = self._mode_combo.findText(preset.mode)
        if idx >= 0:
            self._mode_combo.setCurrentIndex(idx)

    def get_params(self) -> ConversionParams:
        return ConversionParams(
            colormode="color",
            hierarchical="stacked",
            mode=self._mode_combo.currentText(),
            filter_speckle=self._filter_speckle.value(),
            color_precision=self._color_precision.value(),
            layer_difference=self._layer_difference.value(),
            corner_threshold=self._corner_threshold.value(),
            length_threshold=float(self._length_threshold.value()),
            max_iterations=self._max_iterations.value(),
            splice_threshold=self._splice_threshold.value(),
            path_precision=self._path_precision.value(),
        )

    def set_convert_enabled(self, enabled: bool):
        self._convert_btn.setEnabled(enabled)

    def set_converting(self, converting: bool):
        self._progress.setVisible(converting)
        self._convert_btn.setEnabled(not converting)
        if converting:
            self._status_label.setText("変換中...")
            self._convert_btn.setText("変換中...")
        else:
            self._status_label.setText("")
            self._convert_btn.setText("SVGに変換")

    def set_status(self, text: str):
        self._status_label.setText(text)
