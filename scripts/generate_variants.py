#!/usr/bin/env python3

from pathlib import Path
from PIL import Image
from numpy import array, around, concatenate, uint8, float64
from numpy.typing import NDArray
from numpy.linalg import inv
from math import tau, sin, cos

assets_path = Path("..") / "sts_creator" / "static" / "image" / "sts2" / "ui"

rgb_to_yiq = array([
    [0.2989,  0.5959,  0.2115],
    [0.5870, -0.2774, -0.5229],
    [0.1140, -0.3216,  0.3114],
], float64)
yiq_to_rgb = inv(rgb_to_yiq).astype(float64)

def hsv_transform(h: float, s: float, v: float) -> NDArray[float64]:
    hue_angle = h * tau
    sin_hue = sin(hue_angle)
    cos_hue = cos(hue_angle)
    mat = rgb_to_yiq @ array([
        [1.0, 0, 0],
        [0, cos_hue, -sin_hue],
        [0, sin_hue, cos_hue],
    ], float64)
    mat[:, 1:3] *= s
    mat *= v
    mat @= yiq_to_rgb
    return mat

def generate_variants(image_path: Path, variants: list[tuple[NDArray[float64], Path]]):
    img = array(Image.open(image_path), uint8)
    rgb = img[:, :, 0:3].astype(float64)
    rgb /= 255
    alpha = img[:, :, 3:4]
    for variant_transform, variant_path in variants:
        out_rgb = rgb @ variant_transform
        out_rgb *= 255
        around(out_rgb, out=out_rgb)
        out_rgb.clip(0, 255, out=out_rgb)
        Image.fromarray(concatenate((out_rgb.astype(uint8), alpha), 2)).save(variant_path)

char_hsv_adjustments = [
    ("ironclad", 0.025, 0.85, 1.0),
    ("silent", 0.32, 0.45, 1.2),
    ("defect", 0.55, 0.9, 1.0),
    ("regent", 0.12, 1.5, 1.2),
    ("necrobinder", 0.965, 0.55, 1.2),
    ("colorless", 1.0, 0.0, 1.2),
    ("curse", 0.85, 0.05, 0.55),
]

rarity_hsv_adjustments = [
    ("common", 1.0, 0.0, 0.85),
    ("rare", 0.563, 1.198, 1.14),
    ("event", 0.875, 0.85, 0.9),
    ("quest", 0.515, 1.727, 0.9),
    ("status", 0.634, 0.35, 0.8),
    ("curse", 0.27, 1.1, 0.9),
    ("ancient", 0.0, 0.2, 0.9),
]

rarity_assets = [
    "card_banner_uncommon",
    "card_plaque_uncommon_s",
    "card_plaque_uncommon",
    *(f"card_portrait_border_uncommon_{type}" for type in ["attack", "skill", "power"])
]

def main():
    out_path = Path("ui_assets")
    out_path.mkdir(exist_ok=True)

    char_transforms = [(char, hsv_transform(h, s, v)) for char, h, s, v in char_hsv_adjustments]
    for type in ["attack", "skill", "power"]:
        variants = [(transform, out_path / f"card_frame_{char}_{type}.png") for char, transform in char_transforms]
        generate_variants(assets_path / f"card_frame_{type}.png", variants)

    rarity_transforms = [(rarity, hsv_transform(h, s, v)) for rarity, h, s, v in rarity_hsv_adjustments]
    for asset in rarity_assets:
        variants = [(transform, out_path / f"{asset.replace("uncommon", rarity)}.png") for rarity, transform in rarity_transforms]
        generate_variants(assets_path / f"{asset}.png", variants)

    generate_variants(assets_path / "card_enchant_original.png", [(hsv_transform(0.25, 0.4, 1.0), out_path / "card_enchant.png")])

if __name__ == "__main__":
    main()
