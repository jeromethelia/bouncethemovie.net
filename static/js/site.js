(() => {
  // Mobile menu
  const toggle = document.querySelector(".menu-toggle");
  if (toggle) toggle.addEventListener("click", () => {
    const open = document.body.classList.toggle("menu-open");
    toggle.setAttribute("aria-expanded", open);
  });
  document.querySelectorAll(".nav a").forEach((a) => a.addEventListener("click", () => document.body.classList.remove("menu-open")));

  // Header shrinks once you scroll
  const header = document.querySelector(".site-header");
  const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 40);
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // Homepage: highlight the menu item of the section on screen
  const sections = [...document.querySelectorAll(".home .index-section")];
  if (sections.length && "IntersectionObserver" in window) {
    const links = [...document.querySelectorAll(".nav a[data-section]")];
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) links.forEach((l) => l.classList.toggle("active", l.dataset.section === en.target.id));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach((s) => io.observe(s));
  }

  // News slideshow with thumbnail strip
  document.querySelectorAll(".slideshow").forEach((ss) => {
    const slides = [...ss.querySelectorAll(".slide")], thumbs = [...ss.querySelectorAll(".thumbs button")];
    let i = 0;
    const go = (n) => {
      slides[i].classList.remove("on"); thumbs[i].classList.remove("on");
      i = (n + slides.length) % slides.length;
      slides[i].classList.add("on"); thumbs[i].classList.add("on");
    };
    ss.querySelector(".ss-prev").onclick = () => go(i - 1);
    ss.querySelector(".ss-next").onclick = () => go(i + 1);
    thumbs.forEach((t, n) => (t.onclick = () => go(n)));
  });

  // Lightbox for the gallery
  const lb = document.querySelector(".lightbox");
  if (!lb) return;
  const stage = lb.querySelector(".lb-stage");
  let group = [], idx = 0;
  const show = () => {
    const img = new Image();
    img.src = group[idx].dataset.full;
    img.alt = group[idx].querySelector("img")?.alt || "";
    stage.replaceChildren(img);
  };
  const close = () => { lb.hidden = true; stage.innerHTML = ""; document.body.style.overflow = ""; };
  const step = (d) => { idx = (idx + d + group.length) % group.length; show(); };
  document.addEventListener("click", (e) => {
    const tile = e.target.closest(".lb-group .tile");
    if (!tile) return;
    e.preventDefault();
    group = [...tile.closest(".lb-group").querySelectorAll(".tile")];
    idx = group.indexOf(tile);
    lb.hidden = false; document.body.style.overflow = "hidden"; show();
  });
  lb.querySelector(".lb-close").onclick = close;
  lb.querySelector(".lb-prev").onclick = () => step(-1);
  lb.querySelector(".lb-next").onclick = () => step(1);
  lb.addEventListener("click", (e) => { if (e.target === lb || e.target === stage) close(); });
  document.addEventListener("keydown", (e) => {
    if (lb.hidden) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowLeft") step(-1);
    if (e.key === "ArrowRight") step(1);
  });
  let x0 = null;
  lb.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
    x0 = null;
  });
})();
