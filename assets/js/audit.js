// /audit: Calendly inline booking embed, plus the analytics events that measure click-to-booking drop-off.
// The booking link comes from data-booking-url on #booker (set by BOOKING_URL in tools/build.py).
(() => {
  const box = document.getElementById('booker');
  if (!box) return;
  const url = box.dataset.bookingUrl || '';
  const frame = document.getElementById('booking-audit');
  const fallback = document.getElementById('booker-fallback');
  const track = (name, data) => { try { window.va && window.va('event', data ? { name, data } : { name }); } catch (e) { /* analytics must never break booking */ } };
  const showFallback = (reason) => {
    box.classList.add('is-fallback');
    if (fallback) fallback.hidden = false;
    track('audit_calendar_failed', { reason });
  };

  // Until the real Calendly link replaces the placeholder, show the email fallback rather than a broken calendar.
  if (!url || url.indexOf('ITHIL-USERNAME') !== -1 || !frame) return showFallback('placeholder');

  // The page above already explains the call, so open straight on the calendar.
  // Match the site's dark theme. Calendly takes colours as hex without the leading #.
  const css = getComputedStyle(document.documentElement);
  const hex = (name, fallbackHex) => {
    const v = css.getPropertyValue(name).trim().replace('#', '');
    return /^[0-9a-f]{6}$/i.test(v) ? v : fallbackHex;
  };
  const src = url + (url.indexOf('?') === -1 ? '?' : '&') +
    'hide_gdpr_banner=1&hide_event_type_details=1&hide_landing_page_details=1&background_color=' + hex('--deep', '0c1b21') +
    '&text_color=' + hex('--moon', 'd9ebee') + '&primary_color=' + hex('--teal', '8fc0c8');

  // Calendly's official inline widget: load widget.js async, then mount into the frame.
  let ready = false, booked = false;
  const script = document.createElement('script');
  script.src = 'https://assets.calendly.com/assets/external/widget.js';
  script.async = true;
  script.onload = () => {
    if (!window.Calendly) return showFallback('script_failed');
    window.Calendly.initInlineWidget({ url: src, parentElement: frame, resize: true });
  };
  script.onerror = () => showFallback('script_failed');
  document.head.appendChild(script);

  // Calendly reports progress with postMessage from its own origin.
  window.addEventListener('message', (e) => {
    if (e.origin !== 'https://calendly.com' || !e.data || typeof e.data.event !== 'string') return;
    if (e.data.event === 'calendly.event_type_viewed' && !ready) {
      ready = true;
      box.classList.add('is-ready');
      track('audit_calendar_loaded');
    }
    // Booking succeeded: record it, then move to the confirmation page so it also counts as a page view
    // (page views work on every Vercel plan; custom events need Pro).
    if (e.data.event === 'calendly.event_scheduled' && !booked) {
      booked = true;
      track('audit_booking_success');
      setTimeout(() => { window.location.assign('/audit/booked'); }, 1800);
    }
  });

  // If nothing has loaded after 15 seconds (blocked script, offline), offer email as well as the calendar.
  setTimeout(() => { if (!ready && !booked && fallback && fallback.hidden) { fallback.hidden = false; track('audit_calendar_failed', { reason: 'timeout' }); } }, 15000);
})();
