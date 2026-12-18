#!/usr/bin/env python3
"""Generate 1:1 V4 audio cards (music/01..10) and 1:1 vintage-paper video pages
(video/01..10) with self-hosted slender handwritten artistic typography, plus index.html."""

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

BLACK_VINYL_SVG = """<svg id="vinyl-svg" class="v-black-vinyl-svg" viewBox="0 0 180 180" aria-hidden="true">
  <defs>
    <radialGradient id="blackVinylGrad" cx="34%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#4A4441"/>
      <stop offset="32%" stop-color="#25211F"/>
      <stop offset="76%" stop-color="#141110"/>
      <stop offset="100%" stop-color="#0C0A09"/>
    </radialGradient>
  </defs>
  <circle cx="90" cy="90" r="85" fill="url(#blackVinylGrad)"/>
  <circle cx="90" cy="90" r="79" fill="none" stroke="rgba(255,240,230,0.11)" stroke-width="0.9"/>
  <circle cx="90" cy="90" r="71" fill="none" stroke="rgba(255,240,230,0.08)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="63" fill="none" stroke="rgba(255,240,230,0.11)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="55" fill="none" stroke="rgba(255,240,230,0.08)" stroke-width="0.8"/>
  <circle cx="90" cy="90" r="47" fill="none" stroke="rgba(255,240,230,0.11)" stroke-width="0.8"/>
  <path d="M 33 50 A 68 68 0 0 1 75 23" fill="none" stroke="rgba(255,246,238,0.26)" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M 148 128 A 68 68 0 0 1 106 157" fill="none" stroke="rgba(255,246,238,0.18)" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="90" cy="90" r="33" fill="#F2C6B7" stroke="#D9A08E" stroke-width="1.4"/>
  <path d="M90,82 C85,75 76,78 78,86 C80,93 90,101 90,101 C90,101 100,93 102,86 C104,78 95,75 90,82 Z" fill="none" stroke="#6E1E1D" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

BRAND_SWOOSH_SVG = """<svg class="v-brand-swoosh" viewBox="0 0 210 34" aria-hidden="true">
  <path d="M18,28 C66,18 122,12 162,14 C166,14 166,19 162,21 C158,23 166,25 174,19" fill="none" stroke="#A63434" stroke-width="1.35" stroke-linecap="round"/>
  <path d="M182,11 C177,4 169,8 171,15 C173,21 182,27 182,27 C182,27 192,19 194,13 C196,7 187,4 182,11 Z" fill="none" stroke="#A63434" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

CURVE_UNDERLINE_SVG = """<svg class="v-curve-underline" viewBox="0 0 160 14" aria-hidden="true">
  <path d="M12,11 C54,3 108,2 148,7" fill="none" stroke="#B04842" stroke-width="1.25" stroke-linecap="round" opacity="0.78"/>
</svg>"""

BGM_HEART_FLOURISH_SVG = """<svg class="v-bgm-flourish" viewBox="0 0 92 48" aria-hidden="true">
  <path d="M6,43 C24,33 38,27 48,26 C53,26 52,31 46,33 C42,34 49,37 59,30 C68,24 78,20 89,19" fill="none" stroke="#A84A42" stroke-width="1.25" stroke-linecap="round"/>
  <path d="M67,13 C63,6 55,9 57,16 C59,22 67,27 67,27 C67,27 76,20 77,14 C78,8 71,6 67,13 Z" fill="none" stroke="#A84A42" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

LOCATION_PIN_SVG = """<svg class="v-pin-svg" viewBox="0 0 20 24" aria-hidden="true">
  <path d="M10,2 C5.8,2 2.5,5.3 2.5,9.4 C2.5,14.6 10,22 10,22 C10,22 17.5,14.6 17.5,9.4 C17.5,5.3 14.2,2 10,2 Z" fill="#8C5340"/>
  <circle cx="10" cy="9.2" r="2.7" fill="#F8EFE3"/>
</svg>"""

EASTER_EGG_SVG = """<svg class="v-egg-svg" viewBox="0 0 64 78" aria-hidden="true">
  <defs>
    <radialGradient id="eggShellGrad" cx="35%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#FFFDF9"/>
      <stop offset="52%" stop-color="#FCE4DE"/>
      <stop offset="100%" stop-color="#EBBAB3"/>
    </radialGradient>
  </defs>
  <path d="M53,12 L55,7 L57,12 L62,14 L57,16 L55,21 L53,16 L48,14 Z" fill="#D58A52" opacity="0.9"/>
  <circle cx="11" cy="20" r="2.2" fill="#C95968" opacity="0.75"/>
  <path d="M32,8 C19,8 9,27 9,46 C9,62 19,72 32,72 C45,72 55,62 55,46 C55,27 45,8 32,8 Z" fill="url(#eggShellGrad)" stroke="#9C313B" stroke-width="2"/>
  <path d="M12,35 Q18,29 24,35 T36,35 T48,35 T53,34" fill="none" stroke="#B63C4B" stroke-width="2" stroke-linecap="round"/>
  <path d="M10,51 Q21,57 32,51 T54,51" fill="none" stroke="#D59A6C" stroke-width="2" stroke-linecap="round"/>
  <path d="M32,41 C30,38 26,39 27,42.5 C28,45 32,48 32,48 C32,48 36,45 37,42.5 C38,39 34,38 32,41 Z" fill="#A52437"/>
  <circle cx="21" cy="24" r="2" fill="#D58A52"/>
  <circle cx="43" cy="24" r="2" fill="#D58A52"/>
  <circle cx="32" cy="19" r="2.2" fill="#B63C4B"/>
  <circle cx="22" cy="61" r="2" fill="#B63C4B" opacity="0.8"/>
  <circle cx="42" cy="61" r="2" fill="#B63C4B" opacity="0.8"/>
</svg>"""

FOOTER_HEART_SVG = """<svg class="v-footer-heart" viewBox="0 0 24 22" aria-hidden="true">
  <path d="M12,8 C9,3 3,5 4,10 C5,14 12,19 12,19 C12,19 19,14 20,10 C21,5 15,3 12,8 Z" fill="none" stroke="#852828" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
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


def make_wax_seal(kind: str, track_id: str) -> str:
    sub = "生日祝福" if track_id == "10" else "音乐记忆"
    inner = f"""<path d="M37 26 A8 8 0 0 1 37 38" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <path d="M42 23 A12 12 0 0 1 42 41" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <path d="M47 20 A16 16 0 0 1 47 44" fill="none" stroke="#FFF4F0" stroke-width="2" stroke-linecap="round"/>
  <text x="46" y="55" text-anchor="middle" fill="#FFF4F0" font-size="9" font-weight="700" letter-spacing="1.4" font-family="Georgia, serif">NFC</text>
  <text x="46" y="66" text-anchor="middle" fill="#FFE6E0" font-size="8" letter-spacing="0.8" font-family="sans-serif">{sub}</text>"""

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
  {inner}
</svg>"""


def render_audio_html(item: dict, collection_title: str) -> str:
    tid = html.escape(item["id"])
    idx = int(item["id"])
    prev_id = f"{10 if idx == 1 else idx - 1:02d}"
    next_id = f"{1 if idx == 10 else idx + 1:02d}"

    title = html.escape(item["title"])
    song = html.escape(item["song"])
    artist = html.escape(item["artist"])
    col_title = html.escape(collection_title)

    letter_note = (
        "愿你健康、开心、被爱包围，<br>也愿我们一直这样，一起生活、一起旅行、一起变老 ♡"
        if tid == "10"
        else f"把这首《{song}》和这一刻的心动，<br>一起封存进我们的专属音乐收藏卡里 ♡"
    )
    alt_text = "翻开生日故事书" if tid == "10" else "切换至视频页"

    return f"""<!DOCTYPE html>
<html lang="zh-CN" class="is-font-loading">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>TRACK {tid} · {title} | {col_title}</title>
  <link rel="preload" href="../../assets/hand-script.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body class="theme-audio" data-id="{tid}" data-type="music" data-prev="../{prev_id}/" data-next="../{next_id}/">
  <div id="font-loader" class="font-loader" role="status" aria-live="polite" aria-label="正在加载">
    <div class="font-loader-disc" aria-hidden="true"><span></span></div>
    <p class="font-loader-text">正在展开这份回忆…</p>
  </div>
  <main class="audio-card-frame" aria-label="音乐收藏卡 TRACK {tid}">
    <div class="brand-bar">OUR MUSIC MEMORY</div>

    <div class="card-top-row">
      <div class="washi-tag">
        {PAPERCLIP_SVG}
        <span>TRACK {tid}</span>
      </div>
      <div class="wax-seal-wrap">
        {make_wax_seal("music", tid)}
      </div>
    </div>

    <section class="audio-letter-zone">
      <div class="letter-title-wrap">
        {HEARTS_SVG}
        <h1 id="card-title" class="hand-art-title">{title}</h1>
      </div>
      <p class="audio-letter-copy">{letter_note}</p>
    </section>

    <section class="ticket-stage">
      <div class="vinyl-peek">
        {BURGUNDY_VINYL_SVG}
      </div>

      <div id="ticket-stub" class="ticket-stub">
        <div class="ticket-header-block">
          <div class="ticket-head">
            <span class="bgm-badge" aria-hidden="true">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none"><path d="M9 18V5l12-2v13" stroke="#FFF9F5" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" fill="#FFF9F5"/><circle cx="18" cy="16" r="3" fill="#FFF9F5"/></svg>
            </span>
            <span class="ticket-label">这段记忆的 BGM</span>
          </div>
          <div class="ticket-rule" aria-hidden="true"><i></i><span></span><i></i></div>
          <p id="card-song" class="card-song">《{song}》</p>
          <p id="card-artist" class="card-artist">{artist}</p>
        </div>

        <div id="state-panel" class="ticket-player-zone" aria-live="polite">
          <p class="status-lead">这段回忆正在准备中。</p>
          <p class="status-note">准备好后，轻轻一扫即刻响起。</p>
          <div class="ticket-track-nav">
            <a class="ticket-skip-link" href="../{prev_id}/" aria-label="上一首">‹ 上一首</a>
            <span class="ticket-skip-dot" aria-hidden="true">♡</span>
            <a class="ticket-skip-link" href="../{next_id}/" aria-label="下一首">下一首 ›</a>
          </div>
        </div>
      </div>
    </section>

    <footer class="audio-bottom-spacer">
      <nav class="footer-pill">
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


def render_video_html(item: dict, collection_title: str) -> str:
    tid = html.escape(item["id"])
    idx = int(item["id"])
    prev_id = f"{10 if idx == 1 else idx - 1:02d}"
    next_id = f"{1 if idx == 10 else idx + 1:02d}"

    title = html.escape(item["title"])
    song = html.escape(item["song"])
    col_title = html.escape(collection_title)

    is_story = (tid == "10") or (item.get("videoMode") == "page")
    tag_text = "STORY 10" if is_story else f"VIDEO {tid}"
    headline_text = "翻开给你的25岁故事" if is_story else "这一刻，值得再看一次"
    quote_l1 = "二十五岁的这一刻，" if is_story else "有些风景会慢慢模糊，"
    quote_l2 = (
        "把所有温柔与偏爱，都写进给你的故事里。"
        if is_story
        else "但和你一起走过的路，我一直记得。"
    )
    fallback_note = (
        "25岁专属交互式生日故事书已装订完成。"
        if is_story
        else "准备好后，轻触播放即可重温这一刻。"
    )

    egg_trigger_html = ""
    egg_modal_html = ""
    if tid == "10":
        egg_trigger_html = f"""
      <button id="egg-trigger" class="v-egg-btn" type="button" aria-label="点开生日彩蛋" aria-haspopup="dialog" aria-controls="egg-modal">
        {EASTER_EGG_SVG}
      </button>"""
        egg_modal_html = """
  <div id="egg-modal" class="v-egg-modal" role="dialog" aria-modal="true" aria-label="生日彩蛋" hidden>
    <div class="v-egg-dialog">
      <button id="egg-close" class="v-egg-close" type="button" aria-label="关闭彩蛋">✕</button>
      <img class="v-egg-photo" src="../../assets/egg-cake.jpg" alt="小宝的蛋糕逃跑啦！给小宝的25岁生日" loading="lazy">
      <p class="v-egg-caption">✦ 叮咚！发现一枚生日彩蛋 ✦</p>
    </div>
  </div>"""

    if is_story:
        stage_html = f"""    <section class="v-player-stage">
      <div class="v-viewport-wrap">
        <div id="state-panel" class="v-viewport is-storybook" aria-live="polite">
          <p class="v-story-eyebrow">✦ 25 岁专属 · 纯水彩立体绘本 ✦</p>
          <h2 class="v-story-title">《我想陪你过生日》</h2>
          <div class="v-story-body">
            <a class="v-story-qr-card" href="../../storybook/" target="_blank" rel="noopener noreferrer" aria-label="扫码或点击打开《我想陪你过生日》立体绘本">
              <img class="v-story-qr-img" src="../../assets/storybook-qr.svg" alt="扫码打开《我想陪你过生日》立体绘本" width="108" height="108">
              <span class="v-story-qr-cap">扫码打开绘本</span>
            </a>
            <div class="v-story-actions">
              <p class="v-story-desc">把 25 岁的温柔画进立体绘本里，<br>轻点翻阅，或扫码在手机收藏。</p>
              <a id="storybook-link" class="btn-primary v-story-cta" href="../../storybook/" target="_blank" rel="noopener noreferrer">
                <span>翻开立体故事书</span>
                <span class="v-story-arrow" aria-hidden="true">↗</span>
              </a>
              <a id="storybook-url-link" class="v-story-url-link" href="../../storybook/" target="_blank" rel="noopener noreferrer">直接进入绘本网页 ↗</a>
            </div>
          </div>
        </div>{egg_trigger_html}
      </div>
    </section>"""
    else:
        stage_html = f"""    <section class="v-player-stage">
      <div class="v-viewport-wrap">
        <span id="reel-badge" class="v-reel-badge" hidden></span>
        <div id="state-panel" class="v-viewport" aria-live="polite">
          <div class="v-empty-emblem" aria-hidden="true">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><rect x="3" y="5" width="18" height="14" rx="2.5" stroke="#852828" stroke-width="1.6"/><path d="M7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4" stroke="#852828" stroke-width="1.3" opacity="0.65"/><path d="M12 10.6c-.9-1.2-2.6-.9-2.4.7.2 1.2 2.4 2.7 2.4 2.7s2.2-1.5 2.4-2.7c.2-1.6-1.5-1.9-2.4-.7z" fill="#852828"/></svg>
          </div>
          <p class="status-lead">这段回忆正在准备中。</p>
          <p class="status-note">{fallback_note}</p>
        </div>{egg_trigger_html}
      </div>
      <div id="reel-tabs" class="v-reel-tabs" role="tablist" aria-label="选择影像片段" hidden></div>
    </section>"""

    return f"""<!DOCTYPE html>
<html lang="zh-CN" class="is-font-loading">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="our-memory-root" content="../../">
  <title>{tag_text} · {title} | {col_title}</title>
  <link rel="preload" href="../../assets/hand-script.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../../assets/style.css">
</head>
<body class="theme-video" data-id="{tid}" data-type="video" data-song-plain="true">
  <div id="font-loader" class="font-loader" role="status" aria-live="polite" aria-label="正在加载">
    <div class="font-loader-disc" aria-hidden="true"><span></span></div>
    <p class="font-loader-text">正在展开这份回忆…</p>
  </div>
  <main class="video-card-frame" aria-label="影像页面 {tag_text}">
    <header class="v-brand-header">
      <div class="v-brand-tilt">
        <p class="v-brand-script">{col_title}</p>
        {BRAND_SWOOSH_SVG}
      </div>
      <div class="v-headline-row">
        <span class="v-hairline v-hairline-l" aria-hidden="true"></span>
        <span class="v-star" aria-hidden="true">✦</span>
        <h1 class="v-headline-script">{headline_text}</h1>
        <span class="v-star" aria-hidden="true">✦</span>
        <span class="v-hairline v-hairline-r" aria-hidden="true"></span>
      </div>
    </header>

{stage_html}

    <div class="v-location-row">
      <span class="v-hairline v-hairline-l" aria-hidden="true"></span>
      <span class="v-location-pill">
        {LOCATION_PIN_SVG}
        <span id="card-title">{title}</span>
      </span>
      <span class="v-hairline v-hairline-r" aria-hidden="true"></span>
    </div>

    <section class="v-quote-block">
      <p id="card-quote" class="v-quote-script">{quote_l1}<br>{quote_l2}</p>
      {CURVE_UNDERLINE_SVG}
    </section>

    <section class="v-bgm-section" aria-label="这一刻的背景音乐">
      <span class="v-float-note v-float-note-1" aria-hidden="true">♬</span>
      <span class="v-float-note v-float-note-2" aria-hidden="true">♪</span>
      <a class="v-bgm-link" href="../../music/{tid}/" aria-label="前往音乐卡：{song}">
        <div class="v-vinyl-wrap">
          {BLACK_VINYL_SVG}
        </div>
        <div class="v-bgm-strip">
          <div class="v-bgm-meta">
            <span class="v-bgm-kicker">
              <svg width="13" height="13" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M9 18V5l12-2v13" stroke="#7E1D21" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="18" r="3" fill="#7E1D21"/><circle cx="18" cy="16" r="3" fill="#7E1D21"/></svg>
              <span>这一刻的背景音乐</span>
            </span>
            <p id="card-song" class="v-bgm-song">{song}</p>
          </div>
          {BGM_HEART_FLOURISH_SVG}
        </div>
      </a>
    </section>

    <footer class="v-footer-zone">
      <div class="v-heart-divider" aria-hidden="true">
        <span class="v-hairline v-hairline-l"></span>
        <i class="v-dot"></i>
        {FOOTER_HEART_SVG}
        <i class="v-dot"></i>
        <span class="v-hairline v-hairline-r"></span>
      </div>
      <p class="v-footer-script">愿每一次重温，都像再次相遇。</p>
      {CURVE_UNDERLINE_SVG}
      <nav class="v-episode-nav" aria-label="回忆切换">
        <a href="../{prev_id}/">‹ 上一段</a>
        <span aria-hidden="true">·</span>
        <a href="../../">全部回忆</a>
        <span aria-hidden="true">·</span>
        <a href="../{next_id}/">下一段 ›</a>
      </nav>
    </footer>
  </main>{egg_modal_html}
  <script src="../../assets/player.js" defer></script>
</body>
</html>
"""


def render_home_html(data: dict) -> str:
    col = data.get("collection", {})
    col_title = html.escape(col.get("title", "把回忆放给你听"))
    col_sub = html.escape(col.get("subtitle", "25th Birthday Private Vinyl & Video Archive"))
    rows = []
    for item in data["items"]:
        tid = html.escape(item["id"])
        title = html.escape(item["title"])
        song = html.escape(item["song"])
        artist = html.escape(item["artist"])
        video_chip = "✦ 故事书" if tid == "10" else "▶ 视频页"
        rows.append(
            f"""      <li class="track-row">
        <span class="track-badge">TRACK {tid}</span>
        <div>
          <p class="track-info-title">{title}</p>
          <p class="track-info-song">《{song}》 · {artist}</p>
        </div>
        <div class="track-links">
          <a class="entry-chip" href="./music/{tid}/">♫ 音乐卡</a>
          <a class="entry-chip is-video" href="./video/{tid}/">{video_chip}</a>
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
  <title>{col_title} · 私人音乐与影像收藏目录</title>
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
        music_dir = ROOT / "music" / tid
        music_dir.mkdir(parents=True, exist_ok=True)
        (music_dir / "index.html").write_text(render_audio_html(item, col_title), encoding="utf-8")
        count += 1

        video_dir = ROOT / "video" / tid
        video_dir.mkdir(parents=True, exist_ok=True)
        (video_dir / "index.html").write_text(render_video_html(item, col_title), encoding="utf-8")
        count += 1

    print(f"[build] Generated V4 audio cards & 1:1 vintage-paper video pages ({count} entries).")


if __name__ == "__main__":
    main()
