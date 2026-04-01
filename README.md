# PNG → SVG コンバーター

VTracer エンジンを使用した高画質 PNG → SVG 変換 GUI アプリケーション。

## セットアップ

```bash
pip install -r requirements.txt
```

## 起動

```bash
python main.py
```

## 使い方

1. アプリを起動
2. PNG画像をウィンドウにドラッグ＆ドロップ（またはクリックして選択）
3. プリセットを選択（最高画質 / バランス / 軽量）
4. 「SVGに変換」ボタンをクリック
5. 変換結果をプレビューで確認
6. 「SVGを保存」で出力

## 技術スタック

- **GUI**: PySide6 (Qt6)
- **変換エンジン**: VTracer (Rust製、高速・高画質)
- **画像処理**: Pillow
