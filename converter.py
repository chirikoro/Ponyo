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
