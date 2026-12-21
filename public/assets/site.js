// MimoDays website: hand-cut outlines, the theme and language panels, the menu. The home page adds home.js.

(() => {
  // Hand-cut outlines, the same as the app's (its DesignSystem): HandCutCard for cards, MemoryCardOutline for pictures,
  // SelfieWindowShape for the selfie window.
  const f1 = n => n.toFixed(1);
  // A smooth closed curve through the points (Catmull-Rom).
  const smooth = pts => {
    const n = pts.length;
    let d = `M${f1(pts[0][0])},${f1(pts[0][1])}`;
    for (let i = 0; i < n; i++) {
      const a = pts[(i - 1 + n) % n], b = pts[i], c = pts[(i + 1) % n], e = pts[(i + 2) % n];
      d += `C${f1(b[0] + (c[0] - a[0]) / 6)},${f1(b[1] + (c[1] - a[1]) / 6)} ${f1(c[0] - (e[0] - b[0]) / 6)},${f1(c[1] - (e[1] - b[1]) / 6)} ${f1(c[0])},${f1(c[1])}`;
    }
    return d + "Z";
  };
  const handCut = (w, h, seed, amp, r) => {
    let s = seed * 9301 + 49297;
    const unit = () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
    const limit = Math.min(w, h) / 2, q = Math.PI / 2;
    const R = [0, 1, 2, 3].map(() => Math.min(r * (.8 + .4 * unit()), limit));
    const phase = [unit() * 2 * Math.PI, unit() * 2 * Math.PI], wob = Math.min(amp, limit / 4);
    const pts = [];
    let walked = 0;
    const add = (x, y, nx, ny) => {
      const o = wob * (.65 * Math.sin(walked / 61 + phase[0]) + .35 * Math.sin(walked / 19 + phase[1]));
      pts.push([x + nx * o, y + ny * o]);
    };
    const edge = (x0, y0, x1, y1, nx, ny) => {
      const l = Math.hypot(x1 - x0, y1 - y0), n = Math.max(Math.floor(l / 14), 1);
      for (let i = 0; i < n; i++) { add(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, nx, ny); walked += l / n; }
    };
    const corner = (cx, cy, c, from) => {
      const n = Math.max(Math.floor(c * q / 7), 2);
      for (let i = 0; i < n; i++) {
        const a = from + i / n * q;
        add(cx + c * Math.cos(a), cy + c * Math.sin(a), Math.cos(a), Math.sin(a));
        walked += c * q / n;
      }
    };
    edge(R[0], 0, w - R[1], 0, 0, -1); corner(w - R[1], R[1], R[1], -q);
    edge(w, R[1], w, h - R[2], 1, 0); corner(w - R[2], h - R[2], R[2], 0);
    edge(w - R[2], h, R[3], h, 0, 1); corner(R[3], h - R[3], R[3], q);
    edge(0, h - R[3], 0, R[0], -1, 0); corner(R[0], R[0], R[0], Math.PI);
    return smooth(pts);
  };
  const EDGES = [
    [1.29, 3.25, 1.48, 5.33, 3.8, 1.58, 3.02, 6.34, 3.16, 2.41, 2.04, 3.72, 0, 1.29],
    [.48, 5.13, .69, 1.12, 4.13, .8, .71, 2.34, 3.16, 1.53, 4.3, 3.04, 2.38, .67, 1.8, 5.39, 1.38, .13],
    [5.73, 6.58, 5.91, 3.47, 3.27, 3.78, 1.84, 3.64, 3.9, 4.18, 2.96, 4.01, 0],
    [1.94, 1.54, 4.23, 4.28, 4.41, 1.27, 2.42, .76, .15, 3.23, .45, 4.87, 2.79, 2.54, 3.21, 4.92, 1.73, .1],
  ];
  const pictureCut = (w, h) => {
    const r = Math.min(14.5, Math.min(w, h) / 4), k = Math.min(1.15, Math.min(w, h) / 190);
    const edge = (x0, y0, x1, y1, nx, ny, o) => {
      const n = Math.max(2, Math.round(Math.hypot(x1 - x0, y1 - y0) / 25.2));
      return Array.from({ length: n + 1 }, (_, i) => [x0 + (x1 - x0) * i / n + nx * o[i % o.length] * k, y0 + (y1 - y0) * i / n + ny * o[i % o.length] * k]);
    };
    return smooth([...edge(r, 0, w - r, 0, 0, 1, EDGES[0]), ...edge(w, r, w, h - r, -1, 0, EDGES[1]),
      ...edge(w - r, h, r, h, 0, -1, EDGES[2]), ...edge(0, h - r, 0, r, 1, 0, EDGES[3])]);
  };
  const SELFIE = [[.180, .006], [.244, .000, .385, .003, .487, .009], [.590, .015, .733, .033, .795, .041], [.857, .048, .841, .048, .861, .057], [.882, .065, .902, .076, .918, .091], [.933, .106, .947, .098, .955, .146], [.963, .195, .965, .303, .966, .381], [.968, .459, .960, .537, .965, .615], [.971, .694, .996, .797, .998, .850], [1.000, .903, .994, .908, .977, .932], [.961, .956, .931, .985, .900, .992], [.870, .999, .864, .974, .795, .974], [.726, .973, .590, .984, .487, .988], [.385, .992, .247, 1.000, .180, .998], [.113, .997, .112, .990, .085, .978], [.058, .965, .030, .944, .017, .923], [.003, .902, .006, .901, .004, .850], [.002, .799, .000, .694, .004, .615], [.008, .537, .024, .459, .028, .381], [.032, .303, .022, .195, .026, .146], [.030, .098, .039, .106, .052, .089], [.065, .072, .082, .057, .103, .043], [.125, .029, .116, .011, .180, .006]];
  const selfieCut = (w, h) => SELFIE.map((v, i) => (i ? "C" : "M") + v.map((n, j) => f1(n * (j % 2 ? h : w))).join(" ")).join("") + "Z";

  const SVG = "http://www.w3.org/2000/svg";
  const draw = el => {
    // The shape fills the padding box: its own size, before any rotation and inside the fallback border.
    const cw = el.clientWidth, ch = el.clientHeight;
    if (!cw || !ch) return;
    let svg = el.querySelector(":scope > svg.cut__shape");
    if (!svg) {
      svg = document.createElementNS(SVG, "svg");
      svg.setAttribute("class", "cut__shape");
      svg.setAttribute("aria-hidden", "true");
      svg.setAttribute("preserveAspectRatio", "none");
      svg.appendChild(document.createElementNS(SVG, "path"));
      el.prepend(svg);
    }
    const style = getComputedStyle(el);
    const amp = +(el.dataset.amp || 3), r = +(el.dataset.radius || 22);
    svg.setAttribute("viewBox", `0 0 ${cw} ${ch}`);
    const path = svg.firstChild;
    path.setAttribute("d", handCut(cw, ch, +(el.dataset.seed || 1), amp, Math.min(r, ch / 2.5)));
    path.setAttribute("fill", style.getPropertyValue("--cut-fill").trim() || style.getPropertyValue("--card").trim());
    path.setAttribute("stroke", style.getPropertyValue("--cut-stroke").trim() || style.getPropertyValue("--ink").trim());
    path.setAttribute("stroke-width", "1.25");
    path.setAttribute("vector-effect", "non-scaling-stroke");
    el.classList.add("is-drawn");
  };
  const cutObserver = "ResizeObserver" in window ? new ResizeObserver(entries => entries.forEach(e => draw(e.target))) : null;
  let cutSeed = 11;
  const drawCuts = root => root.querySelectorAll(".cut").forEach(el => {
    if (!el.dataset.seed) el.dataset.seed = String(cutSeed);
    cutSeed += 7;
    if (cutObserver) cutObserver.observe(el); else draw(el);
  });
  drawCuts(document);
  window.mimoDrawCuts = drawCuts; // calendar.js draws its month cards with it

  // Pictures and videos cut by hand: .frame clips what is inside .frame__in and draws the cream edge over it.
  const frame = el => {
    const w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;
    const kind = el.dataset.cut;
    const d = kind === "selfie" ? selfieCut(w, h) : kind === "card" ? handCut(w, h, +(el.dataset.seed || 5), +(el.dataset.amp || 4), +(el.dataset.radius || 26)) : pictureCut(w, h);
    let svg = el.querySelector(":scope > svg.frame__edge");
    if (!svg) {
      svg = document.createElementNS(SVG, "svg");
      svg.setAttribute("class", "frame__edge");
      svg.setAttribute("aria-hidden", "true");
      svg.appendChild(document.createElementNS(SVG, "path"));
      el.appendChild(svg);
    }
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    svg.firstChild.setAttribute("d", d);
    el.querySelector(".frame__in").style.clipPath = `path("${d}")`;
    el.classList.add("is-framed");
  };
  const frames = document.querySelectorAll(".frame");
  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(entries => entries.forEach(e => frame(e.target)));
    frames.forEach(el => ro.observe(el));
  } else {
    frames.forEach(frame);
  }

  // The header bar in every language: one line; a long menu takes two lines; then the badge goes (it waits in the
  // hero), and last the menu folds behind its button.
  const header = document.querySelector(".site-header");
  const bar = header && header.querySelector(".wrap");
  if (bar) {
    const items = [...header.querySelectorAll(".nav li")];
    const rows = () => new Set(items.map((li) => li.offsetTop)).size;
    const overflows = () => bar.scrollWidth > bar.clientWidth + 1 || (header.classList.contains("is-wrapped") && rows() > 2);
    const fit = () => {
      header.classList.remove("is-wrapped", "is-tight", "is-folded");
      if (overflows()) header.classList.add("is-wrapped");
      if (overflows()) header.classList.add("is-tight");
      if (overflows()) header.classList.replace("is-wrapped", "is-folded");
    };
    fit();
    addEventListener("resize", fit);
    if (document.fonts) document.fonts.ready.then(fit);
  }

  // The header's theme and language panels close on a click elsewhere or Escape.
  document.querySelectorAll(".lang-switch").forEach(switcher => {
    document.addEventListener("click", e => { if (switcher.open && !switcher.contains(e.target)) switcher.open = false; });
    document.addEventListener("keydown", e => {
      if (e.key === "Escape" && switcher.open) { switcher.open = false; switcher.querySelector("summary").focus(); }
    });
  });

  // Light, Dark or Auto: set at once and kept for the next visit (theme.js applies it before the page paints).
  const themeSwitch = document.querySelector(".theme-switch");
  if (themeSwitch) {
    const picks = themeSwitch.querySelectorAll("[data-theme-pick]");
    const mark = theme => picks.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.themePick === theme)));
    mark(document.documentElement.dataset.theme || "auto");
    picks.forEach(b => b.addEventListener("click", () => {
      const theme = b.dataset.themePick;
      if (theme === "auto") delete document.documentElement.dataset.theme;
      else document.documentElement.dataset.theme = theme;
      try { localStorage.setItem("mimodays.theme", theme); } catch (e) { /* storage blocked: this page still switches */ }
      mark(theme);
      themeSwitch.open = false;
      themeSwitch.querySelector("summary").focus();
    }));
  }

  // A language picked in the header or the footer sticks (lang.js reads it on the English pages).
  document.querySelectorAll(".languages a[data-lang], .lang-switch a[data-lang]").forEach(link => link.addEventListener("click", () => {
    try { localStorage.setItem("mimodays.lang", link.dataset.lang); } catch (e) { /* storage blocked: the link still works */ }
  }));

  // Menu on narrow screens.
  const button = document.querySelector(".menu-button");
  const nav = document.getElementById("site-nav");
  if (button && nav) {
    const set = open => { nav.classList.toggle("is-open", open); button.setAttribute("aria-expanded", String(open)); };
    // The button comes after the links, so opening moves the focus to the first one.
    button.addEventListener("click", () => {
      const open = !nav.classList.contains("is-open");
      set(open);
      if (open) nav.querySelector("a")?.focus();
    });
    nav.addEventListener("click", e => { if (e.target.closest("a")) set(false); });
    document.addEventListener("keydown", e => {
      if (e.key !== "Escape" || !nav.classList.contains("is-open")) return;
      const inside = nav.contains(document.activeElement);
      set(false);
      if (inside) button.focus();
    });
  }
})();
