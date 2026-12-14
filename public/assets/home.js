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
    v.play().catch(e => { if (e.name === "NotAllowedError" && !still) setStill(true); });
  };
  const setStill = on => { still = on; mark(); videos.forEach(play); dispatchEvent(new Event("mimo:motion")); };
  switches.forEach(b => b.addEventListener("click", () => setStill(!still)));
  reduce.addEventListener("change", e => setStill(e.matches));
  mark();
  near(videos.filter(v => v.dataset.poster), (v, on, done) => { if (on) { v.poster = v.dataset.poster; v.removeAttribute("data-poster"); done(); } }, "100% 0px");
  // Videos start once the page has loaded: on a slow connection they'd delay the first screen.
  // The editor's movie also plays while only its timeline is on the screen.
  const strip = $(".strip"), clip = $(".preview video"), parts = new Set();
  const start = () => near(strip ? [...videos, strip] : videos, (el, on) => {
    const v = el === strip ? clip : el;
    on ? parts.add(el) : parts.delete(el);
    parts.has(v) || (v === clip && parts.has(strip)) ? seen.add(v) : seen.delete(v);
    play(v);
  }, "0px", .25);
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

  // Each picture around the movie is a moment in it: it lights up while its moment plays, and a tap goes there.
  const film = $(".movie video"), timed = pieces.filter(p => p.dataset.at).sort((x, y) => x.dataset.at - y.dataset.at);
  const ensure = v => { if (v.dataset.src) { v.src = v.dataset.src; v.removeAttribute("data-src"); } };
  const seek = (v, t) => {
    ensure(v);
    const go = () => { v.currentTime = Math.max(0, Math.min(t, (v.duration || t + 1) - .05)); };
    if (v.readyState > 0) { go(); return; }
    v.addEventListener("loadedmetadata", go, { once: true });
    if (v.preload === "none") v.preload = "auto";
    v.load();
  };
  timed.forEach(p => p.addEventListener("click", () => { seek(film, +p.dataset.at + .05); if (still) setStill(false); }));
  const follow = t => {
    if (!film.duration) return;
    const now = timed.findLast?.(p => t >= +p.dataset.at), next = timed[timed.indexOf(now) + 1];
    // Between the hike and the rain friends play in the snow: they have no picture on the page.
    const on = now && t < Math.min(next ? +next.dataset.at : Infinity, +now.dataset.at + 1.6) ? now : null;
    timed.forEach(p => p.classList.toggle("is-playing", p === on && !still));
  };

  // 2. The visitor's own time and day; the photo starts soft and opens on a tap, or by itself.
  const lang = root.lang || "en", now = new Date();
  const write = (kind, options) => $$(`[data-now="${kind}"]`).forEach(el => { try { el.textContent = new Intl.DateTimeFormat(lang, options).format(now); } catch (e) { /* the example stays */ } });
  // Chrome has no dates for these languages and would answer in English: the days are here, the clock has 24 hours.
  const days = {
    be: "нядзеля панядзелак аўторак серада чацвер пятніца субота",
    hy: "կիրակի երկուշաբթի երեքշաբթի չորեքշաբթի հինգշաբթի ուրբաթ շաբաթ",
    ka: "კვირა ორშაბათი სამშაბათი ოთხშაბათი ხუთშაბათი პარასკევი შაბათი",
    kk: "жексенбі дүйсенбі сейсенбі сәрсенбі бейсенбі жұма сенбі"
  }[lang];
  write("time", { hour: "numeric", minute: "2-digit", ...(days && { hourCycle: "h23" }) });
  if (days) $$('[data-now="day"]').forEach(el => { el.textContent = days.split(" ")[now.getDay()]; });
  else write("day", { weekday: "long" });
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

  // The app's own effects (OverlayArt.swift), piece by piece: the same numbers, colours and seeds, so what falls here
  // falls the same way in a movie. A round lasts three seconds and fades over its last half second.
  const ROUND = 3;
  const seeded = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const FESTIVE = ["#F06E45", "#F4C542", "#8FB8DE", "#9CC8A4", "#F2A5B5", "#FBF6EF", "#B49AD6"];
  const SPARKS = ["#FFD14D", "#FF7A52", "#FF8CB3", "#73C7FF", "#FFFAEB", "#C7A6FF", "#66EBB8"];
  const GOLD = ["#FFDB73", "#FFF5C7", "#FFAD4D"], PINKS = ["#ED5C78", "#FF99B3", "#F06E45", "#FAC7D4"];
  const TAU = Math.PI * 2, dot = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
  const heart = (c, s) => {
    c.beginPath(); c.moveTo(0, s * .38); c.bezierCurveTo(-s * .22, s * .2, -s * .5, s * .08, -s * .5, -s * .08);
    c.arc(-s * .25, -s * .08, s * .25, Math.PI, TAU); c.arc(s * .25, -s * .08, s * .25, Math.PI, TAU);
    c.bezierCurveTo(s * .5, s * .08, s * .22, s * .2, 0, s * .38); c.closePath(); c.fill();
  };
  const EFFECTS = {
    confetti(c, t, w, h, u, r) {
      for (let i = 0; i < 140; i++) {
        const x0 = r(), delay = r() * .9, speed = .32 + r() * .25, spin = (r() - .5) * 9, sway = r() * 6.28, colour = FESTIVE[r() * 7 | 0];
        const round = r() < .3, pw = (5 + r() * 4) * u, ph = (9 + r() * 6) * u;
        if (t < delay) continue;
        const a = (t - delay) % (1.25 / speed);
        c.save();
        c.translate((x0 + .03 * Math.sin(a * 2.2 + sway)) * w, (-.08 + speed * a) * h); c.rotate(spin * a); c.scale(1, Math.abs(Math.cos(a * 3 + sway)) * .8 + .2);
        c.fillStyle = colour;
        if (round) dot(c, 0, 0, pw / 2); else c.fillRect(-pw / 2, -ph / 2, pw, ph);
        c.restore();
      }
    },
    fireworks(c, t, w, h, u, r) {
      const every = .55, life = 1.5, alpha = c.globalAlpha;
      c.lineCap = "round";
      for (let n = 0; n <= t / every; n++) {
        const x = (.18 + r() * .64) * w, y = (.12 + r() * .42) * h, one = SPARKS[r() * 7 | 0], two = SPARKS[r() * 7 | 0], radius = (85 + r() * 55) * u;
        const age = t - n * every;
        if (age > life) continue;
        const p = age / life, reach = radius * (1 - (1 - p) ** 3), drop = 34 * u * p * p;
        if (p < .18) { c.globalAlpha = alpha * .9 * (1 - p / .18); c.fillStyle = "#fff"; dot(c, x, y, (1 - p / .18) * 26 * u); }
        c.globalAlpha = alpha * (1 - p * p); c.lineWidth = 3.4 * u;
        for (let i = 0; i < 22; i++) {
          const a = i / 22 * TAU + n, l = i % 2 ? .82 : 1, dx = Math.cos(a) * reach * l, dy = Math.sin(a) * reach * l;
          c.strokeStyle = c.fillStyle = i % 2 ? two : one;
          c.beginPath(); c.moveTo(x + dx * .62, y + dy * .62 + drop * .6); c.lineTo(x + dx, y + dy + drop); c.stroke();
          dot(c, x + dx, y + dy + drop, 3 * u);
        }
      }
    },
    sparklers(c, t, w, h, u, r, seed) {
      const alpha = c.globalAlpha;
      c.lineCap = "round";
      for (let n = 0; n < 3; n++) {
        const x = (.2 + .3 * n + (r() - .5) * .12) * w, y = (.2 + r() * .38) * h, age = t - n * .35;
        if (age < 0) continue;
        const f = seeded(seed + n * 977 + Math.floor(age * 24) * 7919);
        c.globalAlpha = alpha * .3; c.fillStyle = "#FFE699"; dot(c, x, y, 16 * u); c.globalAlpha = alpha;
        for (let i = 0; i < 26; i++) {
          const a = f() * TAU, l = (16 + f() * 46) * u, tx = x + Math.cos(a) * l, ty = y + Math.sin(a) * l;
          c.strokeStyle = c.fillStyle = GOLD[f() * 3 | 0]; c.lineWidth = 1.6 * u;
          c.beginPath(); c.moveTo(x + Math.cos(a) * 5 * u, y + Math.sin(a) * 5 * u); c.lineTo(tx, ty); c.stroke();
          if (f() < .3) dot(c, tx, ty, 2.2 * u);
        }
        c.fillStyle = "#fff"; dot(c, x, y, 4.5 * u);
        const d = seeded(seed + n * 31);
        for (let i = 0; i < 12; i++) {
          const dx = (d() - .5) * 70 * u, fall = (age + i * .11) % 1.3;
          if (fall >= age + .001) continue;
          c.globalAlpha = alpha * (1 - fall / 1.3); c.fillStyle = GOLD[i % 3]; dot(c, x + dx * fall, y + 10 * u + fall * fall * 140 * u, 1.8 * u);
        }
        c.globalAlpha = alpha;
      }
    },
    snow(c, t, w, h, u, r) {
      const alpha = c.globalAlpha * Math.min(t / .4, 1);
      c.fillStyle = "#fff";
      for (let i = 0; i < 170; i++) {
        const x0 = r(), y0 = r(), speed = .07 + r() * .1, phase = r() * 6.28, radius = (1.4 + r() * 3.4) * u;
        c.globalAlpha = alpha * (.55 + r() * .45);
        dot(c, (x0 + .025 * Math.sin(t * 1.3 + phase)) * w, ((y0 * 1.1 + speed * t) % 1.1 - .05) * h, radius);
      }
    },
    hearts(c, t, w, h, u, r) {
      c.globalAlpha *= Math.min(t / .4, 1);
      for (let i = 0; i < 34; i++) {
        const x0 = r(), y0 = r(), speed = .12 + r() * .1, phase = r() * 6.28, side = (12 + r() * 14) * u, colour = PINKS[r() * 4 | 0];
        c.save();
        c.translate((x0 + .04 * Math.sin(t * 1.8 + phase)) * w, ((y0 * 1.15 + speed * t) % 1.15 - .08) * h); c.rotate(.35 * Math.sin(t * 1.5 + phase));
        c.fillStyle = colour; heart(c, side);
        c.restore();
      }
    },
  };
  const MID = { confetti: 1.3, snow: 1.6, hearts: 1.6, fireworks: .8, sparklers: .8 };   // where a still picture catches it
  const fit = el => {
    const w = el.clientWidth, h = el.clientHeight, k = Math.min(2, devicePixelRatio || 1);
    if (el.width !== Math.round(w * k) || el.height !== Math.round(h * k)) { el.width = Math.round(w * k); el.height = Math.round(h * k); }
    const c = el.getContext("2d");
    c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, w, h);
    return c;
  };
  // One effect, `t` seconds into it.
  const paint = (c, kind, t, w, h, unit, seed) => {
    c.save();
    c.globalAlpha = Math.min(1, Math.max(0, (ROUND - t) / .5));
    EFFECTS[kind](c, t, w, h, unit, seeded(seed), seed);
    c.restore();
  };

  // The tiles: each effect caught mid-way; under the pointer it plays.
  const tiles = $$(".fx");
  const tile = (b, t = MID[b.dataset.effect]) => { const el = $("canvas", b), w = el.clientWidth, h = el.clientHeight; if (w) paint(fit(el), b.dataset.effect, t, w, h, Math.min(w, h) / 330, 7); };
  if (tiles.length && "ResizeObserver" in window) { const ro = new ResizeObserver(es => es.forEach(e => tile(e.target))); tiles.forEach(b => ro.observe(b)); }
  tiles.forEach(b => b.addEventListener("pointerenter", e => {
    if (still || e.pointerType === "touch") return;
    const from = performance.now() - MID[b.dataset.effect] * 1000;
    const frame = now => { if (!b.matches(":hover") || still) { tile(b); return; } tile(b, (now - from) / 1000 % ROUND); requestAnimationFrame(frame); };
    requestAnimationFrame(frame);
  }));

  // The whole movie plays: eleven moments, with text and effects where their lanes are. Times in seconds.
  const lanes = $(".lanes"), time = $(".timeline__time span"), LENGTH = 24;
  const STARTS = [0, 2, 5, 6.5, 9.5, 11, 13.5, 15.5, 17.5, 19.5, 21];
  const shots = $$(".lanes > img"), titles = $$(".preview__title[data-from]"), yours = $(".lanes__yours");
  const NAMES = { confetti: "★", fireworks: "✦", sparklers: "✺", snow: "❄", hearts: "♥" };
  let overlays = [{ kind: "confetti", from: 6.5, seed: 5 }, { kind: "hearts", from: 11, seed: 9 }], lastTime = -1, stamp = 0;
  // currentTime moves in steps in some browsers; between them the clock runs on.
  const clock = () => {
    const t = clip.currentTime, now = performance.now();
    if (t !== lastTime) { lastTime = t; stamp = now; }
    return clip.paused ? t : Math.min(LENGTH, t + Math.min(.12, (now - stamp) / 1000));
  };
  const show = (t, caught) => {
    const w = canvas.clientWidth, h = canvas.clientHeight, c = fit(canvas);
    // In a stopped movie an effect you just put in is caught mid-way, so there is something to see.
    overlays.forEach(p => { const age = p === caught ? MID[p.kind] : t - p.from; if (age >= 0 && age < ROUND) paint(c, p.kind, age, w, h, Math.min(w, h) / 402 * 1.25, p.seed); });
    titles.forEach(p => { p.hidden = !(t >= +p.dataset.from && t < +p.dataset.to); });
    const n = STARTS.findLastIndex ? STARTS.findLastIndex(s => t >= s) : STARTS.filter(s => t >= s).length - 1;
    shots.forEach((i, k) => i.classList.toggle("is-now", k === n));
    lanes.style.setProperty("--at", (t / LENGTH).toFixed(4));
    time.textContent = `0:${String(Math.min(LENGTH, Math.floor(t + .05))).padStart(2, "0")}`;
  };
  const chip = p => {
    const el = document.createElement("span");
    el.className = `lane lane--yours lane--${p.kind}`;
    el.textContent = `${NAMES[p.kind]} ${$(`.fx[data-effect="${p.kind}"] .fx__name`).textContent}`;
    el.style.left = `${p.from / LENGTH * 100}%`; el.style.width = `${ROUND / LENGTH * 100}%`;
    return el;
  };
  if (canvas && clip) {
    tiles.forEach(b => b.addEventListener("click", () => {
      const from = Math.min(clock(), LENGTH - ROUND), p = { kind: b.dataset.effect, from, seed: 1 + Math.random() * 1e6 | 0, yours: true };
      // It lands at the playhead for three seconds, as in the app; one that was there makes room.
      overlays = overlays.filter(x => !x.yours || Math.abs(x.from - from) >= ROUND).concat(p);
      yours.replaceChildren(...overlays.filter(x => x.yours).map(chip));
      if (clip.currentTime > from + .1) seek(clip, from);
      show(from, clip.paused ? p : null);
      // On a phone the video can be off the screen when an effect is tapped: show where it lands.
      const box = preview.getBoundingClientRect();
      if (box.bottom < 260) preview.scrollIntoView({ block: "center", behavior: still ? "auto" : "smooth" });
    }));
    // A tap or a drag on the timeline moves the playhead.
    let held = false;
    const to = e => { const box = lanes.getBoundingClientRect(); seek(clip, Math.max(0, Math.min(1, (e.clientX - box.left) / box.width)) * LENGTH); };
    lanes.addEventListener("pointerdown", e => { held = e.pointerType === "mouse"; if (held) { lanes.setPointerCapture(e.pointerId); e.preventDefault(); to(e); } });
    lanes.addEventListener("pointermove", e => { if (held) to(e); });
    lanes.addEventListener("pointerup", () => { held = false; });
    lanes.addEventListener("click", e => { if (e.pointerType !== "mouse") to(e); });
    clip.addEventListener("seeked", () => { if (clip.paused) show(clip.currentTime); });
    if ("ResizeObserver" in window) new ResizeObserver(() => { if (clip.paused) show(clip.currentTime); }).observe(canvas);
    show(0);
    if (strip && !reduced) { strip.classList.add("is-far"); near([strip], (el, on, done) => { if (on) { el.classList.remove("is-far"); done(); } }, "0px", .5); }
  }

  // The lines that follow the videos.
  const line = $(".player__line span"), left = $(".player__time");
  let ticking = false;
  const step = () => {
    ticking = false;
    if (film?.duration && !film.paused) {
      line.style.setProperty("--at", (film.currentTime / film.duration).toFixed(3));
      left.textContent = `0:${String(Math.max(0, Math.round(film.duration - film.currentTime))).padStart(2, "0")}`;
      follow(film.currentTime);
    }
    if (clip && !clip.paused) show(clock());
    tick();
  };
  const tick = () => { if (!ticking && [film, clip].some(v => v && !v.paused && v.readyState > 2)) { ticking = true; requestAnimationFrame(step); } };
  [film, clip].forEach(v => v?.addEventListener("playing", tick));
  addEventListener("mimo:motion", () => { if (still) timed.forEach(p => p.classList.remove("is-playing")); });

  // 4. Calendar, mosaic, map.
  const wall = $(".wall"), views = $$(".views button");
  views.forEach(b => b.addEventListener("click", () => {
    only(views, b);
    wall.dataset.view = b.dataset.view;
    $$(".wall__phone img").forEach(i => { i.loading = "eager"; const on = i.dataset.view === b.dataset.view; i.classList.toggle("is-on", on); i.setAttribute("aria-hidden", String(!on)); });
  }));

  // 5. The vault: an ordinary diary; a shake; the pattern draws itself over the blurred app; only then it opens.
  const vault = $(".vault"), again = $(".vault__again"), pattern = $(".tile__pattern");
  if (vault && again) {
    let timers = [];
    const stage = name => { vault.dataset.stage = name; };
    const run = () => {
      timers.forEach(clearTimeout);
      if (still) { stage("open"); return; }
      stage("shut"); again.hidden = true;
      timers = [["shake", 1300], ["pad", 2250], ["draw", 2800], ["open", 4300]].map(([name, at]) => setTimeout(() => stage(name), at));
      timers.push(setTimeout(() => { again.hidden = false; }, 5600));
    };
    again.addEventListener("click", run);
    $(".vault__phone", vault).addEventListener("click", () => { if (!again.hidden) run(); });
    if (!reduced) { stage("shut"); near([vault], (el, on, done) => { if (on) { run(); done(); } }, "0px", .6); }
    addEventListener("mimo:motion", () => { if (still) { timers.forEach(clearTimeout); stage("open"); } else again.hidden = false; });
  }
  // 6. The pattern on its card.
  if (pattern && !reduced) near([pattern], (el, on) => el.classList.toggle("is-drawing", on), "0px", .8);
})();
