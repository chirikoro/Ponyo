import os

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QStatusBar,
    QStackedWidget,
)
from PySide6.QtCore import Qt

from converter import ConversionWorker, ConversionParams
from ui.drop_zone import DropZone
from ui.preview_panel import PreviewPanel
from ui.settings_panel import SettingsPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PNG → SVG コンバーター")
        self.setMinimumSize(1100, 750)
        self.resize(1200, 800)

        self._input_path = None
        self._output_path = None
        self._worker = None

        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(24, 20, 24, 16)
        main_layout.setSpacing(16)

        # ヘッダー
        header = QHBoxLayout()
        title_area = QVBoxLayout()
        title = QLabel("PNG → SVG コンバーター")
        title.setObjectName("title")
        title_area.addWidget(title)

        subtitle = QLabel("VTracer エンジンによる高画質ベクター変換")
        subtitle.setObjectName("subtitle")
        title_area.addWidget(subtitle)
        header.addLayout(title_area)
        header.addStretch()

        # 新しい画像ボタン（結果表示時用）
        self._new_btn = QPushButton("新しい画像")
        self._new_btn.setObjectName("secondary")
        self._new_btn.clicked.connect(self._reset)
        self._new_btn.setVisible(False)
        header.addWidget(self._new_btn)

        # 保存ボタン
        self._save_btn = QPushButton("SVGを保存")
        self._save_btn.clicked.connect(self._save_svg)
        self._save_btn.setVisible(False)
        header.addWidget(self._save_btn)

        main_layout.addLayout(header)

        # コンテンツエリア
        self._content_stack = QStackedWidget()

        # ページ1: ドロップゾーン
        self._drop_zone = DropZone()
        self._drop_zone.file_dropped.connect(self._on_file_selected)
        self._content_stack.addWidget(self._drop_zone)

        # ページ2: プレビュー + 設定
        editor_page = QWidget()
        editor_layout = QHBoxLayout(editor_page)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        editor_layout.setSpacing(20)

        self._preview_panel = PreviewPanel()
        editor_layout.addWidget(self._preview_panel, 1)

        self._settings_panel = SettingsPanel()
        self._settings_panel.convert_requested.connect(self._start_conversion)
        editor_layout.addWidget(self._settings_panel)

        self._content_stack.addWidget(editor_page)
        main_layout.addWidget(self._content_stack, 1)

        # ステータスバー
        status = QStatusBar()
        self.setStatusBar(status)
        status.showMessage("画像をドラッグ＆ドロップ、またはクリックして選択してください")

    def _on_file_selected(self, file_path: str):
        self._input_path = file_path
        self._output_path = None
        self._content_stack.setCurrentIndex(1)
        self._preview_panel.show_original(file_path)
        self._settings_panel.set_convert_enabled(True)
        self._new_btn.setVisible(True)
        self._save_btn.setVisible(False)
        filename = os.path.basename(file_path)
        self.statusBar().showMessage(f"読み込み完了: {filename}")

    def _start_conversion(self):
        if not self._input_path:
            return

        params = self._settings_panel.get_params()
        self._settings_panel.set_converting(True)
        self.statusBar().showMessage("変換中...")

        self._worker = ConversionWorker(self._input_path, params)
        self._worker.finished.connect(self._on_conversion_done)
        self._worker.error.connect(self._on_conversion_error)
        self._worker.start()

    def _on_conversion_done(self, output_path: str):
        self._output_path = output_path
        self._settings_panel.set_converting(False)
        self._preview_panel.show_result(output_path)
        self._save_btn.setVisible(True)

        in_size = os.path.getsize(self._input_path) / 1024
        out_size = os.path.getsize(output_path) / 1024
        self.statusBar().showMessage(
            f"変換完了!  PNG: {in_size:.1f} KB → SVG: {out_size:.1f} KB"
        )
        self._settings_panel.set_status("変換完了!")

    def _on_conversion_error(self, error_msg: str):
        self._settings_panel.set_converting(False)
        self.statusBar().showMessage(f"エラー: {error_msg}")
        QMessageBox.critical(self, "変換エラー", error_msg)

    def _save_svg(self):
        if not self._output_path:
            return

        base_name = os.path.splitext(os.path.basename(self._input_path))[0]
        default_name = f"{base_name}.svg"

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "SVGファイルを保存",
            default_name,
            "SVGファイル (*.svg);;すべてのファイル (*)",
        )
        if save_path:
            with open(self._output_path, "rb") as src:
                data = src.read()
            with open(save_path, "wb") as dst:
                dst.write(data)
            self.statusBar().showMessage(f"保存完了: {save_path}")

    def _reset(self):
        self._input_path = None
        self._output_path = None
        self._content_stack.setCurrentIndex(0)
        self._preview_panel.original.clear()
        self._preview_panel.result.clear()
        self._settings_panel.set_convert_enabled(False)
        self._settings_panel.set_status("")
        self._new_btn.setVisible(False)
        self._save_btn.setVisible(False)
        self.statusBar().showMessage("画像をドラッグ＆ドロップ、またはクリックして選択してください")
