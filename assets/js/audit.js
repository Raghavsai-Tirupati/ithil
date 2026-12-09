// /audit: Cal.com inline booking embed, plus the analytics events that measure click-to-booking drop-off.
// The booking link comes from data-cal-link on #booker (set by CAL_LINK in tools/build.py).
(() => {
  const box = document.getElementById('booker');
  if (!box) return;
  const link = box.dataset.calLink || '';
  const ns = box.dataset.calNs || 'ai-spend-audit';
  const fallback = document.getElementById('booker-fallback');
  const track = (name, data) => { try { window.va && window.va('event', data ? { name, data } : { name }); } catch (e) { /* analytics must never break booking */ } };
  const showFallback = (reason) => {
    box.classList.add('is-fallback');
    if (fallback) fallback.hidden = false;
    track('audit_calendar_failed', { reason });
  };

  // Until the real Cal.com link replaces the placeholder, show the email fallback rather than a broken calendar.
  if (!link || link.indexOf('ITHIL-USERNAME') !== -1) return showFallback('placeholder');

  // ---- Cal.com official inline embed snippet (the loader appends embed.js itself, so it loads async) ----
  (function (C, A, L) { let p = function (a, ar) { a.q.push(ar); }; let d = C.document; C.Cal = C.Cal || function () { let cal = C.Cal; let ar = arguments; if (!cal.loaded) { cal.ns = {}; cal.q = cal.q || []; d.head.appendChild(d.createElement("script")).src = A; cal.loaded = true; } if (ar[0] === L) { const api = function () { p(api, arguments); }; const namespace = ar[1]; api.q = api.q || []; if (typeof namespace === "string") { cal.ns[namespace] = cal.ns[namespace] || api; p(cal.ns[namespace], ar); p(cal, ["initNamespace", namespace]); } else p(cal, ar); return; } p(cal, ar); }; })(window, "https://app.cal.com/embed/embed.js", "init");
  Cal("init", ns, { origin: "https://app.cal.com" });
  Cal.ns[ns]("inline", {
    elementOrSelector: "#cal-audit",
    config: { layout: "month_view", theme: "dark" },
    calLink: link,
  });
  Cal.ns[ns]("ui", { theme: "dark", hideEventTypeDetails: false, layout: "month_view", cssVarsPerTheme: { dark: { "cal-brand": "#d9ebee" } } });
  // ---- end of Cal.com snippet ----

  let ready = false, booked = false;
  Cal.ns[ns]("on", { action: "linkReady", callback: () => { ready = true; box.classList.add('is-ready'); track('audit_calendar_loaded'); } });
  Cal.ns[ns]("on", { action: "linkFailed", callback: () => showFallback('link_failed') });
  // Booking succeeded: record it, then move to the confirmation page so it also counts as a page view
  // (page views work on every Vercel plan; custom events need Pro).
  Cal.ns[ns]("on", { action: "bookingSuccessfulV2", callback: () => {
    if (booked) return;
    booked = true;
    track('audit_booking_success');
    setTimeout(() => { window.location.assign('/audit/booked'); }, 1800);
  } });
  // If nothing has loaded after 15 seconds (blocked script, offline), offer email as well as the calendar.
  setTimeout(() => { if (!ready && !booked && fallback && fallback.hidden) { fallback.hidden = false; track('audit_calendar_failed', { reason: 'timeout' }); } }, 15000);
})();
