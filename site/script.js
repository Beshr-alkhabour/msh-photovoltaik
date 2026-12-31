// MSH Photovoltaik
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Navigation
  const nav = $("#nav");
  const burger = $("#burger");
  const setNav = (open) => {
    nav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", String(open));
    document.body.classList.toggle("noscroll", open);
  };
  burger.addEventListener("click", () => setNav(!nav.classList.contains("open")));
  nav.addEventListener("click", (e) => { if (e.target.closest("a")) setNav(false); });

  const drops = $$(".drop");
  const setDrop = (drop, open) => {
    drops.forEach((d) => {
      const on = d === drop && open;
      d.classList.toggle("open", on);
      $("button", d).setAttribute("aria-expanded", String(on));
    });
  };
  drops.forEach((d) => {
    d.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") setDrop(d, true); });
    d.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") setDrop(d, false); });
    $("button", d).addEventListener("click", (e) => {
      // Mit der Maus ist das Menü schon offen, Tastatur und Touch schalten um
      if (e.detail === 0 || !matchMedia("(hover: hover)").matches) setDrop(d, !d.classList.contains("open"));
    });
    d.addEventListener("focusout", (e) => { if (!d.contains(e.relatedTarget)) setDrop(d, false); });
  });
  document.addEventListener("keydown", (e) => {
    if (e.key !== "Escape") return;
    setDrop(null, false);
    if (nav.classList.contains("open")) { setNav(false); burger.focus(); }
  });
  document.addEventListener("click", (e) => { if (!e.target.closest(".drop")) setDrop(null, false); });

  // Hero-Video läuft in Schleife, außer Bewegung ist reduziert
  const video = $("#heroVideo");
  if (video && calm) {
    video.removeAttribute("autoplay");
    video.pause();
  } else if (video) {
    // Außerhalb des Fensters pausieren, damit das Scrollen flüssig bleibt
    let seen = true;
    const play = () => { if (seen && video.paused) video.play().catch(() => {}); };
    new IntersectionObserver(([e]) => {
      seen = e.isIntersecting;
      if (seen) play(); else video.pause();
    }).observe(video);
    play();
    video.addEventListener("canplay", play);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) play(); });
  }

  // Sprunglinks auf derselben Seite gleiten, normales Scrollen bleibt unverändert
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href*="#"]');
    if (!a || a.pathname !== location.pathname || a.host !== location.host) return;
    const target = a.hash.length > 1 && document.getElementById(a.hash.slice(1));
    if (!target) return;
    e.preventDefault();
    target.scrollIntoView({ behavior: calm ? "auto" : "smooth" });
    history.pushState(null, "", a.hash);
    if (a.classList.contains("skip")) { target.tabIndex = -1; target.focus({ preventScroll: true }); }
  });

  // Strom fließt nur, solange das Haus zu sehen ist
  const live = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle("live", e.isIntersecting)));
  $$(".house").forEach((h) => live.observe(h));

  // Ablauf: Der Schritt in der Mitte des Fensters bestimmt den Bauzustand des Hauses
  const house = $(".build .house");
  const steps = $$(".build li");
  if (house && steps.length) {
    let queued = false;
    const update = () => {
      queued = false;
      const line = innerHeight * (innerWidth > 900 ? 0.55 : 0.72);
      const now = steps.filter((s) => s.getBoundingClientRect().top <= line).pop() || steps[0];
      if (house.dataset.step === now.dataset.s) return;
      house.dataset.step = now.dataset.s;
      steps.forEach((s) => s.classList.toggle("on", s === now));
    };
    const queue = () => { if (!queued) { queued = true; requestAnimationFrame(update); } };
    addEventListener("scroll", queue, { passive: true });
    addEventListener("resize", queue);
    update();
  }

  // Grafiken: mit und ohne Speicher
  $$(".graph .seg").forEach((seg) => seg.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    seg.closest(".graph").dataset.on = b.dataset.v;
    $$("button", seg).forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  }));

  // Anfrage: öffnet eine fertige E-Mail. Es gibt noch keinen Server, der Anfragen annimmt.
  const form = $("#form");
  const msg = $("#msg");
  const valid = {
    "f-name": (v) => v.length > 1,
    "f-ort": (v) => v.length > 1,
    "f-tel": (v) => /^[+\d][\d\s/()-]{5,}$/.test(v),
  };
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const bad = Object.keys(valid).map((id) => $("#" + id)).filter((f) => {
      const ok = valid[f.id](f.value.trim());
      f.setAttribute("aria-invalid", String(!ok));
      return !ok;
    });
    msg.classList.toggle("bad", bad.length > 0);
    if (bad.length) {
      msg.textContent = "Bitte prüfen Sie die rot markierten Felder.";
      bad[0].focus();
      return;
    }
    const d = new FormData(form);
    const body = `Vorhaben: ${d.get("vorhaben")}\nName: ${d.get("name")}\nPLZ/Ort: ${d.get("ort")}\nTelefon: ${d.get("tel")}\n\n${d.get("text")}`.trim();
    location.href = `mailto:${form.dataset.mail}?subject=${encodeURIComponent("Montageanfrage: " + d.get("vorhaben") + ", " + d.get("ort"))}&body=${encodeURIComponent(body)}`;
    msg.textContent = "Ihre Anfrage steht jetzt fertig in Ihrem E-Mail-Programm. Bitte dort noch auf Senden drücken. Öffnet sich nichts, rufen Sie uns einfach an.";
  });
  // Ohne Skript bleibt der Knopf gesperrt, damit keine Daten in der Adresszeile landen
  $("[type=submit]", form).disabled = false;
  form.addEventListener("input", (e) => e.target.removeAttribute("aria-invalid"));
})();
