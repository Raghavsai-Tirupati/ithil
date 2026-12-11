// Menu dropdown
(() => {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.getElementById('site-nav');
  if (!toggle || !nav) return;
  const setOpen = (open) => {
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  toggle.addEventListener('click', () => setOpen(!nav.classList.contains('is-open')));
  nav.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setOpen(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && nav.classList.contains('is-open')) { setOpen(false); toggle.focus(); }
  });
  document.addEventListener('click', (e) => {
    if (nav.classList.contains('is-open') && !nav.contains(e.target) && !toggle.contains(e.target)) setOpen(false);
  });
})();

// Home: draw the pilot flow in when it scrolls into view (CSS does the motion; only runs with .anim)
(() => {
  const flow = document.querySelector('.flow');
  if (!flow) return;
  if (!('IntersectionObserver' in window)) return flow.classList.add('is-in');
  const io = new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { flow.classList.add('is-in'); io.disconnect(); }
  }, { threshold: 0.35 });
  io.observe(flow);
})();

// Hero: each shooting star starts somewhere new, heading a new way, every time it comes round
(() => {
  const stars = document.querySelectorAll('.hero__sky b');
  if (!stars.length || !document.documentElement.classList.contains('anim')) return;
  const rand = (lo, hi) => lo + Math.random() * (hi - lo);
  const place = (el) => {
    // Direction of travel: down and to the left or right, never straight down or flat
    const deg = Math.random() < 0.5 ? rand(20, 55) : rand(125, 160);
    const rad = deg * Math.PI / 180, len = rand(220, 360);
    const goingRight = deg < 90;
    el.style.setProperty('--x', rand(goingRight ? 8 : 35, goingRight ? 65 : 92) + '%');
    el.style.setProperty('--y', rand(3, 22) + '%');
    el.style.setProperty('--w', rand(90, 150) + 'px');
    el.style.setProperty('--a', (deg + 180) + 'deg'); // bright head leads, tail trails behind
    el.style.setProperty('--dx', Math.cos(rad) * len + 'px');
    el.style.setProperty('--dy', Math.sin(rad) * len + 'px');
  };
  stars.forEach((el) => { place(el); el.addEventListener('animationiteration', () => place(el)); });
})();

// Analytics: every "Book your free audit" link carries data-cta="<where>". One event per click, so the
// Vercel Analytics funnel reads: audit_cta_click -> /audit page view -> audit_booking_success (-> /audit/booked).
document.addEventListener('click', (e) => {
  const a = e.target.closest && e.target.closest('[data-cta]');
  if (!a || !window.va) return;
  // Clicks made on /audit itself (jump to the calendar, email fallback) are not funnel entries.
  if (/^\/audit\/?$/.test(location.pathname)) return;
  window.va('event', { name: 'audit_cta_click', data: { location: a.dataset.cta, page: location.pathname } });
});
