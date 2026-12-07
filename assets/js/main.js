(function () {
  "use strict";
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var snap = window.GITHUB_SNAPSHOT || null;

  /* ---------- helpers ---------- */
  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $all(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function setK(key, text) { $all('[data-k="' + key + '"]').forEach(function (el) { el.textContent = text; }); }
  function day(iso) {
    var d = new Date(iso);
    var p = function (n) { return (n < 10 ? "0" : "") + n; };
    return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
  }

  /* ---------- stats from build-time snapshot ---------- */
  function renderStats(s) {
    setK("public_repos", String(s.public_repos));
    setK("repo_split", "原创 " + s.own_repos + " · fork " + s.fork_repos);
    setK("stars", String(s.stars));
    setK("last_push", day(s.last_push));
    setK("created", s.created_at.slice(0, 7) + " 加入 GitHub");
    if (s.contributions_last_year != null) setK("contributions_last_year", String(s.contributions_last_year));
  }

  function renderLanguages(langs) {
    var bar = $("#lang-bar"), legend = $("#lang-legend");
    if (!bar || !legend || !langs || !langs.length) return;
    var main = { Python: "l-python", HTML: "l-html", Shell: "l-shell" };
    var rows = [], other = 0;
    langs.forEach(function (l) { if (main[l.name]) rows.push({ name: l.name, pct: l.percent, cls: main[l.name] }); else other += l.percent; });
    if (other > 0) rows.push({ name: "其他", pct: Math.round(other * 10) / 10, cls: "l-other" });
    bar.innerHTML = rows.map(function (r) { return '<span class="lang-seg ' + r.cls + '" style="width:' + r.pct + '%"></span>'; }).join("");
    bar.setAttribute("aria-label", rows.map(function (r) { return r.name + " " + r.pct + "%"; }).join("，"));
    legend.innerHTML = rows.map(function (r) { return '<li><i class="' + r.cls + '"></i>' + r.name + " <b>" + r.pct.toFixed(1) + "%</b></li>"; }).join("");
  }

  function renderHeatmap(days, total) {
    var el = $("#heatmap");
    if (!el || !days || !days.length) return;
    var first = new Date(days[0].date + "T00:00:00");
    var html = "";
    for (var i = 0; i < first.getDay(); i++) html += '<i class="pad"></i>';
    days.forEach(function (d) {
      var label = d.date + "：" + (d.count ? d.count + " 次贡献" : "无贡献");
      html += '<i class="h' + d.level + '" title="' + label + '"></i>';
    });
    el.innerHTML = html;
    var cap = $("#contrib-caption");
    if (cap && total != null) cap.textContent = days[0].date + " 至 " + days[days.length - 1].date + " · " + total + " 次贡献";
    var scroller = el.parentElement;
    if (scroller) scroller.scrollLeft = scroller.scrollWidth; // show most recent weeks first on narrow screens
  }

  if (snap) {
    renderStats(snap);
    renderLanguages(snap.languages);
    renderHeatmap(snap.contribution_days, snap.contributions_last_year);
    var lbl = $("#snapshot-label");
    if (lbl) lbl.textContent = "数据截至 " + snap.snapshot_date;
  }

  /* ---------- optional live refresh (falls back to snapshot on any failure) ---------- */
  var btn = $("#refresh-btn"), status = $("#refresh-status");
  function fetchJSON(url) {
    var ctrl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { if (ctrl) ctrl.abort(); }, 8000);
    return fetch(url, { headers: { Accept: "application/vnd.github+json" }, signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { clearTimeout(t); if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
  }
  if (btn && window.fetch && snap) {
    btn.addEventListener("click", function () {
      btn.disabled = true;
      status.className = "muted small";
      status.textContent = "正在请求 api.github.com …";
      var login = snap.login;
      Promise.all([
        fetchJSON("https://api.github.com/users/" + login),
        fetchJSON("https://api.github.com/users/" + login + "/repos?per_page=100&type=owner")
      ]).then(function (res) {
        var user = res[0], repos = res[1];
        if (typeof user.public_repos !== "number" || !Array.isArray(repos)) throw new Error("返回格式异常");
        var own = repos.filter(function (r) { return !r.fork; });
        var pushed = repos.map(function (r) { return r.pushed_at; }).sort().pop() || snap.last_push;
        renderStats({
          public_repos: user.public_repos, own_repos: own.length, fork_repos: repos.length - own.length,
          stars: own.reduce(function (a, r) { return a + r.stargazers_count; }, 0),
          last_push: pushed, created_at: user.created_at, contributions_last_year: null
        });
        status.className = "small ok";
        status.textContent = "已刷新仓库数、Star、最近推送（" + new Date().toLocaleString("zh-CN", { hour12: false }) + "）；语言占比与贡献日历仍为 " + snap.snapshot_date + " 快照。";
      }).catch(function (e) {
        renderStats(snap);
        status.className = "small err";
        status.textContent = "实时刷新失败（" + (e && e.message ? e.message : "网络错误") + "），继续显示 " + snap.snapshot_date + " 的静态数据。";
      }).then(function () { btn.disabled = false; });
    });
  } else if (btn) {
    btn.hidden = true;
  }

  /* ---------- copy buttons ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(ta);
      ok ? resolve() : reject(new Error("copy failed"));
    });
  }
  $all(".copy").forEach(function (b) {
    var label = $("span", b);
    b.addEventListener("click", function () {
      var src = document.getElementById(b.getAttribute("data-copy"));
      if (!src) return;
      copyText(src.innerText.trim()).then(function () {
        b.classList.add("done"); label.textContent = "已复制";
      }, function () { label.textContent = "请手动复制"; })
        .then(function () { setTimeout(function () { b.classList.remove("done"); label.textContent = "复制"; }, 1600); });
    });
  });

  /* ---------- nav shadow ---------- */
  var nav = $(".nav");
  function onScroll() { if (nav) nav.classList.toggle("scrolled", window.scrollY > 8); }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- gentle reveal ---------- */
  var items = $all(".reveal");
  if (reduce || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.05 });
    items.forEach(function (el) { io.observe(el); });
  }
})();
