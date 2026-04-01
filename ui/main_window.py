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
    QTabBar,
)
from PySide6.QtCore import Qt

from converter import ConversionWorker, ConversionParams
from ui.drop_zone import DropZone
from ui.preview_panel import PreviewPanel
from ui.settings_panel import SettingsPanel
from ui.icon_panel import IconPanel


TAB_STYLE = """
QTabBar {
    background: transparent;
    border: none;
}
QTabBar::tab {
    background: #1a1a2e;
    color: #888888;
    border: 1px solid #222233;
    border-bottom: none;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    padding: 10px 28px;
    margin-right: 4px;
    font-size: 14px;
    font-weight: bold;
    min-width: 140px;
}
QTabBar::tab:selected {
    background: #111118;
    color: #ffffff;
    border-color: #6366f1;
    border-bottom: 2px solid #6366f1;
}
QTabBar::tab:hover:!selected {
    background: #222233;
    color: #cccccc;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("画像ツールボックス — SVG変換 & アイコン生成")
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
        main_layout.setSpacing(12)

        # ヘッダー
        header = QHBoxLayout()
        title_area = QVBoxLayout()
        title = QLabel("画像ツールボックス")
        title.setObjectName("title")
        title_area.addWidget(title)

        subtitle = QLabel("高画質 SVG変換  &  HPアイコン一括生成")
        subtitle.setObjectName("subtitle")
        title_area.addWidget(subtitle)
        header.addLayout(title_area)
        header.addStretch()

        # 新しい画像ボタン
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

        # タブバー
        self._tab_bar = QTabBar()
        self._tab_bar.setStyleSheet(TAB_STYLE)
        self._tab_bar.addTab("SVG 変換")
        self._tab_bar.addTab("アイコン生成")
        self._tab_bar.currentChanged.connect(self._on_tab_changed)
        main_layout.addWidget(self._tab_bar)

        # メインコンテンツのスタック（タブ全体を切り替え）
        self._main_stack = QStackedWidget()

        # === タブ1: SVG変換 ===
        svg_tab = QWidget()
        svg_layout = QVBoxLayout(svg_tab)
        svg_layout.setContentsMargins(0, 0, 0, 0)
        svg_layout.setSpacing(0)

        self._svg_content_stack = QStackedWidget()

        # SVGタブ内 ページ1: ドロップゾーン
        self._svg_drop_zone = DropZone()
        self._svg_drop_zone.file_dropped.connect(self._on_svg_file_selected)
        self._svg_content_stack.addWidget(self._svg_drop_zone)

        # SVGタブ内 ページ2: プレビュー + 設定
        svg_editor = QWidget()
        svg_editor_layout = QHBoxLayout(svg_editor)
        svg_editor_layout.setContentsMargins(0, 8, 0, 0)
        svg_editor_layout.setSpacing(20)

        self._preview_panel = PreviewPanel()
        svg_editor_layout.addWidget(self._preview_panel, 1)

        self._settings_panel = SettingsPanel()
        self._settings_panel.convert_requested.connect(self._start_conversion)
        svg_editor_layout.addWidget(self._settings_panel)

        self._svg_content_stack.addWidget(svg_editor)
        svg_layout.addWidget(self._svg_content_stack)
        self._main_stack.addWidget(svg_tab)

        # === タブ2: アイコン生成 ===
        icon_tab = QWidget()
        icon_layout = QVBoxLayout(icon_tab)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setSpacing(0)

        self._icon_content_stack = QStackedWidget()

        # アイコンタブ内 ページ1: ドロップゾーン
        self._icon_drop_zone = DropZone()
        self._icon_drop_zone.file_dropped.connect(self._on_icon_file_selected)
        self._icon_content_stack.addWidget(self._icon_drop_zone)

        # アイコンタブ内 ページ2: アイコンパネル
        self._icon_panel = IconPanel()
        self._icon_content_stack.addWidget(self._icon_panel)

        icon_layout.addWidget(self._icon_content_stack)
        self._main_stack.addWidget(icon_tab)

        main_layout.addWidget(self._main_stack, 1)

        # ステータスバー
        status = QStatusBar()
        self.setStatusBar(status)
        status.showMessage("画像をドラッグ＆ドロップ、またはクリックして選択してください")

    def _on_tab_changed(self, index: int):
        self._main_stack.setCurrentIndex(index)
        if index == 0:
            self._save_btn.setVisible(self._output_path is not None)
        else:
            self._save_btn.setVisible(False)

    # --- SVG変換タブ ---

    def _on_svg_file_selected(self, file_path: str):
        self._input_path = file_path
        self._output_path = None
        self._svg_content_stack.setCurrentIndex(1)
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

    # --- アイコン生成タブ ---

    def _on_icon_file_selected(self, file_path: str):
        self._icon_content_stack.setCurrentIndex(1)
        self._icon_panel.set_input_image(file_path)
        self._new_btn.setVisible(True)
        filename = os.path.basename(file_path)
        self.statusBar().showMessage(f"読み込み完了: {filename}")

    # --- 共通 ---

    def _reset(self):
        current_tab = self._tab_bar.currentIndex()
        if current_tab == 0:
            self._input_path = None
            self._output_path = None
            self._svg_content_stack.setCurrentIndex(0)
            self._preview_panel.original.clear()
            self._preview_panel.result.clear()
            self._settings_panel.set_convert_enabled(False)
            self._settings_panel.set_status("")
            self._save_btn.setVisible(False)
        else:
            self._icon_content_stack.setCurrentIndex(0)

        self._new_btn.setVisible(False)
        self.statusBar().showMessage("画像をドラッグ＆ドロップ、またはクリックして選択してください")
