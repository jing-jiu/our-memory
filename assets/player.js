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

  function renderPlaceholder(panel, subtitle) {
    clearEl(panel);
    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = PLACEHOLDER_TEXT;

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = subtitle || "当一切准备就绪，轻轻一扫就会为你响起。";

    panel.appendChild(lead);
    panel.appendChild(note);
  }

  function renderRedirect(panel, url, mode, vinylEl) {
    clearEl(panel);
    if (vinylEl) vinylEl.classList.add("is-spinning");

    var isStorybook = mode === "page";
    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = isStorybook ? "正在翻开你的生日故事书…" : "正在为你打开这段回忆…";

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = "若页面没有自动跳转，请点击下方按钮手动打开。";

    var wrap = document.createElement("div");
    wrap.className = "action-wrap";

    var btn = document.createElement("a");
    btn.className = "btn-primary";
    btn.href = url;
    btn.rel = "noopener noreferrer";
    btn.textContent = isStorybook ? "立即翻开故事书" : "立即打开";

    wrap.appendChild(btn);
    panel.appendChild(lead);
    panel.appendChild(note);
    panel.appendChild(wrap);

    window.setTimeout(function () {
      try {
        window.location.assign(url);
      } catch (_) {
        // Fallback remains the manual button above.
      }
    }, 900);
  }

  function renderMediaPlayer(panel, url, kind, vinylEl) {
    clearEl(panel);

    var lead = document.createElement("p");
    lead.className = "status-lead";
    lead.textContent = kind === "audio" ? "点击下方播放这段声音" : "点击下方播放这段影像";

    var note = document.createElement("p");
    note.className = "status-note";
    note.textContent = "手机浏览器默认限制有声自动播放，请轻触播放按钮。";

    var mediaBox = document.createElement("div");
    mediaBox.className = "media-box";

    var mediaEl = document.createElement(kind === "audio" ? "audio" : "video");
    mediaEl.controls = true;
    mediaEl.preload = "metadata";
    mediaEl.setAttribute("playsinline", "");
    mediaEl.setAttribute("webkit-playsinline", "");
    mediaEl.src = url;

    if (vinylEl) {
      mediaEl.addEventListener("play", function () {
        vinylEl.classList.add("is-spinning");
      });
      mediaEl.addEventListener("pause", function () {
        vinylEl.classList.remove("is-spinning");
      });
      mediaEl.addEventListener("ended", function () {
        vinylEl.classList.remove("is-spinning");
      });
    }

    var wrap = document.createElement("div");
    wrap.className = "action-wrap";

    var playBtn = document.createElement("button");
    playBtn.type = "button";
    playBtn.className = "btn-primary";
    playBtn.textContent = kind === "audio" ? "播放回忆" : "开始播放";
    playBtn.addEventListener("click", function () {
      var p = mediaEl.play();
      if (p && typeof p.catch === "function") {
        p.catch(function () {});
      }
    });

    var directLink = document.createElement("a");
    directLink.className = "btn-ghost";
    directLink.href = url;
    directLink.target = "_blank";
    directLink.rel = "noopener noreferrer";
    directLink.textContent = "在浏览器中直接打开";

    mediaBox.appendChild(mediaEl);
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
    var entryType = root.getAttribute("data-type"); // "music" | "video"
    if (!itemId || !entryType) return;

    var panel = document.getElementById("state-panel");
    var titleEl = document.getElementById("card-title");
    var songEl = document.getElementById("card-song");
    var vinylEl = document.getElementById("vinyl-svg");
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
          renderPlaceholder(panel);
          return;
        }

        if (titleEl && item.title) {
          titleEl.textContent = escapeText(item.title);
        }
        if (songEl && item.song) {
          clearEl(songEl);
          songEl.appendChild(document.createTextNode(escapeText(item.song)));
          if (item.artist) {
            var sep = document.createElement("span");
            sep.className = "sep";
            sep.textContent = "·";
            songEl.appendChild(sep);
            songEl.appendChild(document.createTextNode(escapeText(item.artist)));
          }
        }

        var rawUrl = entryType === "music" ? item.musicUrl : item.videoUrl;
        var mode = entryType === "music" ? item.musicMode : item.videoMode;

        if (!rawUrl || !ALLOWED_MODES[mode] || !isSafeHttpsUrl(rawUrl)) {
          var customHint =
            entryType === "video" && item.id === "10"
              ? "25岁专属交互式生日故事书正在装订中。"
              : "当一切准备就绪，轻轻一扫就会为你响起。";
          renderPlaceholder(panel, customHint);
          return;
        }

        var safeUrl = rawUrl.trim();
        if (mode === "audio" || mode === "video") {
          renderMediaPlayer(panel, safeUrl, mode, vinylEl);
        } else {
          renderRedirect(panel, safeUrl, mode, vinylEl);
        }
      })
      .catch(function () {
        renderPlaceholder(panel, "配置加载稍慢，请刷新页面重试。");
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", hydrateEntry);
  } else {
    hydrateEntry();
  }
})();
