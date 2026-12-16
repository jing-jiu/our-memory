#!/usr/bin/env python3
"""Generate V4 physical-card-inspired static index.html and all 20 music/video entry pages from links.json."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKS_PATH = ROOT / "links.json"

CORNER_TL_SVG = """<svg class="corner-tear corner-tear-tl" viewBox="0 0 140 140" aria-hidden="true">
  <defs>
    <linearGradient id="wineTL" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#6B1024"/>
      <stop offset="100%" stop-color="#9A1F38"/>
    </linearGradient>
  </defs>
  <path d="M0,0 L122,0 L114,9 L104,13 L95,24 L83,31 L74,43 L62,52 L53,66 L41,75 L33,89 L20,100 L12,115 L0,124 Z" fill="url(#wineTL)"/>
  <path d="M122,0 L114,9 L104,13 L95,24 L83,31 L74,43 L62,52 L53,66 L41,75 L33,89 L20,100 L12,115 L0,124" fill="none" stroke="#FFF9F5" stroke-width="3.2" stroke-linejoin="round"/>
</svg>"""

CORNER_BR_SVG = """<svg class="corner-tear corner-tear-br" viewBox="0 0 150 150" aria-hidden="true">
  <defs>
    <linearGradient id="wineBR" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#9A1F38"/>
      <stop offset="100%" stop-color="#640E21"/>
    </linearGradient>
  </defs>
  <path d="M150,150 L24,150 L36,139 L48,133 L58,121 L72,113 L82,100 L96,91 L107,77 L121,67 L131,52 L143,41 L150,28 Z" fill="url(#wineBR)"/>
  <path d="M24,150 L36,139 L48,133 L58,121 L72,113 L82,100 L96,91 L107,77 L121,67 L131,52 L143,41 L150,28" fill="none" stroke="#FFF9F5" stroke-width="3.2" stroke-linejoin="round"/>
</svg>"""

PAPERCLIP_SVG = """<svg class="paperclip-svg" viewBox="0 0 28 54" aria-hidden="true">
  <path d="M10,16 L10,38 C10,44 18,44 18,38 L18,12 C18,5 6,5 6,12 L6,40 C6,49 22,49 22,40 L22,18" fill="none" stroke="#C89B54" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M10,16 L10,38 C10,44 18,44 18,38 L18,12" fill="none" stroke="#F0D39A" stroke-width="0.9" stroke-linecap="round"/>
</svg>"""

BURGUNDY_VINYL_SVG = """<svg id="vinyl-svg" class="vinyl-svg" viewBox="0 0 180 180" aria-hidden="true">
  <defs>
    <radialGradient id="vinylGrad" cx="38%" cy="32%" r="68%">
      <stop offset="0%" stop-color="#B02C48"/>
      <stop offset="42%" stop-color="#7B1328"/>
      <stop offset="82%" stop-color="#530B1A"/>
      <stop offset="100%" stop-color="#3E0713"/>
    </radialGradient>
  </defs>
  <circle cx="90" cy="90" r="85" fill="url(#vinylGrad)"/>
  <circle cx="90" cy="90" r="76" fill="none" stroke="rgba(255,225,230,0.16)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="68" fill="none" stroke="rgba(255,225,230,0.12)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="60" fill="none" stroke="rgba(255,225,230,0.15)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="52" fill="none" stroke="rgba(255,225,230,0.10)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="44" fill="none" stroke="rgba(255,225,230,0.14)" stroke-width="0.8"/>
  <path d="M 32 52 A 69 69 0 0 1 74 23" fill="none" stroke="rgba(255,235,238,0.28)" stroke-width="2.2" stroke-linecap="round"/>
  <path d="M 148 128 A 69 69 0 0 1 106 157" fill="none" stroke="rgba(255,235,238,0.20)" stroke-width="1.8" stroke-linecap="round"/>
  <circle cx="90" cy="90" r="24" fill="#FBECE6" stroke="#D99AA5" stroke-width="1.4"/>
  <circle cx="90" cy="90" r="4.5" fill="#5F0F21"/>
</svg>"""

WAVEFORM_SVG = """<svg class="waveform-svg" viewBox="0 0 160 20" aria-hidden="true">
  <line x1="6" y1="10" x2="48" y2="10" stroke="#84182F" stroke-width="1" opacity="0.5"/>
  <line x1="112" y1="10" x2="154" y2="10" stroke="#84182F" stroke-width="1" opacity="0.5"/>
  <rect x="54" y="7" width="2" height="6" rx="1" fill="#84182F"/>
  <rect x="60" y="5" width="2" height="10" rx="1" fill="#84182F"/>
  <rect x="66" y="8" width="2" height="4" rx="1" fill="#84182F"/>
  <rect x="72" y="3" width="2.2" height="14" rx="1" fill="#84182F"/>
  <rect x="79" y="1" width="2.4" height="18" rx="1.2" fill="#84182F"/>
  <rect x="86" y="4" width="2.2" height="12" rx="1" fill="#84182F"/>
  <rect x="92" y="7" width="2" height="6" rx="1" fill="#84182F"/>
  <rect x="98" y="5" width="2" height="10" rx="1" fill="#84182F"/>
  <rect x="104" y="8" width="2" height="4" rx="1" fill="#84182F"/>
</svg>"""


def make_wax_seal_svg(entry_type: str, track_id: str) -> str:
    if entry_type == "music":
        line1, line2 = "NFC", "音乐记忆" if track_id != "10" else "生日祝福"
        icon = """<path d="M36 28 A8 8 0 0 1 36 40" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
    <path d="M41 25 A12 12 0 0 1 41 43" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
    <path d="M46 22 A16 16 0 0 1 46 46" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>"""
    else:
        line1 = "STORY" if track_id == "10" else "VIDEO"
        line2 = "生日故事书" if track_id == "10" else "影像记忆"
        icon = """<polygon points="39,26 51,33 39,40" fill="#FFF4F0"/>"""

    return f"""<svg class="wax-seal-svg" viewBox="0 0 90 96" aria-hidden="true">
  <defs>
    <radialGradient id="waxGrad" cx="34%" cy="28%" r="70%">
      <stop offset="0%" stop-color="#C94B63"/>
      <stop offset="46%" stop-color="#961D36"/>
      <stop offset="86%" stop-color="#6B1023"/>
      <stop offset="100%" stop-color="#510918"/>
    </radialGradient>
  </defs>
  <!-- Little ribbon tails peeking under the wax seal -->
  <polygon points="56,64 72,88 62,86 58,93 48,70" fill="#DF9FA9"/>
  <polygon points="62,58 84,78 75,78 73,86 55,66" fill="#9E253E"/>
  <!-- Organic scalloped wax body -->
  <path d="M45,6 C53,5 60,10 67,13 C74,17 81,24 82,32 C84,40 82,48 80,55 C77,63 72,71 64,75 C57,79 49,81 41,80 C33,79 25,77 19,71 C13,65 8,57 7,48 C6,40 8,31 12,24 C16,17 23,12 31,9 C36,7 40,6 45,6 Z" fill="url(#waxGrad)"/>
  <circle cx="45" cy="43" r="27" fill="none" stroke="rgba(255,236,232,0.34)" stroke-width="1.3"/>
  <g>{icon}</g>
  <text x="45" y="55" text-anchor="middle" fill="#FFF4F0" font-size="8.2" font-weight="700" letter-spacing="1.2" font-family="Georgia, serif">{line1}</text>
  <text x="45" y="65" text-anchor="middle" fill="#FFE6E0" font-size="7.4" letter-spacing="0.6" font-family="sans-serif">{line2}</text>
</svg>"""


def render_entry_html(item: dict, entry_type: str, collection_title: str) -> str:
    track_id = html.escape(item["id"])
    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    is_music = entry_type == "music"
    if is_music:
        ticket_label = "这段记忆的 BGM" if track_id != "10" else "25岁专属语音祝福"
        kicker = "轻轻一贴，把这首歌放给你听"
        page_label = "音乐"
        alt_href = f"../../video/{track_id}/"
        alt_text = "去翻开生日故事书" if track_id == "10" else "切换至影像入口"
        fallback_note = "当一切准备就绪，轻轻一扫就会为你响起。"
        badge_icon = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none"><path d="M9 18V5l12-2v13" stroke="#FFF9F5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" fill="#FFF9F5"/><circle cx="18" cy="16" r="3" fill="#FFF9F5"/></svg>'
    else:
        ticket_label = "我们的生日故事书" if track_id == "10" else "这段记忆的珍藏影像"
        kicker = "25岁的小宝，生日快乐！" if track_id == "10" else "扫码打开，重温那一刻的画面"
        page_label = "生日故事书" if track_id == "10" else "影像"
        alt_href = f"../../music/{track_id}/"
        alt_text = "切换至声音入口"
        fallback_note = (
            "25岁专属交互式生日故事书正在装订中。"
            if track_id == "10"
            else "当一切准备就绪，轻轻一扫就会为你响起。"
        )
        badge_icon = '<svg width="13" height="13" viewBox="0 0 24 24" fill="#FFF9F5"><polygon points="6,4 20,12 6,20"/></svg>'

    wax_seal = make_wax_seal_svg(entry_type, track_id)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>TRACK {track_id} · {title} | {col_title}</title>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body data-id="{track_id}" data-type="{entry_type}">
  {CORNER_TL_SVG}
  {CORNER_BR_SVG}

  <main class="page-shell">
    <div class="brand-bar">OUR MUSIC MEMORY</div>

    <article class="card-canvas" aria-label="收藏卡 TRACK {track_id}">
      <div class="collage-top">
        <div class="washi-tag">
          {PAPERCLIP_SVG}
          <span>TRACK {track_id}</span>
        </div>
        <div class="wax-seal">
          {wax_seal}
        </div>
      </div>

      <header class="hero-block">
        <p class="hero-kicker">{kicker}</p>
        <h1 id="card-title" class="card-title">{title}</h1>
        <div class="hero-hearts" aria-hidden="true">♡ · {page_label} · ♡</div>
      </header>

      <section class="ticket-stage">
        <div class="vinyl-peek">
          {BURGUNDY_VINYL_SVG}
        </div>

        <div class="ticket-stub">
          <div class="ticket-head">
            <span class="bgm-badge" aria-hidden="true">{badge_icon}</span>
            <span class="ticket-label">{ticket_label}</span>
          </div>

          <div class="ticket-rule" aria-hidden="true"><i></i><span></span><i></i></div>

          <p id="card-song" class="card-song">《{song}》</p>
          <p id="card-artist" class="card-artist">{artist}</p>

          <div class="transport-bar" aria-hidden="true">
            <div class="progress-track"><span class="progress-dot"></span></div>
            <div class="transport-icons">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><rect x="4" y="5" width="2.5" height="14"/><polygon points="19,5 8,12 19,19"/></svg>
              <span class="transport-play-circle">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="#FFF9F5"><polygon points="7,4 20,12 7,20"/></svg>
              </span>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polygon points="5,5 16,12 5,19"/><rect x="17.5" y="5" width="2.5" height="14"/></svg>
            </div>
          </div>

          <section id="state-panel" class="state-panel" aria-live="polite">
            <p class="status-lead">这段回忆正在准备中。</p>
            <p class="status-note">{fallback_note}</p>
          </section>
        </div>
      </section>

      <footer class="card-footer">
        <p class="footer-tagline">{col_title}</p>
        {WAVEFORM_SVG}
        <nav class="footer-nav">
          <a href="../../">全部 10 首目录</a>
          <span>·</span>
          <a href="{alt_href}">{alt_text}</a>
        </nav>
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
        special_cls = " is-special" if tid == "10" else ""
        rows.append(
            f"""      <li class="track-row">
        <span class="track-badge">TRACK {tid}</span>
        <div>
          <p class="track-info-title">{title}</p>
          <p class="track-info-song">《{song}》 · {artist}</p>
        </div>
        <div class="track-links">
          <a class="entry-chip" href="./music/{tid}/">音乐</a>
          <a class="entry-chip{special_cls}" href="./video/{tid}/">{video_chip}</a>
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
  <title>{col_title} · 私人音乐收藏目录</title>
  <link rel="stylesheet" href="./assets/style.css">
</head>
<body>
  {CORNER_TL_SVG}
  {CORNER_BR_SVG}

  <main class="archive-shell">
    <div class="brand-bar">OUR MUSIC MEMORY</div>

    <header class="archive-header">
      <h1 class="archive-title">{col_title}</h1>
      <p class="archive-sub">{col_sub}</p>
      {WAVEFORM_SVG}
    </header>

    <ol class="track-list">
{rows_html}
    </ol>

    <p class="archive-footnote">10 张实体收藏卡 · 20 个永久访问入口 · 亲亲宝贝 25 岁快乐 ♡</p>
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

    print(f"[build] Generated V4-styled index.html and {count} static entry pages.")


if __name__ == "__main__":
    main()
