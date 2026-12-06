// Runs before the page is drawn (a classic, blocking script) so a saved dark theme never flashes white.
(function () {
  try {
    var t = localStorage.getItem("mt-theme");
    if (t === "dark" || t === "light") document.documentElement.setAttribute("data-theme", t);
    var dark = t === "dark" || (t !== "light" && window.matchMedia("(prefers-color-scheme: dark)").matches);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta && dark) meta.setAttribute("content", "#0A0C11");
  } catch (e) { /* storage blocked: follow the device */ }
})();
