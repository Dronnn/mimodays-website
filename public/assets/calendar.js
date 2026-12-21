// The 365-day calendar on the photo a day guide (loaded only there): prompts come from the month lists on the page.
(() => {
  const calendar = document.querySelector(".year-cal");
  if (calendar) {
    const monthsBox = calendar.querySelector(".year-cal__months");
    const panel = calendar.querySelector(".year-cal__panel");
    const labelEl = calendar.querySelector(".year-cal__label");
    const dateEl = calendar.querySelector(".year-cal__date");
    const promptEl = calendar.querySelector(".year-cal__prompt");
    const tip = calendar.querySelector(".year-cal__tip");
    const header = document.querySelector(".site-header");
    const setCalTop = () => {
      const h = header ? header.getBoundingClientRect().height : 0;
      calendar.style.setProperty("--cal-top", `${Math.round(h + 8)}px`);
    };
    setCalTop();
    if (header && window.ResizeObserver) new ResizeObserver(setCalTop).observe(header);
    else addEventListener("resize", setCalTop);
    const lang = document.documentElement.lang || "en";
    const todayLabel = labelEl.textContent;
    const hoverable = matchMedia("(hover: hover)");
    const YEAR = 2027;
    const fmt = options => {
      try { return new Intl.DateTimeFormat(lang, options); } catch (e) { return new Intl.DateTimeFormat(undefined, options); }
    };
    const monthFmt = fmt({ month: "long" });
    const dayFmt = fmt({ day: "numeric", month: "long" });
    const fullFmt = fmt({ weekday: "long", day: "numeric", month: "long", year: "numeric" });
    const weekdayFmt = fmt({ weekday: "narrow" });
    const shortFmt = fmt({ weekday: "short" });
    const ids = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"];
    const seasons = ["winter", "winter", "spring", "spring", "spring", "summer", "summer", "summer", "autumn", "autumn", "autumn", "winter"];
    const week = Array.from({ length: 7 }, (_, i) => new Date(YEAR, 0, 4 + i));
    const short = week.map(d => shortFmt.format(d));
    // "пн вт ср" reads better than "П В С"; where the short names are longer, one letter fits the cells.
    const initials = short.every(s => s.length <= 2) ? short : week.map(d => weekdayFmt.format(d));
    const prompts = ids.map(id => {
      const heading = document.getElementById(id);
      if (!heading) return [];
      for (let el = heading.nextElementSibling; el; el = el.nextElementSibling) {
        if (el.tagName === "OL") return Array.from(el.querySelectorAll(":scope > li"), li => li.textContent.trim());
        if (/^H[12]$/.test(el.tagName)) break;
      }
      return [];
    });
    const showTip = button => {
      const m = +button.dataset.month, d = +button.dataset.day;
      tip.textContent = prompts[m][d - 1] || "";
      tip.hidden = false;
      const calRect = calendar.getBoundingClientRect();
      const btnRect = button.getBoundingClientRect();
      const w = tip.offsetWidth, h = tip.offsetHeight;
      const maxLeft = Math.max(8, calendar.clientWidth - w - 8);
      const left = Math.min(Math.max(8, btnRect.left - calRect.left + btnRect.width / 2 - w / 2), maxLeft);
      let top = btnRect.top - calRect.top - h - 8;
      if (top < 0) top = btnRect.bottom - calRect.top + 8;
      tip.style.left = `${left}px`;
      tip.style.top = `${top}px`;
    };
    const hideTip = () => { tip.hidden = true; };
    const buttons = new Map();
    const keyOf = (m, d) => `${m}-${d}`;
    ids.forEach((_, m) => {
      const card = document.createElement("div");
      card.className = `year-cal__month cut year-cal__month--${seasons[m]}`;
      card.dataset.radius = "22";
      card.dataset.amp = "3";
      const name = document.createElement("h3");
      name.className = "year-cal__month-name";
      name.textContent = monthFmt.format(new Date(YEAR, m, 1));
      card.appendChild(name);
      const weekdays = document.createElement("div");
      weekdays.className = "year-cal__weekdays";
      weekdays.setAttribute("aria-hidden", "true");
      initials.forEach(text => {
        const span = document.createElement("span");
        span.textContent = text;
        weekdays.appendChild(span);
      });
      card.appendChild(weekdays);
      const days = document.createElement("div");
      days.className = "year-cal__days";
      const first = (new Date(YEAR, m, 1).getDay() + 6) % 7;
      for (let i = 0; i < first; i++) {
        const empty = document.createElement("span");
        empty.className = "year-cal__empty";
        empty.setAttribute("aria-hidden", "true");
        days.appendChild(empty);
      }
      const count = new Date(YEAR, m + 1, 0).getDate();
      for (let d = 1; d <= count; d++) {
        const prompt = prompts[m][d - 1] || "";
        const button = document.createElement("button");
        button.type = "button";
        button.className = "year-cal__day";
        button.textContent = String(d);
        button.dataset.month = String(m);
        button.dataset.day = String(d);
        button.setAttribute("aria-label", `${fullFmt.format(new Date(YEAR, m, d))}: ${prompt}`);
        button.addEventListener("click", () => select(button));
        button.addEventListener("mouseenter", () => { if (hoverable.matches) showTip(button); });
        button.addEventListener("mouseleave", hideTip);
        buttons.set(keyOf(m, d), button);
        days.appendChild(button);
      }
      card.appendChild(days);
      monthsBox.appendChild(card);
    });
    (window.mimoDrawCuts || (() => {}))(monthsBox);

    const localDate = () => {
      const now = new Date();
      const m = now.getMonth();
      const count = new Date(YEAR, m + 1, 0).getDate();
      return { m, d: Math.min(now.getDate(), count) };
    };
    let today = localDate();
    let selected = null;
    const showPanel = (m, d) => {
      const text = dayFmt.format(new Date(YEAR, m, d));
      const isToday = m === today.m && d === today.d;
      labelEl.textContent = isToday ? todayLabel : text;
      panel.classList.toggle("is-picked", !isToday);
      dateEl.textContent = text;
      promptEl.textContent = prompts[m][d - 1] || "";
    };
    const select = button => {
      const m = +button.dataset.month, d = +button.dataset.day;
      selected = keyOf(m, d);
      buttons.forEach(b => b.classList.toggle("is-selected", b === button));
      showPanel(m, d);
    };
    const markToday = () => {
      const key = keyOf(today.m, today.d);
      buttons.forEach((b, k) => b.classList.toggle("is-today", k === key));
    };
    const refreshToday = () => {
      const next = localDate();
      if (next.m === today.m && next.d === today.d) return;
      today = next;
      markToday();
      if (selected === null) showPanel(today.m, today.d);
      else {
        const [m, d] = selected.split("-").map(Number);
        showPanel(m, d);
      }
    };
    markToday();
    showPanel(today.m, today.d);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) refreshToday(); });
    addEventListener("resize", hideTip);
  }
})();
