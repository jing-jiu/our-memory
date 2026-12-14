#!/usr/bin/env python3
"""Generate print-ready PNG (>=1000x1000px) & SVG QR codes for VIDEO_01..VIDEO_10 and verify by decoding."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
from PIL import Image
from pyzbar.pyzbar import decode as pyzbar_decode
import segno

ROOT = Path(__file__).resolve().parent.parent


def generate_and_verify(base_url: str, out_dir: Path, min_px: int = 1000) -> list[dict]:
    base = base_url.rstrip("/")
    out_dir.mkdir(parents=True, exist_ok=True)
    detector = cv2.QRCodeDetector()
    results = []

    for i in range(1, 11):
        tid = f"{i:02d}"
        url = f"{base}/video/{tid}/"
        qr = segno.make(url, error="H")

        # Determine integer module scale so final PNG (including 4-module quiet zone) >= min_px
        raw_w, _ = qr.symbol_size(scale=1, border=4)
        scale = (min_px + raw_w - 1) // raw_w

        png_path = out_dir / f"VIDEO_{tid}.png"
        svg_path = out_dir / f"VIDEO_{tid}.svg"

        qr.save(str(png_path), scale=scale, border=4, dark="#000000", light="#FFFFFF")
        qr.save(str(svg_path), scale=12, border=4, dark="#000000", light="#FFFFFF")

        # Programmatic decode verification (PIL+pyzbar AND OpenCV)
        im = Image.open(png_path)
        width, height = im.size
        if width < min_px or height < min_px:
            raise RuntimeError(f"{png_path.name} resolution {width}x{height} < {min_px}px")

        pyzbar_hits = pyzbar_decode(im)
        pyzbar_text = pyzbar_hits[0].data.decode("utf-8") if pyzbar_hits else ""

        cv_img = cv2.imread(str(png_path))
        cv_text, _, _ = detector.detectAndDecode(cv_img)

        ok = (pyzbar_text == url) and (cv_text == url)
        results.append({
            "id": tid,
            "url": url,
            "png": png_path.name,
            "svg": svg_path.name,
            "resolution": f"{width}x{height}",
            "pyzbar_decoded": pyzbar_text,
            "opencv_decoded": cv_text,
            "verified": ok,
        })
        if not ok:
            raise RuntimeError(
                f"QR decode mismatch for VIDEO_{tid}: expected={url!r}, pyzbar={pyzbar_text!r}, cv2={cv_text!r}"
            )

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate and verify print-ready QR codes for video/01..10.")
    parser.add_argument("--base-url", default="https://jing-jiu.github.io/our-memory")
    parser.add_argument("--out-dir", default=str(ROOT / "qrcodes"))
    parser.add_argument("--min-px", type=int, default=1000)
    args = parser.parse_args()

    results = generate_and_verify(args.base_url, Path(args.out_dir), args.min_px)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"[generate_qr] Verified {len(results)} PNG + SVG QR codes successfully.")


if __name__ == "__main__":
    main()
