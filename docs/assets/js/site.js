/* Small progressive enhancements. The site works without this file. */
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Theme toggle: light by default, choice kept in localStorage. */
  var btn = document.querySelector(".theme-toggle");
  function paint() {
    if (!btn) return;
    var dark = root.dataset.theme === "dark";
    btn.setAttribute("aria-pressed", dark ? "true" : "false");
    var label = dark ? btn.dataset.light : btn.dataset.dark;
    btn.setAttribute("aria-label", label);
    btn.title = label;
  }
  if (btn) {
    paint();
    btn.addEventListener("click", function () {
      var dark = root.dataset.theme !== "dark";
      if (dark) root.dataset.theme = "dark"; else delete root.dataset.theme;
      try { localStorage.setItem("theme", dark ? "dark" : "light"); } catch (_) {}
      paint();
    });
  }

  /* Intro text: words light up as the paragraph scrolls through the viewport. */
  var el = document.querySelector(".reveal");
  if (el && !reduce && "requestAnimationFrame" in window) {
    var words = el.textContent.trim().split(/\s+/);
    el.setAttribute("aria-label", el.textContent.trim());
    el.innerHTML = words.map(function (w) { return '<span aria-hidden="true">' + w.replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }) + "</span>"; }).join(" ");
    var spans = el.querySelectorAll("span"), lit = -1, ticking = false;
    el.classList.add("is-live");
    function update() {
      ticking = false;
      var r = el.getBoundingClientRect(), vh = window.innerHeight;
      var p = (vh * 0.85 - r.top) / (r.height + vh * 0.35);
      var n = Math.round(Math.max(0, Math.min(1, p)) * spans.length);
      if (n === lit) return;
      for (var i = 0; i < spans.length; i++) spans[i].classList.toggle("on", i < n);
      lit = n;
    }
    function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll);
    update();
  }

  /* Project form: builds a ready-to-send WhatsApp message or email. Nothing is sent to this site. */
  var form = document.querySelector(".project-form");
  if (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (!form.reportValidity()) return;
      var d = form.dataset, f = form.elements;
      var name = f.name.value.trim(), co = f.company.value.trim(), msg = f.text.value.trim();
      var text = d.hello + " " + name + (co ? " " + d.from + " " + co : "") + ".\n\n" + msg;
      var how = ev.submitter && ev.submitter.value === "mail" ? "mail" : "wa";
      var href = how === "mail"
        ? "mailto:" + d.mail + "?subject=" + encodeURIComponent(d.subject) + "&body=" + encodeURIComponent(text)
        : "https://wa.me/" + d.wa + "?text=" + encodeURIComponent(text);
      if (how === "mail") window.location.href = href;
      else window.open(href, "_blank", "noopener");
    });
  }
})();
