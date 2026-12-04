#!/usr/bin/env python3
"""Generate the degraded inputs used by Fig. 3 and Table 4.

Three degradations are produced on top of the REAL275 test set:

    low_light   heavy low light: multiplicative dimming, power-law response, sensor noise
    occlusion   rectangular occlusion: a fixed number of rectangles covering a target
                fraction of the image
    combined    low light followed by occlusion, in that order

Every method compared in Table 4 is evaluated on the *same* perturbed images, which is
what makes the comparison paired. Rectangles are sampled from a seed derived from the
file name, so the same image always receives the same occlusion regardless of the order
in which the directory is walked.

Usage
-----
    python scripts/make_perturbations.py --config configs/perturbation.yaml \
        --images data/REAL275/test --out data/REAL275/test_degraded

    python scripts/make_perturbations.py --config configs/perturbation.yaml \
        --images data/REAL275/test --out data/REAL275/test_degraded --export-examples
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import cv2
import numpy as np
import yaml

EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def stable_seed(name: str, base: int) -> int:
    """Seed that depends only on the file name, so runs are order independent."""
    digest = hashlib.sha1(name.encode("utf-8")).hexdigest()[:8]
    return (base + int(digest, 16)) % (2**32)


def apply_low_light(img: np.ndarray, cfg: dict, rng: np.random.Generator) -> np.ndarray:
    x = img.astype(np.float32) / 255.0
    x = np.clip(x * float(cfg["brightness_factor"]), 0.0, 1.0)
    x = np.power(x, float(cfg["gamma"]))
    sigma = float(cfg.get("noise_sigma", 0.0))
    if sigma > 0:
        x = np.clip(x + rng.normal(0.0, sigma, x.shape), 0.0, 1.0)
    if cfg.get("quantize", True):
        x = np.round(x * 255.0) / 255.0
    return np.clip(x * 255.0, 0, 255).astype(np.uint8)


def sample_rectangles(height: int, width: int, cfg: dict, rng: np.random.Generator):
    count = int(cfg["num_rectangles"])
    per_rect = float(cfg["area_fraction"]) * height * width / count
    lo, hi = cfg["aspect_range"]
    rects = []
    for _ in range(count):
        aspect = float(rng.uniform(lo, hi))
        rh = int(round(np.sqrt(per_rect / aspect)))
        rw = int(round(aspect * rh))
        rh = max(1, min(rh, height))
        rw = max(1, min(rw, width))
        y = int(rng.integers(0, height - rh + 1))
        x = int(rng.integers(0, width - rw + 1))
        rects.append((x, y, rw, rh))
    return rects


def apply_occlusion(img: np.ndarray, cfg: dict, rng: np.random.Generator) -> np.ndarray:
    out = img.copy()
    height, width = img.shape[:2]
    fill = cfg.get("fill", "zero")
    mean_value = int(img.reshape(-1, img.shape[2]).mean()) if img.ndim == 3 else int(img.mean())
    for x, y, rw, rh in sample_rectangles(height, width, cfg, rng):
        if fill == "zero":
            out[y:y + rh, x:x + rw] = 0
        elif fill == "mean":
            out[y:y + rh, x:x + rw] = mean_value
        elif fill == "noise":
            shape = (rh, rw, img.shape[2]) if img.ndim == 3 else (rh, rw)
            out[y:y + rh, x:x + rw] = rng.integers(0, 256, shape, dtype=np.uint8)
        else:
            raise ValueError(f"unknown fill mode: {fill}")
    return out


def degrade(img: np.ndarray, kind: str, cfg: dict, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if kind == "low_light":
        return apply_low_light(img, cfg, rng)
    if kind == "occlusion":
        return apply_occlusion(img, cfg, rng)
    if kind == "combined":
        out = img
        for step in cfg.get("compose_order", ["low_light", "occlusion"]):
            # Each step reads its own sub-dictionary; passing the combined block down
            # would leave brightness_factor and area_fraction unresolved.
            sub = cfg.get(step)
            if not isinstance(sub, dict):
                raise KeyError(
                    f"combined degradation needs a '{step}:' block in the config"
                )
            out = degrade(out, step, sub, seed)
        return out
    raise ValueError(f"unknown degradation: {kind}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=Path("configs/perturbation.yaml"))
    ap.add_argument("--images", type=Path, required=True, help="source image directory")
    ap.add_argument("--out", type=Path, required=True, help="output root directory")
    ap.add_argument("--kinds", nargs="+", default=["low_light", "occlusion", "combined"])
    ap.add_argument("--export-examples", action="store_true",
                    help="also write the three Fig. 3 example panels")
    args = ap.parse_args()

    cfg = load_config(args.config)
    base_seed = int(cfg.get("seed", 0))

    files = sorted(p for p in args.images.rglob("*") if p.suffix.lower() in EXTS)
    if not files:
        raise SystemExit(f"no images found under {args.images}")
    print(f"{len(files)} images, {len(args.kinds)} degradation(s)")

    for kind in args.kinds:
        kind_dir = args.out / kind
        kind_dir.mkdir(parents=True, exist_ok=True)
        kind_cfg = cfg[kind]
        if kind == "combined":
            kind_cfg = {**kind_cfg,
                        "low_light": cfg["low_light"],
                        "occlusion": cfg["occlusion"]}
        for src in files:
            img = cv2.imread(str(src), cv2.IMREAD_COLOR)
            if img is None:
                print(f"  skip unreadable: {src}")
                continue
            out = degrade(img, kind, kind_cfg, stable_seed(f"{kind}/{src.name}", base_seed))
            rel = src.relative_to(args.images).with_suffix(".png")
            dst = kind_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(dst), out)
        print(f"  wrote {kind} -> {kind_dir}")

    if args.export_examples:
        ex_dir = args.out / "examples"
        ex_dir.mkdir(parents=True, exist_ok=True)
        first = files[0]
        img = cv2.imread(str(first), cv2.IMREAD_COLOR)
        for kind in args.kinds:
            kind_cfg = cfg[kind]
            if kind == "combined":
                kind_cfg = {**kind_cfg,
                            "low_light": cfg["low_light"],
                            "occlusion": cfg["occlusion"]}
            out = degrade(img, kind, kind_cfg, stable_seed(f"{kind}/{first.name}", base_seed))
            cv2.imwrite(str(ex_dir / f"fig3_{kind}.png"), out)
        print(f"  examples -> {ex_dir}")


if __name__ == "__main__":
    main()
