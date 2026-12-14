// The home page: the movie that plays by itself, the pieces that gather into it, the surprise at your own time,
// the little editor, the three ways to look at memories.
(() => {
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)"), reduced = reduce.matches;
  const near = (els, run, margin = "0px", threshold = 0) => {
    const io = new IntersectionObserver(entries => entries.forEach(e => run(e.target, e.isIntersecting && e.intersectionRatio >= threshold, () => io.unobserve(e.target))), { rootMargin: margin, threshold });
    els.forEach(el => io.observe(el));
  };

  // Motion: one switch for the whole page. With Reduce Motion it starts off.
  let still = reduced;
  const videos = $$("video[data-play]"), seen = new Set(), switches = $$("[data-motion]");
  const mark = () => { root.classList.toggle("still", still); switches.forEach(b => b.setAttribute("aria-pressed", String(still))); };
  const play = v => {
    if (still || !seen.has(v)) { v.pause(); return; }
    if (v.dataset.src) { v.src = v.dataset.src; v.removeAttribute("data-src"); }
    if (v.dataset.rate) { v.defaultPlaybackRate = v.playbackRate = +v.dataset.rate; }
    // The browser may say no (Low Power Mode): then the switch shows "play", and a tap on it is allowed to start.
    v.play().catch(e => { if (e.name === "NotAllowedError" && !still) { still = true; mark(); } });
  };
  const setStill = on => { still = on; mark(); videos.forEach(play); dispatchEvent(new Event("mimo:motion")); };
  switches.forEach(b => b.addEventListener("click", () => setStill(!still)));
  reduce.addEventListener("change", e => setStill(e.matches));
  mark();
  near(videos.filter(v => v.dataset.poster), (v, on, done) => { if (on) { v.poster = v.dataset.poster; v.removeAttribute("data-poster"); done(); } }, "100% 0px");
  // Videos start once the page has loaded: on a slow connection they'd delay the first screen.
  const start = () => near(videos, (v, on) => { on ? seen.add(v) : seen.delete(v); play(v); }, "0px", .25);
  document.readyState === "complete" ? start() : addEventListener("load", start, { once: true });

  // 1. On scroll the pieces gather into the movie.
  const stage = $(".stage"), movie = $(".movie"), pieces = $$(".stage .piece");
  if (stage && movie) {
    const measure = () => {
      const cx = movie.offsetLeft + movie.offsetWidth / 2, cy = movie.offsetTop + movie.offsetHeight / 2;
      pieces.forEach(p => {
        p.style.setProperty("--dx", `${cx - p.offsetLeft - p.offsetWidth / 2}px`);
        p.style.setProperty("--dy", `${cy - p.offsetTop - p.offsetHeight / 2}px`);
      });
    };
    let asked = false;
    const gather = () => {
      asked = false;
      const box = stage.getBoundingClientRect(), top = box.top + scrollY;
      // From the first scroll until the movie's middle reaches the top of the window.
      const from = Math.max(0, top + box.height * .55 - innerHeight), to = top + box.height * .45;
      const p = still ? 0 : Math.min(1, Math.max(0, (scrollY - from) / Math.max(1, to - from)));
      stage.style.setProperty("--p", p.toFixed(3));
    };
    const ask = () => { if (!asked) { asked = true; requestAnimationFrame(gather); } };
    measure(); gather();
    addEventListener("resize", () => { measure(); ask(); });
    addEventListener("scroll", ask, { passive: true });
    addEventListener("mimo:motion", ask);
  }

  // 2. The visitor's own time and day; the photo starts soft and opens on a tap, or by itself.
  const lang = root.lang || "en", now = new Date();
  const write = (kind, options) => $$(`[data-now="${kind}"]`).forEach(el => { try { el.textContent = new Intl.DateTimeFormat(lang, options).format(now); } catch (e) { /* the example stays */ } });
  write("time", { hour: "numeric", minute: "2-digit" });
  write("day", { weekday: "long" });
  const surprise = $(".surprise"), note = $(".surprise .notification");
  if (surprise && note) {
    const open = () => { if (surprise.classList.contains("is-waiting")) { surprise.classList.remove("is-waiting"); surprise.classList.add("is-open"); } };
    if (!reduced) {
      surprise.classList.add("is-waiting");
      near([note], (el, on, done) => { if (on) { el.classList.add("is-in"); setTimeout(open, 2600); done(); } }, "0px", .9);
    }
    note.addEventListener("click", () => {
      if (surprise.classList.contains("is-waiting")) { open(); return; }
      surprise.classList.remove("is-open");
      if (!reduced) { void surprise.offsetWidth; surprise.classList.add("is-open"); }
    });
  }

  // 3. The little editor: looks, effects, shapes.
  const preview = $(".preview"), canvas = $(".preview__effects");
  const only = (buttons, b) => buttons.forEach(x => x.setAttribute("aria-pressed", String(x === b)));
  const looks = $$(".pick[data-look]");
  looks.forEach(b => b.addEventListener("click", () => { only(looks, b); preview.dataset.look = b.dataset.look; }));
  const ratios = $$(".ratios button");
  ratios.forEach(b => b.addEventListener("click", () => { only(ratios, b); preview.dataset.ratio = b.dataset.ratio; }));
  let bits = [], drawing = false, last = 0;
  const rnd = (a, b) => a + Math.random() * (b - a);
  const COLORS = ["#F06E45", "#F5C542", "#8AA06A", "#7B5EA7", "#F8D7C3", "#E0597A"];
  const heart = new Path2D("M0 10C-13 2-10-11 0-6 10-11 13 2 0 10Z");
  const paint = {
    confetti: (c, b) => { c.fillStyle = b.color; c.scale(1, Math.cos(b.age * 6 + b.seed)); c.fillRect(-b.size / 2, -b.size * .7, b.size, b.size * 1.4); },
    hearts: (c, b) => { c.scale(b.size / 11, b.size / 11); c.fillStyle = b.color; c.fill(heart); c.strokeStyle = "#4A2734"; c.lineWidth = 1; c.stroke(heart); },
    sparklers: (c, b) => { c.strokeStyle = b.color; c.lineWidth = 2.4; c.lineCap = "round"; c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = b.size * (.5 + .5 * Math.abs(Math.sin(b.age * 12 + i))); c.moveTo(Math.cos(a) * r * .35, Math.sin(a) * r * .35); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } c.stroke(); },
    snow: (c, b) => { c.fillStyle = "#fff"; c.beginPath(); c.arc(0, 0, b.size / 2, 0, 7); c.fill(); },
  };
  const launch = kind => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    const n = { confetti: 60, hearts: 16, sparklers: 10, snow: 60 }[kind];
    for (let i = 0; i < n; i++) {
      const b = { kind, age: -rnd(0, kind === "confetti" ? .25 : 1.6), seed: rnd(0, 7), color: COLORS[i % 6], spin: rnd(-4, 4), angle: rnd(0, 6) };
      if (kind === "confetti") Object.assign(b, { x: w / 2 + rnd(-.2, .2) * w, y: h * .62, vx: rnd(-.75, .75) * w, vy: rnd(-1.35, -.6) * h, g: 1.5 * h, size: rnd(7, 12), life: 3.2 });
      if (kind === "hearts") Object.assign(b, { x: rnd(.1, .9) * w, y: h + 20, vx: rnd(-12, 12), vy: rnd(-.42, -.26) * h, g: 0, size: rnd(11, 24), life: 4.4, color: i % 2 ? "#F06E45" : "#E0597A", spin: rnd(-.5, .5), angle: rnd(-.4, .4) });
      if (kind === "sparklers") Object.assign(b, { x: rnd(.12, .88) * w, y: rnd(.12, .7) * h, vx: 0, vy: 0, g: 0, size: rnd(18, 42), life: 1.7, color: i % 2 ? "#FFF2C4" : "#F5C542", spin: .6 });
      if (kind === "snow") Object.assign(b, { x: rnd(0, 1) * w, y: -10, vx: rnd(-14, 14), vy: rnd(.2, .42) * h, g: 0, size: rnd(4, 9), life: 5, spin: 0 });
      bits.push(b);
    }
    if (still) {
      // No motion: the effect lies on the video as one picture.
      bits = bits.slice(-n);
      bits.forEach(b => Object.assign(b, { age: .6, x: rnd(.06, .94) * w, y: rnd(.06, .8) * h }));
      fit().clearRect(0, 0, w, h); bits.forEach(stamp); bits = [];
      return;
    }
    if (!drawing) { drawing = true; last = performance.now(); requestAnimationFrame(draw); }
  };
  const fit = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight, k = Math.min(2, devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * k) || canvas.height !== Math.round(h * k)) { canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); }
    const c = canvas.getContext("2d");
    c.setTransform(k, 0, 0, k, 0, 0);
    return c;
  };
  const stamp = b => {
    const c = canvas.getContext("2d");
    c.save();
    c.globalAlpha = Math.max(0, Math.min(1, (b.life - b.age) / .6));
    c.translate(b.x, b.y); c.rotate(b.angle);
    paint[b.kind](c, b);
    c.restore();
  };
  const draw = t => {
    const dt = Math.min(.05, (t - last) / 1000), w = canvas.clientWidth, h = canvas.clientHeight, c = fit();
    last = t;
    c.clearRect(0, 0, w, h);
    if (still) bits = [];
    bits = bits.filter(b => b.age < b.life && b.y < h + 40);
    bits.forEach(b => {
      b.age += dt;
      if (b.age < 0) return;
      b.vy += b.g * dt; if (b.kind === "confetti") { b.vx *= 1 - 1.4 * dt; b.vy = Math.min(b.vy, h * .38); }
      b.x += (b.vx + (b.kind === "snow" || b.kind === "hearts" ? Math.sin(b.age * 2 + b.seed) * 16 : 0)) * dt; b.y += b.vy * dt; b.angle += b.spin * dt;
      stamp(b);
    });
    if (bits.length) requestAnimationFrame(draw); else { drawing = false; c.clearRect(0, 0, w, h); }
  };
  if (canvas) {
    $$(".pick[data-effect]").forEach(b => b.addEventListener("click", () => {
      launch(b.dataset.effect);
      // On a phone the video can be off the screen when an effect is tapped: show where it lands.
      const box = preview.getBoundingClientRect();
      if (box.bottom < 160) preview.scrollIntoView({ block: "center", behavior: still ? "auto" : "smooth" });
    }));
    if (!reduced && preview) near([preview], (el, on, done) => { if (on && !still) { setTimeout(() => { if (!still) launch("confetti"); }, 500); done(); } }, "0px", .7);
  }

  // The lines that follow the videos.
  const film = $(".movie video"), clip = $(".preview video"), lanes = $(".lanes"), time = $(".timeline__time span");
  const line = $(".player__line span"), left = $(".player__time");
  let ticking = false;
  const step = () => {
    ticking = false;
    if (film?.duration && !film.paused) {
      line.style.setProperty("--at", (film.currentTime / film.duration).toFixed(3));
      left.textContent = `0:${String(Math.max(0, Math.round(film.duration - film.currentTime))).padStart(2, "0")}`;
    }
    if (clip?.duration && !clip.paused) {
      lanes.style.setProperty("--at", (clip.currentTime / clip.duration).toFixed(3));
      time.textContent = `0:${String(5 + Math.floor(clip.currentTime)).padStart(2, "0")}`;
    }
    tick();
  };
  const tick = () => { if (!ticking && [film, clip].some(v => v && !v.paused && v.readyState > 2)) { ticking = true; requestAnimationFrame(step); } };
  [film, clip].forEach(v => v?.addEventListener("playing", tick));

  // 4. Calendar, mosaic, map.
  const wall = $(".wall"), views = $$(".views button");
  views.forEach(b => b.addEventListener("click", () => {
    only(views, b);
    wall.dataset.view = b.dataset.view;
    $$(".wall__phone img").forEach(i => { i.loading = "eager"; const on = i.dataset.view === b.dataset.view; i.classList.toggle("is-on", on); i.setAttribute("aria-hidden", String(!on)); });
  }));

  // 5 and 6. The photo slides into the vault; the pattern draws itself.
  const vault = $(".vault"), pattern = $(".tile__pattern");
  if (!reduced) {
    if (vault) { vault.classList.add("is-far"); near([vault], (el, on, done) => { if (on) { setTimeout(() => el.classList.remove("is-far"), 300); done(); } }, "0px", .5); }
    if (pattern) near([pattern], (el, on) => el.classList.toggle("is-drawing", on), "0px", .8);
  }
})();
