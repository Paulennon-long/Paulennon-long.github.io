(function () {
  var btn = document.getElementById("theme-toggle");
  if (!btn) return;

  var root = document.documentElement;
  var mql = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)");

  function currentTheme() {
    var attr = root.getAttribute("data-theme");
    if (attr === "dark" || attr === "light") return attr;
    return mql && mql.matches ? "dark" : "light";
  }

  function render() {
    var dark = currentTheme() === "dark";
    var label = root.lang === "en"
      ? (dark ? "Switch to light mode" : "Switch to dark mode")
      : (dark ? "切换到浅色主题" : "切换到深色主题");
    btn.setAttribute("aria-label", label);
    btn.setAttribute("title", label);
  }

  btn.hidden = false;
  render();

  btn.addEventListener("click", function () {
    var next = currentTheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try {
      localStorage.setItem("theme", next);
    } catch (_) {}
    render();
  });

  // Reconcile restored pages and other tabs with the last explicit choice.
  function syncTheme() {
    try {
      var saved = localStorage.getItem("theme");
      if (saved === "dark" || saved === "light") root.setAttribute("data-theme", saved);
      else root.removeAttribute("data-theme");
    } catch (_) {}
    render();
  }

  window.addEventListener("pageshow", function (event) {
    if (event.persisted) syncTheme();
  });
  window.addEventListener("storage", function (event) {
    if (event.key === "theme" || event.key === null) syncTheme();
  });

  if (mql && mql.addEventListener) {
    mql.addEventListener("change", function () {
      if (!root.getAttribute("data-theme")) render();
    });
  }
})();
