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

  function renderRedirect(panel, url, mode, entryType, vinylEl) {
    clearEl(panel);
    panel.classList.remove("has-player");
    if (vinylEl) vinylEl.classList.add("is-spinning");
    if (entryType === "video") {
      panel.appendChild(makePlayRing(url));
    }

    var isStorybook = mode === "page";
    var isVideo = entryType === "video" && !isStorybook;

    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = isStorybook
      ? "正在翻开生日故事书…"
      : isVideo
        ? "正在为你打开这段影像…"
        : "正在放起这段回忆…";

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = "若未自动跳转，请轻触下方按钮。";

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

    window.setTimeout(function () {
      try {
        window.location.assign(url);
      } catch (_) {
        // Fallback manual button remains above.
      }
    }, 900);
  }

  function renderVideoPlayer(panel, url, vinylEl) {
    clearEl(panel);
    panel.classList.add("has-player");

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

    var stage = panel.parentNode;
    if (stage) {
      var oldBar = stage.querySelector(".video-player-actions");
      if (oldBar) stage.removeChild(oldBar);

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
      stage.appendChild(bar);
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

        var rawUrl = entryType === "music" ? item.musicUrl : item.videoUrl;
        var mode = entryType === "music" ? item.musicMode : item.videoMode;

        if (!rawUrl || !ALLOWED_MODES[mode] || !isSafeHttpsUrl(rawUrl)) {
          var customHint =
            entryType === "video" && item.id === "10"
              ? "25岁专属交互式生日故事书正在装订中。"
              : entryType === "video"
                ? "准备好后，轻触播放即可重温这一刻。"
                : "准备好后，轻轻一扫即刻响起。";
          renderPlaceholder(panel, entryType, customHint);
          return;
        }

        var safeUrl = rawUrl.trim();
        if (mode === "video") {
          renderVideoPlayer(panel, safeUrl, vinylEl);
        } else if (mode === "audio") {
          renderAudioPlayer(panel, safeUrl, vinylEl, ticketStubEl);
        } else {
          renderRedirect(panel, safeUrl, mode, entryType, vinylEl);
        }
      })
      .catch(function () {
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
