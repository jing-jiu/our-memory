#!/usr/bin/env python3
"""Validate links.json schema, all 20 static entry pages, HTTPS rules, and secret hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_MODES = {"redirect", "audio", "video", "page"}
TOKEN_PATTERN = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{20,})")


def validate() -> list[str]:
    errors: list[str] = []

    for req in ("index.html", ".nojekyll", ".gitignore", "robots.txt", "README.md", "links.json",
                "assets/style.css", "assets/player.js"):
        if not (ROOT / req).exists():
            errors.append(f"Missing required file: {req}")

    links_path = ROOT / "links.json"
    if not links_path.exists():
        return errors

    try:
        data = json.loads(links_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"Invalid JSON in links.json: {exc}"]

    items = data.get("items")
    if not isinstance(items, list) or len(items) != 10:
        errors.append(f"Expected 10 items in links.json, found {len(items) if isinstance(items, list) else type(items)}")
        return errors

    expected_ids = [f"{i:02d}" for i in range(1, 11)]
    seen_ids = []

    for item in items:
        tid = item.get("id")
        seen_ids.append(tid)
        for field in ("title", "song", "artist"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"Item {tid}: missing or empty '{field}'")
        for mode_field in ("musicMode", "videoMode"):
            if item.get(mode_field) not in ALLOWED_MODES:
                errors.append(f"Item {tid}: invalid {mode_field}={item.get(mode_field)!r}")
        if not isinstance(item.get("enabled"), bool):
            errors.append(f"Item {tid}: 'enabled' must be boolean")

        for url_field in ("musicUrl", "videoUrl"):
            val = item.get(url_field)
            if val is not None:
                if not isinstance(val, str):
                    errors.append(f"Item {tid}: {url_field} must be null or HTTPS string")
                else:
                    parsed = urlparse(val.strip())
                    if parsed.scheme != "https" or not parsed.netloc:
                        errors.append(f"Item {tid}: {url_field} must be a valid HTTPS URL, got {val!r}")

        videos = item.get("videos")
        if videos is not None:
            if not isinstance(videos, list):
                errors.append(f"Item {tid}: 'videos' must be a list when provided")
            else:
                for v_idx, clip in enumerate(videos, start=1):
                    if not isinstance(clip, dict):
                        errors.append(f"Item {tid}: videos[{v_idx}] must be an object")
                        continue
                    c_mode = clip.get("mode", "redirect")
                    if c_mode not in ALLOWED_MODES:
                        errors.append(f"Item {tid}: videos[{v_idx}] invalid mode={c_mode!r}")
                    c_url = clip.get("url")
                    if c_url is not None:
                        if not isinstance(c_url, str):
                            errors.append(f"Item {tid}: videos[{v_idx}].url must be null or HTTPS string")
                        else:
                            parsed = urlparse(c_url.strip())
                            if parsed.scheme != "https" or not parsed.netloc:
                                errors.append(f"Item {tid}: videos[{v_idx}].url must be a valid HTTPS URL, got {c_url!r}")

        for entry_type in ("music", "video"):
            page_path = ROOT / entry_type / str(tid) / "index.html"
            if not page_path.exists():
                errors.append(f"Missing static entry page: {entry_type}/{tid}/index.html")
            else:
                content = page_path.read_text(encoding="utf-8")
                if f'data-id="{tid}"' not in content or f'data-type="{entry_type}"' not in content:
                    errors.append(f"Entry page {entry_type}/{tid}/index.html missing matching data attributes")
                if 'name="robots" content="noindex' not in content:
                    errors.append(f"Entry page {entry_type}/{tid}/index.html missing noindex meta")
                if "github.io" in content:
                    errors.append(f"Entry page {entry_type}/{tid}/index.html hardcodes github.io")

    if seen_ids != expected_ids:
        errors.append(f"Item IDs must be 01..10 in order, got {seen_ids}")

    # Check runtime assets for hardcoded github.io or leaked tokens
    for rel in ("index.html", "assets/style.css", "assets/player.js", "links.json"):
        p = ROOT / rel
        if p.exists():
            txt = p.read_text(encoding="utf-8")
            if "github.io" in txt:
                errors.append(f"Runtime file {rel} must not hardcode github.io")
            if TOKEN_PATTERN.search(txt):
                errors.append(f"Potential secret token detected in {rel}")

    return errors


def main() -> None:
    errors = validate()
    if errors:
        print("[validate] FAILED:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    print("[validate] OK: links.json, 20 static entry pages, HTTPS rules, and hygiene checks passed.")


if __name__ == "__main__":
    main()
