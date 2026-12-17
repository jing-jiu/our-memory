(function () {
  "use strict";

  var PLACEHOLDER_TEXT = "这段回忆正在准备中。";
  var ALLOWED_MODES = { redirect: true, audio: true, video: true, page: true };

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

  function clearEl(el) {
    while (el.firstChild) {
      el.removeChild(el.firstChild);
    }
  }

  function removeVideoActionBar(panel) {
    var wrap = panel.parentNode;
    if (!wrap) return;
    var oldBar = wrap.querySelector(".video-player-actions");
    if (oldBar) wrap.removeChild(oldBar);
  }

  function pauseExistingVideo(panel) {
    var prevVideo = panel.querySelector("video");
    if (prevVideo && typeof prevVideo.pause === "function") {
      try {
        prevVideo.pause();
      } catch (_) {
        // Ignore media pause error.
      }
    }
  }

  function makePlayRing(href) {
    var el = href ? document.createElement("a") : document.createElement("div");
    el.className = "v-play-ring";
    if (href) {
      el.href = href;
      el.rel = "noopener noreferrer";
      el.setAttribute("aria-label", "播放这段回忆");
    } else {
      el.setAttribute("aria-hidden", "true");
    }
    el.innerHTML =
      '<svg width="24" height="24" viewBox="0 0 24 24" fill="#FFFFFF"><polygon points="8,5 20,12 8,19"/></svg>';
    return el;
  }

  function renderPlaceholder(panel, entryType, subtitle) {
    pauseExistingVideo(panel);
    removeVideoActionBar(panel);
    clearEl(panel);
    panel.classList.remove("has-player");
    if (entryType === "video") {
      panel.appendChild(makePlayRing(null));
    }

    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = PLACEHOLDER_TEXT;

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = subtitle || "准备好后，轻轻一扫即刻开启。";

    panel.appendChild(lead);
    panel.appendChild(note);
  }

  function renderRedirect(panel, url, mode, entryType, vinylEl, options) {
    var opts = options || {};
    var autoRedirect = opts.autoRedirect !== false;
    var clipTitle = escapeText(opts.clipTitle);

    pauseExistingVideo(panel);
    removeVideoActionBar(panel);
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
    pauseExistingVideo(panel);
    removeVideoActionBar(panel);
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
      bar.className = "video-player-actions";

      var playBtn = document.createElement("button");
      playBtn.type = "button";
      playBtn.className = "btn-primary";
      playBtn.style.width = "auto";
      playBtn.style.padding = "7px 22px";
      playBtn.textContent = "播放 / 暂停";
      playBtn.addEventListener("click", function () {
        if (videoEl.paused) {
          var p = videoEl.play();
          if (p && typeof p.catch === "function") p.catch(function () {});
        } else {
          videoEl.pause();
        }
      });

      var directLink = document.createElement("a");
      directLink.className = "btn-ghost";
      directLink.href = url;
      directLink.target = "_blank";
      directLink.rel = "noopener noreferrer";
      directLink.textContent = "浏览器打开";

      bar.appendChild(playBtn);
      bar.appendChild(directLink);
      wrap.appendChild(bar);
    }
  }

  function renderAudioPlayer(panel, url, vinylEl, ticketStubEl) {
    clearEl(panel);
    if (ticketStubEl) ticketStubEl.classList.add("is-media-expanded");

    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = "轻触播放这段专属声音";

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = "手机端需手动轻触播放按钮。";

    var mediaBox = document.createElement("div");
    mediaBox.className = "media-box";

    var audioEl = document.createElement("audio");
    audioEl.controls = true;
    audioEl.preload = "metadata";
    audioEl.src = url;

    if (vinylEl) {
      audioEl.addEventListener("play", function () {
        vinylEl.classList.add("is-spinning");
      });
      audioEl.addEventListener("pause", function () {
        vinylEl.classList.remove("is-spinning");
      });
      audioEl.addEventListener("ended", function () {
        vinylEl.classList.remove("is-spinning");
      });
    }

    var wrap = document.createElement("div");
    wrap.className = "action-wrap";

    var playBtn = document.createElement("button");
    playBtn.type = "button";
    playBtn.className = "btn-primary";
    playBtn.textContent = "播放这段 BGM";
    playBtn.addEventListener("click", function () {
      var p = audioEl.play();
      if (p && typeof p.catch === "function") p.catch(function () {});
    });

    var directLink = document.createElement("a");
    directLink.className = "btn-ghost";
    directLink.href = url;
    directLink.target = "_blank";
    directLink.rel = "noopener noreferrer";
    directLink.textContent = "在浏览器中直接打开";

    mediaBox.appendChild(audioEl);
    wrap.appendChild(playBtn);
    wrap.appendChild(directLink);

    panel.appendChild(lead);
    panel.appendChild(note);
    panel.appendChild(mediaBox);
    panel.appendChild(wrap);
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
    if (!itemId || !entryType) return;

    var panel = document.getElementById("state-panel");
    var titleEl = document.getElementById("card-title");
    var songEl = document.getElementById("card-song");
    var artistEl = document.getElementById("card-artist");
    var vinylEl = document.getElementById("vinyl-svg");
    var ticketStubEl = document.getElementById("ticket-stub");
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
          renderPlaceholder(panel, entryType);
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
          renderPlaceholder(panel, "music", "准备好后，轻轻一扫即刻响起。");
          return;
        }

        var safeUrl = rawUrl.trim();
        if (mode === "audio") {
          renderAudioPlayer(panel, safeUrl, vinylEl, ticketStubEl);
        } else {
          renderRedirect(panel, safeUrl, mode, "music", vinylEl, { autoRedirect: true });
        }
      })
      .catch(function () {
        if (reelBadge) reelBadge.hidden = true;
        if (reelTabs) reelTabs.hidden = true;
        renderPlaceholder(panel, entryType, "配置加载稍慢，请刷新页面重试。");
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

  function initAll() {
    hydrateEntry();
    initEasterEgg();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }
})();
