(function () {
  "use strict";

  var PLACEHOLDER_TEXT = "这段回忆正在准备中。";
  var ALLOWED_MODES = { redirect: true, audio: true, video: true, page: true };

  var ICON_PREV =
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="4" y="5" width="2.4" height="14" rx="1"/><polygon points="19,5 8,12 19,19"/></svg>';
  var ICON_NEXT =
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><polygon points="5,5 16,12 5,19"/><rect x="17.6" y="5" width="2.4" height="14" rx="1"/></svg>';
  var ICON_PLAY =
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><polygon points="7,4 20,12 7,20"/></svg>';
  var ICON_PAUSE =
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>';

  function getRootPrefix() {
    var meta = document.querySelector('meta[name="our-memory-root"]');
    return meta ? meta.getAttribute("content") || "./" : "./";
  }

  function isSafeHttpsUrl(raw) {
    if (typeof raw !== "string") return false;
    var trimmed = raw.trim();
    if (!trimmed) return false;
    try {
      var parsed = new URL(trimmed);
      return parsed.protocol === "https:";
    } catch (_) {
      return false;
    }
  }

  function escapeText(value) {
    return typeof value === "string" ? value : "";
  }

  function formatTime(sec) {
    if (!isFinite(sec) || sec < 0) return "00:00";
    var total = Math.floor(sec);
    var mins = Math.floor(total / 60);
    var secs = total % 60;
    return (mins < 10 ? "0" : "") + mins + ":" + (secs < 10 ? "0" : "") + secs;
  }

  function clearEl(el) {
    while (el.firstChild) {
      el.removeChild(el.firstChild);
    }
  }

  function removeVideoDirectBar(panel) {
    var wrap = panel.parentNode;
    if (!wrap) return;
    var oldBar = wrap.querySelector(".video-direct-bar");
    if (oldBar) wrap.removeChild(oldBar);
  }

  function pauseExistingMedia(panel) {
    var media = panel.querySelector("video, audio");
    if (media && typeof media.pause === "function") {
      try {
        media.pause();
      } catch (_) {
        // Ignore pause errors.
      }
    }
  }

  function makePlayRing(href) {
    var el = document.createElement("a");
    el.className = "v-play-ring";
    el.href = href;
    el.rel = "noopener noreferrer";
    el.setAttribute("aria-label", "播放这段回忆");
    el.innerHTML =
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="#FFFFFF"><polygon points="8,5 20,12 8,19"/></svg>';
    return el;
  }

  function makeEmptyVideoEmblem() {
    var emblem = document.createElement("div");
    emblem.className = "v-empty-emblem";
    emblem.setAttribute("aria-hidden", "true");
    emblem.innerHTML =
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="none"><rect x="3" y="5" width="18" height="14" rx="2.5" stroke="#852828" stroke-width="1.6"/><path d="M7 5v14M17 5v14M3 9h4M3 15h4M17 9h4M17 15h4" stroke="#852828" stroke-width="1.3" opacity="0.65"/><path d="M12 10.6c-.9-1.2-2.6-.9-2.4.7.2 1.2 2.4 2.7 2.4 2.7s2.2-1.5 2.4-2.7c.2-1.6-1.5-1.9-2.4-.7z" fill="#852828"/></svg>';
    return emblem;
  }

  function makeAudioTrackNav(prevHref, nextHref) {
    var nav = document.createElement("div");
    nav.className = "ticket-track-nav";

    var prev = document.createElement("a");
    prev.className = "ticket-skip-link";
    prev.href = prevHref || "../10/";
    prev.textContent = "‹ 上一首";

    var dot = document.createElement("span");
    dot.className = "ticket-skip-dot";
    dot.setAttribute("aria-hidden", "true");
    dot.textContent = "♡";

    var next = document.createElement("a");
    next.className = "ticket-skip-link";
    next.href = nextHref || "../02/";
    next.textContent = "下一首 ›";

    nav.appendChild(prev);
    nav.appendChild(dot);
    nav.appendChild(next);
    return nav;
  }

  function renderPlaceholder(panel, entryType, subtitle, navLinks) {
    pauseExistingMedia(panel);
    removeVideoDirectBar(panel);
    clearEl(panel);
    panel.classList.remove("has-player");

    if (entryType === "video") {
      panel.appendChild(makeEmptyVideoEmblem());
    }

    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = PLACEHOLDER_TEXT;

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = subtitle || "准备好后，轻轻一扫即刻开启。";

    panel.appendChild(lead);
    panel.appendChild(note);

    if (entryType === "music" && navLinks) {
      panel.appendChild(makeAudioTrackNav(navLinks.prev, navLinks.next));
    }
  }

  function renderRedirect(panel, url, mode, entryType, vinylEl, options) {
    var opts = options || {};
    var autoRedirect = opts.autoRedirect !== false;
    var clipTitle = escapeText(opts.clipTitle);
    var navLinks = opts.navLinks || null;

    pauseExistingMedia(panel);
    removeVideoDirectBar(panel);
    clearEl(panel);
    panel.classList.remove("has-player");

    if (vinylEl) {
      if (autoRedirect) {
        vinylEl.classList.add("is-spinning");
      } else {
        vinylEl.classList.remove("is-spinning");
      }
    }

    if (entryType === "video") {
      panel.appendChild(makePlayRing(url));
    }

    var isStorybook = mode === "page";
    var isVideo = entryType === "video" && !isStorybook;

    var lead = document.createElement("p");
    lead.className = "status-lead";
    if (!autoRedirect && clipTitle) {
      lead.textContent = clipTitle;
    } else {
      lead.textContent = isStorybook
        ? "正在翻开生日故事书…"
        : isVideo
          ? "正在为你打开这段影像…"
          : "正在放起这段回忆…";
    }

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = autoRedirect
      ? "若未自动跳转，请轻触下方按钮。"
      : "轻触上方播放键或下方按钮即可观看。";

    var wrap = document.createElement("div");
    wrap.className = "action-wrap";

    var btn = document.createElement("a");
    btn.className = "btn-primary";
    btn.href = url;
    btn.rel = "noopener noreferrer";
    btn.textContent = isStorybook
      ? "翻开生日故事书"
      : isVideo
        ? "立即观看影像"
        : "立即收听";

    wrap.appendChild(btn);
    panel.appendChild(lead);
    panel.appendChild(note);
    panel.appendChild(wrap);

    if (entryType === "music" && navLinks) {
      panel.appendChild(makeAudioTrackNav(navLinks.prev, navLinks.next));
    }

    if (autoRedirect) {
      window.setTimeout(function () {
        try {
          window.location.assign(url);
        } catch (_) {
          // Fallback manual button remains above.
        }
      }, 900);
    }
  }

  function renderVideoPlayer(panel, url, vinylEl) {
    pauseExistingMedia(panel);
    removeVideoDirectBar(panel);
    clearEl(panel);
    panel.classList.add("has-player");
    if (vinylEl) vinylEl.classList.remove("is-spinning");

    var videoEl = document.createElement("video");
    videoEl.controls = true;
    videoEl.preload = "metadata";
    videoEl.setAttribute("playsinline", "");
    videoEl.setAttribute("webkit-playsinline", "");
    videoEl.src = url;
    panel.appendChild(videoEl);

    if (vinylEl) {
      videoEl.addEventListener("play", function () {
        vinylEl.classList.add("is-spinning");
      });
      videoEl.addEventListener("pause", function () {
        vinylEl.classList.remove("is-spinning");
      });
      videoEl.addEventListener("ended", function () {
        vinylEl.classList.remove("is-spinning");
      });
    }

    var wrap = panel.parentNode;
    if (wrap) {
      var bar = document.createElement("div");
      bar.className = "video-direct-bar";

      var directLink = document.createElement("a");
      directLink.className = "btn-ghost";
      directLink.href = url;
      directLink.target = "_blank";
      directLink.rel = "noopener noreferrer";
      directLink.textContent = "在浏览器中打开 ↗";

      bar.appendChild(directLink);
      wrap.appendChild(bar);
    }
  }

  function renderAudioPlayer(panel, url, vinylEl, navLinks) {
    pauseExistingMedia(panel);
    clearEl(panel);

    var container = document.createElement("div");
    container.className = "real-audio-player";

    var audioEl = document.createElement("audio");
    audioEl.preload = "auto";
    audioEl.autoplay = true;
    audioEl.setAttribute("playsinline", "");
    audioEl.setAttribute("webkit-playsinline", "");
    audioEl.src = url;

    var scrubberWrap = document.createElement("div");
    scrubberWrap.className = "audio-scrubber-wrap";

    var scrubber = document.createElement("input");
    scrubber.type = "range";
    scrubber.className = "audio-scrubber";
    scrubber.min = "0";
    scrubber.max = "1000";
    scrubber.value = "0";
    scrubber.setAttribute("aria-label", "播放进度");

    var timeRow = document.createElement("div");
    timeRow.className = "audio-time-row";
    var curTimeEl = document.createElement("span");
    curTimeEl.textContent = "00:00";
    var durTimeEl = document.createElement("span");
    durTimeEl.textContent = "--:--";
    timeRow.appendChild(curTimeEl);
    timeRow.appendChild(durTimeEl);

    scrubberWrap.appendChild(scrubber);
    scrubberWrap.appendChild(timeRow);

    var transport = document.createElement("div");
    transport.className = "real-transport-row";

    var prevBtn = document.createElement("a");
    prevBtn.className = "transport-skip-btn";
    prevBtn.href = (navLinks && navLinks.prev) || "../10/";
    prevBtn.setAttribute("aria-label", "上一首");
    prevBtn.innerHTML = ICON_PREV;

    var playBtn = document.createElement("button");
    playBtn.type = "button";
    playBtn.className = "transport-play-btn";
    playBtn.setAttribute("aria-label", "播放");
    playBtn.innerHTML = ICON_PLAY;

    var nextBtn = document.createElement("a");
    nextBtn.className = "transport-skip-btn";
    nextBtn.href = (navLinks && navLinks.next) || "../02/";
    nextBtn.setAttribute("aria-label", "下一首");
    nextBtn.innerHTML = ICON_NEXT;

    transport.appendChild(prevBtn);
    transport.appendChild(playBtn);
    transport.appendChild(nextBtn);

    var directLink = document.createElement("a");
    directLink.className = "btn-ghost";
    directLink.href = url;
    directLink.target = "_blank";
    directLink.rel = "noopener noreferrer";
    directLink.textContent = "在浏览器中直接打开 ↗";

    var isSeeking = false;

    function syncProgress() {
      var dur = audioEl.duration;
      var cur = audioEl.currentTime || 0;
      curTimeEl.textContent = formatTime(cur);
      if (isFinite(dur) && dur > 0) {
        durTimeEl.textContent = formatTime(dur);
        if (!isSeeking) {
          var ratio = Math.min(1, Math.max(0, cur / dur));
          scrubber.value = String(Math.round(ratio * 1000));
          scrubber.style.setProperty("--progress", (ratio * 100).toFixed(2) + "%");
        }
      }
    }

    scrubber.addEventListener("input", function () {
      isSeeking = true;
      var pct = Number(scrubber.value) / 10;
      scrubber.style.setProperty("--progress", pct.toFixed(2) + "%");
      if (isFinite(audioEl.duration) && audioEl.duration > 0) {
        curTimeEl.textContent = formatTime((Number(scrubber.value) / 1000) * audioEl.duration);
      }
    });

    scrubber.addEventListener("change", function () {
      if (isFinite(audioEl.duration) && audioEl.duration > 0) {
        audioEl.currentTime = (Number(scrubber.value) / 1000) * audioEl.duration;
      }
      isSeeking = false;
    });

    playBtn.addEventListener("click", function () {
      if (audioEl.paused) {
        var p = audioEl.play();
        if (p && typeof p.catch === "function") p.catch(function () {});
      } else {
        audioEl.pause();
      }
    });

    audioEl.addEventListener("loadedmetadata", syncProgress);
    audioEl.addEventListener("timeupdate", syncProgress);
    audioEl.addEventListener("play", function () {
      playBtn.innerHTML = ICON_PAUSE;
      playBtn.setAttribute("aria-label", "暂停");
      if (vinylEl) vinylEl.classList.add("is-spinning");
    });
    audioEl.addEventListener("pause", function () {
      playBtn.innerHTML = ICON_PLAY;
      playBtn.setAttribute("aria-label", "播放");
      if (vinylEl) vinylEl.classList.remove("is-spinning");
    });
    audioEl.addEventListener("ended", function () {
      playBtn.innerHTML = ICON_PLAY;
      playBtn.setAttribute("aria-label", "播放");
      if (vinylEl) vinylEl.classList.remove("is-spinning");
    });

    var hintEl = document.createElement("p");
    hintEl.className = "autoplay-hint";
    hintEl.hidden = true;
    hintEl.textContent = "轻触页面任意位置，即刻开始播放 ♡";

    container.appendChild(audioEl);
    container.appendChild(scrubberWrap);
    container.appendChild(transport);
    container.appendChild(hintEl);
    container.appendChild(directLink);
    panel.appendChild(container);

    var unlockAttached = false;
    function detachUnlock() {
      if (!unlockAttached) return;
      unlockAttached = false;
      document.removeEventListener("touchstart", onFirstGesture);
      document.removeEventListener("pointerdown", onFirstGesture);
      document.removeEventListener("click", onFirstGesture);
    }
    function onFirstGesture(e) {
      if (e && e.target === playBtn) return;
      if (audioEl.paused) {
        var gp = audioEl.play();
        if (gp && typeof gp.then === "function") {
          gp.then(function () {
            hintEl.hidden = true;
            detachUnlock();
          }).catch(function () {});
        }
      } else {
        hintEl.hidden = true;
        detachUnlock();
      }
    }

    function tryAutoplay() {
      if (!audioEl.paused) {
        hintEl.hidden = true;
        detachUnlock();
        return;
      }
      var autoPromise = audioEl.play();
      if (autoPromise && typeof autoPromise.then === "function") {
        autoPromise.then(function () {
          hintEl.hidden = true;
          detachUnlock();
        }).catch(function () {
          // Safari / Chrome system policy blocked unmuted autoplay -> unlock on first touch
          hintEl.hidden = false;
          if (!unlockAttached) {
            unlockAttached = true;
            document.addEventListener("touchstart", onFirstGesture, { passive: true });
            document.addEventListener("pointerdown", onFirstGesture, { passive: true });
            document.addEventListener("click", onFirstGesture, { passive: true });
          }
        });
      }
    }

    // 1) Immediate autoplay attempt + retry once audio buffer is ready
    tryAutoplay();
    audioEl.addEventListener("canplay", function onCanPlay() {
      audioEl.removeEventListener("canplay", onCanPlay);
      if (audioEl.paused) tryAutoplay();
    });

    // 2) WeChat built-in browser true zero-tap autoplay via WeixinJSBridgeReady
    function tryWechatAutoplay() {
      try {
        if (window.WeixinJSBridge && typeof window.WeixinJSBridge.invoke === "function") {
          window.WeixinJSBridge.invoke("getNetworkType", {}, function () {
            tryAutoplay();
          });
        } else {
          tryAutoplay();
        }
      } catch (_) {
        tryAutoplay();
      }
    }
    if (window.WeixinJSBridge) {
      tryWechatAutoplay();
    } else {
      document.addEventListener("WeixinJSBridgeReady", tryWechatAutoplay, false);
    }

    audioEl.addEventListener("play", function () {
      hintEl.hidden = true;
      detachUnlock();
    });
  }

  function resolveVideoClips(item) {
    var clips = [];
    if (Array.isArray(item.videos) && item.videos.length > 0) {
      for (var i = 0; i < item.videos.length; i++) {
        var raw = item.videos[i];
        if (!raw || typeof raw !== "object") continue;
        var cMode = raw.mode || item.videoMode || "redirect";
        var cUrl = raw.url;
        if (!ALLOWED_MODES[cMode] || !isSafeHttpsUrl(cUrl)) continue;
        var seq = clips.length + 1;
        var num = seq < 10 ? "0" + seq : String(seq);
        clips.push({
          indexLabel: num,
          title: escapeText(raw.title).trim() || "片段 " + num,
          url: cUrl.trim(),
          mode: cMode,
          note: escapeText(raw.note).trim()
        });
      }
      return clips;
    }

    if (item.videoUrl && ALLOWED_MODES[item.videoMode] && isSafeHttpsUrl(item.videoUrl)) {
      clips.push({
        indexLabel: "01",
        title: escapeText(item.title).trim() || "影像回忆",
        url: item.videoUrl.trim(),
        mode: item.videoMode,
        note: ""
      });
    }
    return clips;
  }

  function renderMultiVideoReel(panel, clips, vinylEl, reelBadge, reelTabs, quoteEl) {
    var defaultQuoteHtml = quoteEl ? quoteEl.innerHTML : "";
    var activeIndex = 0;

    function selectClip(idx) {
      if (idx < 0 || idx >= clips.length) return;
      activeIndex = idx;
      var clip = clips[idx];

      if (reelBadge) {
        reelBadge.textContent = (idx + 1) + " / " + clips.length;
        reelBadge.hidden = false;
      }

      if (reelTabs) {
        var btns = reelTabs.querySelectorAll(".v-reel-tab");
        for (var j = 0; j < btns.length; j++) {
          var isSel = j === idx;
          btns[j].classList.toggle("is-active", isSel);
          btns[j].setAttribute("aria-selected", isSel ? "true" : "false");
        }
      }

      if (quoteEl) {
        if (clip.note) {
          quoteEl.textContent = clip.note;
        } else {
          quoteEl.innerHTML = defaultQuoteHtml;
        }
      }

      if (clip.mode === "video") {
        renderVideoPlayer(panel, clip.url, vinylEl);
      } else {
        renderRedirect(panel, clip.url, clip.mode, "video", vinylEl, {
          autoRedirect: false,
          clipTitle: clip.title
        });
      }
    }

    if (reelTabs) {
      clearEl(reelTabs);
      for (var i = 0; i < clips.length; i++) {
        (function (clipIdx) {
          var clip = clips[clipIdx];
          var tab = document.createElement("button");
          tab.type = "button";
          tab.className = "v-reel-tab" + (clipIdx === 0 ? " is-active" : "");
          tab.setAttribute("role", "tab");
          tab.setAttribute("aria-selected", clipIdx === 0 ? "true" : "false");
          tab.textContent = clip.indexLabel + " " + clip.title;
          tab.addEventListener("click", function () {
            if (activeIndex !== clipIdx) {
              selectClip(clipIdx);
            }
          });
          reelTabs.appendChild(tab);
        })(i);
      }
      reelTabs.hidden = false;
    }

    selectClip(0);
  }

  function hydrateEntry() {
    var root = document.body;
    var itemId = root.getAttribute("data-id");
    var entryType = root.getAttribute("data-type");
    var plainSong = root.getAttribute("data-song-plain") === "true";
    var navLinks = {
      prev: root.getAttribute("data-prev") || "",
      next: root.getAttribute("data-next") || ""
    };
    if (!itemId || !entryType) return;

    var panel = document.getElementById("state-panel");
    var titleEl = document.getElementById("card-title");
    var songEl = document.getElementById("card-song");
    var artistEl = document.getElementById("card-artist");
    var vinylEl = document.getElementById("vinyl-svg");
    var reelBadge = document.getElementById("reel-badge");
    var reelTabs = document.getElementById("reel-tabs");
    var quoteEl = document.getElementById("card-quote");
    if (!panel) return;

    var configUrl = getRootPrefix() + "links.json?v=" + Date.now();

    fetch(configUrl, { cache: "no-store" })
      .then(function (resp) {
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        return resp.json();
      })
      .then(function (data) {
        var items = Array.isArray(data && data.items) ? data.items : [];
        var item = null;
        for (var i = 0; i < items.length; i++) {
          if (items[i] && items[i].id === itemId) {
            item = items[i];
            break;
          }
        }

        if (!item || item.enabled === false) {
          if (reelBadge) reelBadge.hidden = true;
          if (reelTabs) reelTabs.hidden = true;
          renderPlaceholder(panel, entryType, null, navLinks);
          return;
        }

        if (titleEl && item.title) {
          titleEl.textContent = escapeText(item.title);
        }
        if (songEl && item.song) {
          songEl.textContent = plainSong
            ? escapeText(item.song)
            : "《" + escapeText(item.song) + "》";
        }
        if (artistEl && item.artist) {
          artistEl.textContent = escapeText(item.artist);
        }

        if (entryType === "video") {
          if (item.videoMode === "page") {
            if (reelBadge) reelBadge.hidden = true;
            if (reelTabs) reelTabs.hidden = true;
            var storyBtn = document.getElementById("storybook-link");
            var storyUrlLink = document.getElementById("storybook-url-link");
            var storyQrCard = panel.querySelector(".v-story-qr-card");
            if (item.videoUrl && isSafeHttpsUrl(item.videoUrl)) {
              var safeStoryUrl = item.videoUrl.trim();
              if (storyBtn) storyBtn.href = safeStoryUrl;
              if (storyUrlLink) storyUrlLink.href = safeStoryUrl;
              if (storyQrCard) storyQrCard.href = safeStoryUrl;
            }
            return;
          }

          var clips = resolveVideoClips(item);
          if (clips.length === 0) {
            if (reelBadge) reelBadge.hidden = true;
            if (reelTabs) reelTabs.hidden = true;
            var customHint =
              item.id === "10"
                ? "25岁专属交互式生日故事书正在装订中。"
                : "准备好后，轻触播放即可重温这一刻。";
            renderPlaceholder(panel, "video", customHint);
            return;
          }

          if (clips.length === 1) {
            if (reelBadge) reelBadge.hidden = true;
            if (reelTabs) reelTabs.hidden = true;
            var only = clips[0];
            if (only.mode === "video") {
              renderVideoPlayer(panel, only.url, vinylEl);
            } else {
              renderRedirect(panel, only.url, only.mode, "video", vinylEl, {
                autoRedirect: true
              });
            }
            return;
          }

          renderMultiVideoReel(panel, clips, vinylEl, reelBadge, reelTabs, quoteEl);
          return;
        }

        var rawUrl = item.musicUrl;
        var mode = item.musicMode;

        if (!rawUrl || !ALLOWED_MODES[mode] || !isSafeHttpsUrl(rawUrl)) {
          renderPlaceholder(panel, "music", "准备好后，轻轻一扫即刻响起。", navLinks);
          return;
        }

        var safeUrl = rawUrl.trim();
        if (mode === "audio") {
          renderAudioPlayer(panel, safeUrl, vinylEl, navLinks);
        } else {
          renderRedirect(panel, safeUrl, mode, "music", vinylEl, {
            autoRedirect: true,
            navLinks: navLinks
          });
        }
      })
      .catch(function () {
        if (reelBadge) reelBadge.hidden = true;
        if (reelTabs) reelTabs.hidden = true;
        if (panel.classList.contains("is-storybook")) return;
        renderPlaceholder(panel, entryType, "配置加载稍慢，请刷新页面重试。", navLinks);
      });
  }

  function initEasterEgg() {
    var trigger = document.getElementById("egg-trigger");
    var modal = document.getElementById("egg-modal");
    var closeBtn = document.getElementById("egg-close");
    if (!trigger || !modal) return;

    function openModal() {
      modal.hidden = false;
      window.requestAnimationFrame(function () {
        modal.classList.add("is-open");
      });
    }

    function closeModal() {
      modal.classList.remove("is-open");
      window.setTimeout(function () {
        modal.hidden = true;
      }, 220);
    }

    trigger.addEventListener("click", openModal);
    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeModal();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !modal.hidden) closeModal();
    });
  }

  function initFontGate() {
    var htmlEl = document.documentElement;
    var loader = document.getElementById("font-loader");
    var revealed = false;

    function reveal() {
      if (revealed) return;
      revealed = true;
      if (htmlEl && htmlEl.classList) {
        htmlEl.classList.remove("is-font-loading");
      }
      if (loader) {
        loader.classList.add("is-hidden");
        window.setTimeout(function () {
          if (loader.parentNode) loader.parentNode.removeChild(loader);
        }, 380);
      }
    }

    // Safety timeout so weak networks never get trapped on loading
    window.setTimeout(reveal, 4000);

    if (document.fonts && typeof document.fonts.load === "function") {
      document.fonts.load('400 28px "OurHandScript"')
        .then(function () {
          return document.fonts.ready;
        })
        .then(reveal)
        .catch(reveal);
    } else {
      reveal();
    }
  }

  function initAll() {
    initFontGate();
    hydrateEntry();
    initEasterEgg();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }
})();
