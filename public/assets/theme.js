// The theme picked in the header (Light, Dark or Auto) is set before the page paints, so it never flashes.
(() => {
  let theme = null;
  try { theme = localStorage.getItem("mimodays.theme"); } catch (e) { /* storage blocked: follow the system */ }
  if (theme === "light" || theme === "dark") document.documentElement.dataset.theme = theme;
})();
