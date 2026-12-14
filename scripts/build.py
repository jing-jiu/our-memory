#!/usr/bin/env python3
"""Generate static root index.html and all 20 music/video entry index.html pages from links.json."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKS_PATH = ROOT / "links.json"

VINYL_SVG = """<svg id="vinyl-svg" class="vinyl-svg" viewBox="0 0 180 180" aria-hidden="true">
  <circle cx="90" cy="90" r="84" fill="#1F1A1B" stroke="#8E1F36" stroke-width="1"/>
  <circle cx="90" cy="90" r="74" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="0.75"/>
  <circle cx="90" cy="90" r="65" fill="none" stroke="rgba(255,255,255,0.09)" stroke-width="0.75"/>
  <circle cx="90" cy="90" r="56" fill="none" stroke="rgba(255,255,255,0.11)" stroke-width="0.75"/>
  <circle cx="90" cy="90" r="47" fill="none" stroke="rgba(255,255,255,0.08)" stroke-width="0.75"/>
  <path d="M 38 44 A 68 68 0 0 1 78 24" fill="none" stroke="rgba(235,211,216,0.22)" stroke-width="1.2" stroke-linecap="round"/>
  <path d="M 142 136 A 68 68 0 0 1 102 156" fill="none" stroke="rgba(235,211,216,0.18)" stroke-width="1.2" stroke-linecap="round"/>
  <circle cx="90" cy="90" r="31" fill="#FAF8F5" stroke="#EBD3D8" stroke-width="1.5"/>
  <circle cx="90" cy="90" r="24" fill="none" stroke="#8E1F36" stroke-width="0.75" stroke-dasharray="2 3"/>
  <text x="90" y="84" text-anchor="middle" fill="#8E1F36" font-size="7.5" letter-spacing="1.6" font-family="Georgia, serif">SIDE {side}</text>
  <text x="90" y="102" text-anchor="middle" fill="#221D1E" font-size="9" letter-spacing="1.2" font-family="Georgia, serif">NO.{track_id}</text>
  <circle cx="90" cy="90" r="3.4" fill="#8E1F36"/>
</svg>"""

FLOURISH_SVG = """<svg class="hand-flourish" viewBox="0 0 120 14" aria-hidden="true">
  <path d="M 4 7 Q 32 1, 60 7 T 116 7" fill="none" stroke="#EBD3D8" stroke-width="1.2" stroke-linecap="round"/>
  <circle cx="60" cy="7" r="2.2" fill="#8E1F36"/>
</svg>"""


def render_entry_html(item: dict, entry_type: str, collection_title: str) -> str:
    track_id = html.escape(item["id"])
    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    is_music = entry_type == "music"
    side = "A" if is_music else "B"
    if is_music:
        channel_label = "NFC · 音乐入口"
        page_label = "音乐"
        alt_href = f"../../video/{track_id}/"
        alt_text = "切换至故事书" if track_id == "10" else "切换至影像入口"
        fallback_note = "当一切准备就绪，轻轻一扫就会为你响起。"
    else:
        channel_label = "QR · 生日故事书" if track_id == "10" else "QR · 影像入口"
        page_label = "生日故事书" if track_id == "10" else "影像"
        alt_href = f"../../music/{track_id}/"
        alt_text = "切换至声音入口"
        fallback_note = (
            "25岁专属交互式生日故事书正在装订中。"
            if track_id == "10"
            else "当一切准备就绪，轻轻一扫就会为你响起。"
        )

    vinyl = VINYL_SVG.format(side=side, track_id=track_id)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>No.{track_id} {title} · {page_label} | {col_title}</title>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body data-id="{track_id}" data-type="{entry_type}">
  <main class="page-shell">
    <article class="collector-sheet" aria-label="收藏卡 {track_id}">
      <header class="sheet-meta">
        <span class="track-no">COLLECTION NO.{track_id} / 10</span>
        <span class="channel-tag">{channel_label}</span>
      </header>

      <div class="vinyl-stage">
        {vinyl}
      </div>

      {FLOURISH_SVG}

      <h1 id="card-title" class="card-title">{title}</h1>
      <p id="card-song" class="card-song">{song}<span class="sep">·</span>{artist}</p>

      <section id="state-panel" class="state-panel" aria-live="polite">
        <p class="status-lead">这段回忆正在准备中。</p>
        <p class="status-note">{fallback_note}</p>
      </section>

      <footer class="sheet-footer">
        <span>{col_title}</span>
        <a href="{alt_href}">{alt_text}</a>
      </footer>
    </article>
  </main>
  <script src="../../assets/player.js" defer></script>
</body>
</html>
"""


def render_home_html(data: dict) -> str:
    col = data.get("collection", {})
    col_title = html.escape(col.get("title", "把回忆放给你听"))
    col_sub = html.escape(col.get("subtitle", "25th Birthday Private Vinyl & Memory Archive"))
    rows = []
    for item in data["items"]:
        tid = html.escape(item["id"])
        title = html.escape(item["title"])
        song = html.escape(item["song"])
        artist = html.escape(item["artist"])
        video_chip = "故事书" if tid == "10" else "影像"
        rows.append(
            f"""      <li class="track-row">
        <span class="track-index">NO.{tid}</span>
        <div>
          <p class="track-info-title">{title}</p>
          <p class="track-info-song">{song} · {artist}</p>
        </div>
        <div class="track-links">
          <a class="entry-chip" href="./music/{tid}/">音乐</a>
          <a class="entry-chip" href="./video/{tid}/">{video_chip}</a>
        </div>
      </li>"""
        )
    rows_html = "\n".join(rows)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="./">
  <title>{col_title} · 私人唱片收藏目录</title>
  <link rel="stylesheet" href="./assets/style.css">
</head>
<body>
  <main class="archive-shell">
    <header class="archive-header">
      <p class="archive-kicker">PRIVATE EDITION · 25TH BIRTHDAY</p>
      <h1 class="archive-title">{col_title}</h1>
      <p class="archive-sub">{col_sub}</p>
    </header>

    <ol class="track-list">
{rows_html}
    </ol>

    <p class="archive-footnote">10 张实体收藏卡 · 20 个永久访问入口 · 持续珍藏</p>
  </main>
</body>
</html>
"""


def main() -> None:
    data = json.loads(LINKS_PATH.read_text(encoding="utf-8"))
    col_title = data.get("collection", {}).get("title", "把回忆放给你听")

    (ROOT / "index.html").write_text(render_home_html(data), encoding="utf-8")

    count = 0
    for item in data["items"]:
        tid = item["id"]
        for entry_type in ("music", "video"):
            target_dir = ROOT / entry_type / tid
            target_dir.mkdir(parents=True, exist_ok=True)
            (target_dir / "index.html").write_text(
                render_entry_html(item, entry_type, col_title),
                encoding="utf-8",
            )
            count += 1

    print(f"[build] Generated index.html and {count} static entry pages.")


if __name__ == "__main__":
    main()
