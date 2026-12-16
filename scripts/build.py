#!/usr/bin/env python3
"""Generate 1:1 V4 audio cards (music/01..10), creative 8mm cinema video pages (video/01..09),
and gilded burgundy-linen storybook page (video/10), plus index.html."""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINKS_PATH = ROOT / "links.json"

PAPERCLIP_SVG = """<svg class="paperclip-svg" viewBox="0 0 28 54" aria-hidden="true">
  <path d="M10,16 L10,38 C10,44 18,44 18,38 L18,12 C18,5 6,5 6,12 L6,40 C6,49 22,49 22,40 L22,18" fill="none" stroke="#C89B54" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M10,16 L10,38 C10,44 18,44 18,38 L18,12" fill="none" stroke="#F0D39A" stroke-width="0.9" stroke-linecap="round"/>
</svg>"""

HEARTS_SVG = """<svg class="letter-hearts" viewBox="0 0 56 44" aria-hidden="true">
  <path d="M18,22 C13,15 6,17 7,24 C8,31 18,38 18,38 C18,38 28,30 28,23 C28,17 22,15 18,22 Z" fill="none" stroke="#8E1A32" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M40,14 C37,9 32,11 33,16 C34,20 40,25 40,25 C40,25 46,20 46,15 C46,11 42,10 40,14 Z" fill="none" stroke="#A82843" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

BURGUNDY_VINYL_SVG = """<svg id="vinyl-svg" class="vinyl-svg" viewBox="0 0 180 180" aria-hidden="true">
  <defs>
    <radialGradient id="vinylGrad" cx="38%" cy="32%" r="68%">
      <stop offset="0%" stop-color="#B62F4C"/>
      <stop offset="42%" stop-color="#7B1328"/>
      <stop offset="82%" stop-color="#530B1A"/>
      <stop offset="100%" stop-color="#3E0713"/>
    </radialGradient>
  </defs>
  <circle cx="90" cy="90" r="85" fill="url(#vinylGrad)"/>
  <circle cx="90" cy="90" r="76" fill="none" stroke="rgba(255,225,230,0.18)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="68" fill="none" stroke="rgba(255,225,230,0.13)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="60" fill="none" stroke="rgba(255,225,230,0.16)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="52" fill="none" stroke="rgba(255,225,230,0.11)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="44" fill="none" stroke="rgba(255,225,230,0.15)" stroke-width="0.8"/>
  <path d="M 32 52 A 69 69 0 0 1 74 23" fill="none" stroke="rgba(255,235,238,0.3)" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M 148 128 A 69 69 0 0 1 106 157" fill="none" stroke="rgba(255,235,238,0.22)" stroke-width="1.8" stroke-linecap="round"/>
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

LEADER_RING_SVG = """<svg class="leader-ring" viewBox="0 0 80 80" aria-hidden="true">
  <circle cx="40" cy="40" r="34" fill="none" stroke="rgba(243,217,160,0.5)" stroke-width="1.2"/>
  <circle cx="40" cy="40" r="24" fill="none" stroke="rgba(243,217,160,0.32)" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="40" y1="4" x2="40" y2="76" stroke="rgba(243,217,160,0.28)" stroke-width="0.9"/>
  <line x1="4" y1="40" x2="76" y2="40" stroke="rgba(243,217,160,0.28)" stroke-width="0.9"/>
  <line class="leader-sweep" x1="40" y1="40" x2="40" y2="8" stroke="#F3D9A0" stroke-width="1.6" stroke-linecap="round"/>
  <polygon points="36,33 48,40 36,47" fill="#F3D9A0"/>
</svg>"""


def make_nfc_wax_seal(track_id: str) -> str:
    sub = "生日祝福" if track_id == "10" else "音乐记忆"
    return f"""<svg class="wax-seal-svg" viewBox="0 0 92 98" aria-hidden="true">
  <defs>
    <radialGradient id="waxGrad" cx="34%" cy="28%" r="70%">
      <stop offset="0%" stop-color="#D2526B"/>
      <stop offset="46%" stop-color="#961D36"/>
      <stop offset="86%" stop-color="#6B1023"/>
      <stop offset="100%" stop-color="#4F0817"/>
    </radialGradient>
  </defs>
  <polygon points="56,64 74,92 63,89 59,96 48,70" fill="#EBB9BF"/>
  <polygon points="62,58 86,80 76,80 74,89 55,66" fill="#9E253E"/>
  <path d="M46,6 C54,5 61,10 68,13 C75,17 82,24 83,32 C85,40 83,48 81,55 C78,63 73,71 65,75 C58,79 50,81 42,80 C34,79 26,77 20,71 C14,65 9,57 8,48 C7,40 9,31 13,24 C17,17 24,12 32,9 C37,7 41,6 46,6 Z" fill="url(#waxGrad)"/>
  <circle cx="46" cy="43" r="28" fill="none" stroke="rgba(255,236,232,0.38)" stroke-width="1.4"/>
  <path d="M37 26 A8 8 0 0 1 37 38" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <path d="M42 23 A12 12 0 0 1 42 41" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <path d="M47 20 A16 16 0 0 1 47 44" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <text x="46" y="55" text-anchor="middle" fill="#FFF4F0" font-size="9" font-weight="700" letter-spacing="1.4" font-family="Georgia, serif">NFC</text>
  <text x="46" y="66" text-anchor="middle" fill="#FFE6E0" font-size="8" letter-spacing="0.8" font-family="sans-serif">{sub}</text>
</svg>"""


def render_audio_html(item: dict, collection_title: str) -> str:
    tid = html.escape(item["id"])
    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    letter_note = (
        "愿你健康、开心、被爱包围，也愿我们一直这样，一起生活、一起旅行、一起变老 ♡"
        if tid == "10"
        else f"把这首《{song}》和这一刻的心动，一起封存进我们的专属音乐收藏卡里 ♡"
    )
    alt_text = "去翻开生日故事书" if tid == "10" else "去私人放映厅看影像"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>TRACK {tid} · {title} | {col_title}</title>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body class="theme-audio" data-id="{tid}" data-type="music">
  <main class="audio-card-frame" aria-label="音乐收藏卡 TRACK {tid}">
    <div class="brand-bar">OUR MUSIC MEMORY</div>

    <div class="audio-top-row">
      <div class="washi-tag">
        {PAPERCLIP_SVG}
        <span>TRACK {tid}</span>
      </div>
      <div class="wax-seal-wrap">
        {make_nfc_wax_seal(tid)}
      </div>
    </div>

    <section class="audio-letter-zone">
      {HEARTS_SVG}
      <div class="letter-title-wrap">
        <h1 id="card-title" class="audio-card-title">{title}</h1>
      </div>
      <p class="audio-letter-copy">{letter_note}</p>
      <div class="mini-polaroid" aria-hidden="true">
        <div class="mini-polaroid-art"></div>
        <span class="mini-polaroid-heart">♡</span>
      </div>
    </section>

    <section class="ticket-stage">
      <div class="vinyl-peek">
        {BURGUNDY_VINYL_SVG}
      </div>

      <div id="ticket-stub" class="ticket-stub">
        <div class="ticket-grid">
          <div class="ticket-left">
            <div class="ticket-head">
              <span class="bgm-badge" aria-hidden="true">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M9 18V5l12-2v13" stroke="#FFF9F5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" fill="#FFF9F5"/><circle cx="18" cy="16" r="3" fill="#FFF9F5"/></svg>
              </span>
              <span class="ticket-label">这段记忆的 BGM</span>
            </div>
            <div class="ticket-rule" aria-hidden="true"><i></i><span></span><i></i></div>
            <p id="card-song" class="card-song">《{song}》</p>
            <p id="card-artist" class="card-artist">{artist}</p>
            <div class="transport-bar" aria-hidden="true">
              <div class="progress-track"><span class="progress-dot"></span></div>
              <div class="transport-icons">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><rect x="4" y="5" width="2.5" height="14"/><polygon points="19,5 8,12 19,19"/></svg>
                <span class="transport-play-circle">
                  <svg width="11" height="11" viewBox="0 0 24 24" fill="#FFF9F5"><polygon points="7,4 20,12 7,20"/></svg>
                </span>
                <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polygon points="5,5 16,12 5,19"/><rect x="17.5" y="5" width="2.5" height="14"/></svg>
              </div>
            </div>
          </div>

          <div class="ticket-right">
            <div id="state-panel" class="stamp-status-box" aria-live="polite">
              <p class="status-lead">这段回忆正在准备中。</p>
              <p class="status-note">准备好后，轻轻一扫即刻响起。</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <footer class="audio-bottom-spacer">
      <nav class="audio-footer-pill">
        <a href="../../">全部目录</a>
        <span>·</span>
        <a href="../../video/{tid}/">{alt_text}</a>
      </nav>
    </footer>
  </main>
  <script src="../../assets/player.js" defer></script>
</body>
</html>
"""


def render_video_cinema_html(item: dict, collection_title: str) -> str:
    tid = html.escape(item["id"])
    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>REEL {tid} · {title} | 私人微影院</title>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body class="theme-video" data-id="{tid}" data-type="video">
  <main class="cinema-shell" aria-label="私人放映厅 REEL {tid}">
    <header class="cinema-header">
      <div class="cinema-reel-code">
        <span class="rec-dot" aria-hidden="true"></span>
        <span>REEL {tid} · 8MM PRIVATE CINEMA</span>
      </div>
      <h1 id="card-title" class="cinema-title">{title}</h1>
      <p class="cinema-subtitle">OUR MUSIC MEMORY · 双人专属放映厅</p>
    </header>

    <section class="projector-screen" aria-hidden="true">
      {LEADER_RING_SVG}
      <p class="screen-caption">FILM LEADER · 24FPS · REEL {tid}</p>
    </section>

    <article class="cinema-stub">
      <div class="cinema-stub-top">
        <span>ADMIT TWO · 仅限你与我</span>
        <span>SEAT 05 · 20</span>
      </div>

      <p class="cinema-stub-bgm">
        配乐：<strong id="card-song">《{song}》</strong> · <span id="card-artist">{artist}</span>
      </p>

      <section id="state-panel" class="stamp-status-box" aria-live="polite">
        <p class="status-lead">这段回忆正在准备中。</p>
        <p class="status-note">胶片正在暗房显影中，敬请期待开映。</p>
      </section>
    </article>

    <footer class="cinema-footer">
      <a href="../../">全部 10 卷目录</a>
      <span>·</span>
      <a href="../../music/{tid}/">返回音乐收藏卡</a>
    </footer>
  </main>
  <script src="../../assets/player.js" defer></script>
</body>
</html>
"""


def render_storybook_html(item: dict, collection_title: str) -> str:
    tid = html.escape(item["id"])
    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>CHAPTER {tid} · 25岁生日故事书 | {col_title}</title>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body class="theme-storybook" data-id="{tid}" data-type="video">
  <main class="book-shell">
    <article class="book-cover" aria-label="25岁生日故事书扉页">
      <div class="book-ribbon" aria-hidden="true"></div>
      <p class="book-kicker">CHAPTER 10 · 25TH BIRTHDAY EDITION</p>
      <h1 id="card-title" class="book-title">{title}</h1>
      <p class="book-sub">
        <span id="card-song">《{song}》</span> · <span id="card-artist">{artist}</span>
      </p>

      <section id="state-panel" class="book-exlibris" aria-live="polite">
        <p class="status-lead">这段回忆正在准备中。</p>
        <p class="status-note">25岁专属交互式生日故事书正在装订中。</p>
      </section>
    </article>

    <footer class="cinema-footer">
      <a href="../../">全部目录</a>
      <span>·</span>
      <a href="../../music/{tid}/">去听老公的专属生日祝福</a>
    </footer>
  </main>
  <script src="../../assets/player.js" defer></script>
</body>
</html>
"""


def render_home_html(data: dict) -> str:
    col = data.get("collection", {})
    col_title = html.escape(col.get("title", "把回忆放给你听"))
    col_sub = html.escape(col.get("subtitle", "25th Birthday Private Vinyl & Cinema Archive"))
    rows = []
    for item in data["items"]:
        tid = html.escape(item["id"])
        title = html.escape(item["title"])
        song = html.escape(item["song"])
        artist = html.escape(item["artist"])
        video_chip = "✦ 故事书" if tid == "10" else "▶ 放映厅"
        video_cls = " is-book" if tid == "10" else " is-cinema"
        rows.append(
            f"""      <li class="track-row">
        <span class="track-badge">TRACK {tid}</span>
        <div>
          <p class="track-info-title">{title}</p>
          <p class="track-info-song">《{song}》 · {artist}</p>
        </div>
        <div class="track-links">
          <a class="entry-chip" href="./music/{tid}/">♫ 音乐卡</a>
          <a class="entry-chip{video_cls}" href="./video/{tid}/">{video_chip}</a>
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
  <title>{col_title} · 私人音乐与影院收藏目录</title>
  <link rel="stylesheet" href="./assets/style.css">
</head>
<body class="theme-archive">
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

    <p class="archive-footnote">10 张实体收藏卡 · ♫ 音乐卡（1:1 实体复刻）· ▶ 私人 8mm 放映厅 · ✦ 25 岁故事书</p>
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
        music_dir = ROOT / "music" / tid
        music_dir.mkdir(parents=True, exist_ok=True)
        (music_dir / "index.html").write_text(render_audio_html(item, col_title), encoding="utf-8")
        count += 1

        video_dir = ROOT / "video" / tid
        video_dir.mkdir(parents=True, exist_ok=True)
        video_html = (
            render_storybook_html(item, col_title)
            if tid == "10"
            else render_video_cinema_html(item, col_title)
        )
        (video_dir / "index.html").write_text(video_html, encoding="utf-8")
        count += 1

    print(f"[build] Generated 1:1 V4 audio cards, 8mm cinema video pages, and Track 10 storybook ({count} entries).")


if __name__ == "__main__":
    main()
