import os
import tempfile
from dataclasses import dataclass, field

import vtracer
from PIL import Image
from PySide6.QtCore import QThread, Signal


@dataclass
class ConversionParams:
    colormode: str = "color"
    hierarchical: str = "stacked"
    mode: str = "spline"
    filter_speckle: int = 4
    color_precision: int = 8
    layer_difference: int = 16
    corner_threshold: int = 60
    length_threshold: float = 4.0
    max_iterations: int = 10
    splice_threshold: int = 45
    path_precision: int = 8


PRESETS = {
    "最高画質": ConversionParams(
        filter_speckle=4,
        color_precision=8,
        layer_difference=16,
        mode="spline",
        hierarchical="stacked",
        path_precision=8,
        max_iterations=10,
    ),
    "バランス": ConversionParams(
        filter_speckle=8,
        color_precision=6,
        layer_difference=25,
        mode="spline",
        hierarchical="stacked",
        path_precision=5,
        max_iterations=10,
    ),
    "軽量": ConversionParams(
        filter_speckle=16,
        color_precision=4,
        layer_difference=48,
        mode="polygon",
        hierarchical="cutout",
        path_precision=3,
        max_iterations=4,
    ),
}


def validate_image(file_path: str) -> tuple[bool, str]:
    try:
        with Image.open(file_path) as img:
            if img.format not in ("PNG", "JPEG", "BMP", "GIF", "WEBP"):
                return False, f"非対応の画像形式です: {img.format}"
            return True, ""
    except Exception as e:
        return False, f"画像ファイルを開けません: {e}"


def convert_image_to_svg(input_path: str, params: ConversionParams) -> str:
    output_path = tempfile.mktemp(suffix=".svg")
    vtracer.convert_image_to_svg_py(
        input_path,
        output_path,
        colormode=params.colormode,
        hierarchical=params.hierarchical,
        mode=params.mode,
        filter_speckle=params.filter_speckle,
        color_precision=params.color_precision,
        layer_difference=params.layer_difference,
        corner_threshold=params.corner_threshold,
        length_threshold=params.length_threshold,
        max_iterations=params.max_iterations,
        splice_threshold=params.splice_threshold,
        path_precision=params.path_precision,
    )
    return output_path


ICON_SIZES = {
    "favicon 16x16": (16, 16),
    "favicon 32x32": (32, 32),
    "favicon 48x48": (48, 48),
    "Apple Touch Icon 57x57": (57, 57),
    "Apple Touch Icon 60x60": (60, 60),
    "Apple Touch Icon 72x72": (72, 72),
    "Apple Touch Icon 76x76": (76, 76),
    "Apple Touch Icon 114x114": (114, 114),
    "Apple Touch Icon 120x120": (120, 120),
    "Apple Touch Icon 144x144": (144, 144),
    "Apple Touch Icon 152x152": (152, 152),
    "Apple Touch Icon 180x180": (180, 180),
    "Android 192x192": (192, 192),
    "Android 512x512": (512, 512),
    "OGP画像 1200x630": (1200, 630),
    "カスタムサイズ": None,
}

ICON_PRESETS = {
    "favicon セット": ["favicon 16x16", "favicon 32x32", "favicon 48x48"],
    "Apple Touch Icon セット": [
        "Apple Touch Icon 60x60",
        "Apple Touch Icon 76x76",
        "Apple Touch Icon 120x120",
        "Apple Touch Icon 152x152",
        "Apple Touch Icon 180x180",
    ],
    "Android セット": ["Android 192x192", "Android 512x512"],
    "全サイズ": [k for k in ICON_SIZES if k != "カスタムサイズ"],
}


def resize_image(input_path: str, width: int, height: int, output_path: str, fmt: str = "PNG"):
    with Image.open(input_path) as img:
        if img.mode == "RGBA" and fmt == "ICO":
            resized = img.resize((width, height), Image.Resampling.LANCZOS)
        elif img.mode != "RGBA":
            img = img.convert("RGBA")
            resized = img.resize((width, height), Image.Resampling.LANCZOS)
        else:
            resized = img.resize((width, height), Image.Resampling.LANCZOS)

        if fmt == "ICO":
            resized.save(output_path, format="ICO", sizes=[(width, height)])
        else:
            resized.save(output_path, format=fmt)
    return output_path


class IconGeneratorWorker(QThread):
    finished = Signal(list)  # list of (name, path) tuples
    progress = Signal(int, int)  # current, total
    error = Signal(str)

    def __init__(self, input_path: str, sizes: dict, output_dir: str, fmt: str = "PNG"):
        super().__init__()
        self.input_path = input_path
        self.sizes = sizes  # {name: (w, h)}
        self.output_dir = output_dir
        self.fmt = fmt

    def run(self):
        try:
            valid, msg = validate_image(self.input_path)
            if not valid:
                self.error.emit(msg)
                return

            results = []
            total = len(self.sizes)
            for i, (name, (w, h)) in enumerate(self.sizes.items()):
                ext = ".ico" if self.fmt == "ICO" else ".png"
                safe_name = name.replace(" ", "_").replace("/", "_")
                output_path = os.path.join(self.output_dir, f"{safe_name}_{w}x{h}{ext}")
                resize_image(self.input_path, w, h, output_path, self.fmt)
                results.append((name, output_path, w, h))
                self.progress.emit(i + 1, total)

            self.finished.emit(results)
        except Exception as e:
            self.error.emit(f"リサイズエラー: {e}")


class ConversionWorker(QThread):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, input_path: str, params: ConversionParams):
        super().__init__()
        self.input_path = input_path
        self.params = params

    def run(self):
        try:
            valid, msg = validate_image(self.input_path)
            if not valid:
                self.error.emit(msg)
                return
            output_path = convert_image_to_svg(self.input_path, self.params)
            self.finished.emit(output_path)
        except Exception as e:
            self.error.emit(f"変換エラー: {e}")
