// Home: the painted sea, the sun's reflection on it, and the switch between night and day.
// Night is the sun half set on the right. Day is the sun high on the left: pressing the switch
// lifts it out of the water, swings it over the headline and brings the daylight up; pressing
// again sets it. Inlined into the page by tools/lab.py so the scene is framed before the first paint.
(function () {
  var root = document.querySelector('.page--home'), el = document.getElementById('ithil-sea');
  if (!root || !el) return;
  function $(id) { return document.getElementById(id); }
  var h1 = $('ithil-h1'), sub = $('ithil-sub'), btn = $('ithil-mode');
  var dawn = $('ithil-dawn'), daySky = $('ithil-day'), box = $('ithil-sunbox'), sun = $('ithil-sun'), disc = $('ithil-disc');
  var glowN = $('ithil-glow-night'), glowD = $('ithil-glow-day'), sunN = $('ithil-sun-night'), sunD = $('ithil-sun-day');
  var seaN = $('ithil-sea-night'), seaD = $('ithil-sea-day'), glN = $('ithil-glints-night'), glD = $('ithil-glints-day');
  var iconSun = $('ithil-icon-sun'), iconMoon = $('ithil-icon-moon');
  var svgs = el.querySelectorAll('svg'), pathsN = glN.querySelectorAll('path'), pathsD = glD.querySelectorAll('path');

  var N = 16, HORIZON = 180, BOTTOM = 470, SUN = 806, DURATION = 1.625, lines = [];
  function hash(n) { var v = Math.sin(n * 127.1) * 43758.5453; return v - Math.floor(v); }
  for (var i = 0; i < N; i++) {
    var s = i / (N - 1);
    lines.push({
      s: s,
      y: HORIZON + (BOTTOM - HORIZON - 18) * Math.pow(s, 1.75),
      amp: 0.45 + 8.5 * Math.pow(s, 1.2),
      k1: 6.2832 / (110 + 240 * s), k2: 6.2832 / (70 + 130 * s), k3: 6.2832 / (300 + 500 * s),
      p1: 6.2832 * hash(i + 1), p2: 6.2832 * hash(i + 21), p3: 6.2832 * hash(i + 41),
      w1: 0.95 - 0.3 * s, w2: -0.62 - 0.2 * hash(i + 61), w3: 0.33,
      g1: 0.8 + 0.5 * hash(i + 81), g2: 6.2832 * hash(i + 101), side: i % 2 ? 1 : -1
    });
  }
  var calm = !!window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var saved = null;
  try { saved = window.localStorage.getItem('ithil-mode'); } catch (e) {}
  // u runs from 0 (night) to 1 (day); target is where it is heading
  var u = saved === 'day' ? 1 : 0, target = u, t = 0, step = 12, boxNow = '', vx = 0, vw = 1, geo = null, stale = true;

  // The scene is 500 units tall; how much of its width shows depends on the box. The setting sun sits
  // two thirds across on wide screens and in the middle on narrow ones.
  function fit() {
    var b = el.getBoundingClientRect();
    if (!(b.width > 0 && b.height > 0)) return false;
    var w = Math.max(300, Math.min(3600, 500 * b.width / b.height));
    var x0 = SUN - (0.5 + 0.17 * Math.max(0, Math.min(1, (w - 500) / 700))) * w;
    var next = x0.toFixed(1) + ' -30 ' + w.toFixed(1) + ' 500';
    if (next !== boxNow) {
      boxNow = next; vx = x0; vw = w; step = w > 1500 ? 18 : 12; stale = true;
      for (var i = 0; i < svgs.length; i++) svgs[i].setAttribute('viewBox', boxNow);
    }
    if (stale) path(b);
    return b.bottom > 0 && b.top < (window.innerHeight || 1e5);
  }

  // Where the sun sets, in page pixels, and the curve it climbs: straight up out of the water, over the
  // words, and down beside them on the left. The curve is lifted until it clears the words, if there is room.
  function path(b) {
    var R = root.getBoundingClientRect(), T = h1.getBoundingClientRect(), U = sub ? sub.getBoundingClientRect() : T;
    var k = Math.max(b.width / vw, b.height / 500);
    var mx = b.left - R.left + b.width / 2, by = b.bottom - R.top;
    var sx = mx + (SUN - (vx + vw / 2)) * k, sy = by - 284 * k, hz = by - 289 * k;
    var rd = 35.2 * k, rn = 44 * k, gap = Math.max(40, 0.045 * R.width);
    var ex = T.left - R.left - gap - rd, ey = T.top - R.top + T.height / 2;
    if (ex < rd + 24) { ex = Math.max(rd + 24, 0.2 * R.width); ey = T.top - R.top - rd - 18; }
    if (ex > sx - 60) ex = sx - 60;
    ey = Math.max(rd + 12, Math.min(ey, sy - 80));
    var bx0 = Math.min(T.left, U.left) - R.left - 8, bx1 = Math.max(T.right, U.right) - R.left + 8, by0 = T.top - R.top - 8, by1 = U.bottom - R.top + 8;
    var x2 = ex + 0.45 * (sx - ex);
    function at(yc, f) {
      var m = 1 - f, a0 = m * m * m, a1 = 3 * m * m * f, a2 = 3 * m * f * f, a3 = f * f * f;
      return [a0 * sx + a1 * sx + a2 * x2 + a3 * ex, a0 * sy + a1 * yc + a2 * yc + a3 * ey];
    }
    function clear(yc) {
      for (var j = 1; j < 40; j++) {
        var pt = at(yc, j / 40);
        if (pt[1] < rn + 6) return false;
        var nx = Math.max(bx0, Math.min(pt[0], bx1)), ny = Math.max(by0, Math.min(pt[1], by1));
        if ((pt[0] - nx) * (pt[0] - nx) + (pt[1] - ny) * (pt[1] - ny) < rn * rn) return false;
      }
      return true;
    }
    var yc0 = ey - 0.35 * (sy - ey), yc = yc0;
    for (var tries = 0; tries < 60 && !clear(yc); tries++) yc -= 12;
    if (!clear(yc)) yc = yc0;
    geo = { k: k, sx: sx, sy: sy, ex: ex, ey: ey, x2: x2, yc: yc, mx: mx };
    stale = false;
    // sizes that only change with the window
    box.style.height = hz.toFixed(1) + 'px';
    size(glowN, 400 * k); size(glowD, 560 * k); size(sunN, 120 * k); size(sunD, 120 * k);
  }
  function size(node, px) {
    node.style.width = node.style.height = px.toFixed(1) + 'px';
    node.style.left = node.style.top = (-px / 2).toFixed(1) + 'px';
  }

  function waveY(L, x) {
    return L.y + L.amp * (0.58 * Math.sin(x * L.k1 + L.p1 - L.w1 * t) + 0.36 * Math.sin(x * L.k2 + L.p2 - L.w2 * t) + 0.3 * Math.sin(x * L.k3 + L.p3 - L.w3 * t));
  }
  function curve(L, x0, x1) {
    var q = [[x0, waveY(L, x0)]], i, n;
    for (var gx = Math.ceil((x0 + 24) / step) * step - 24; gx < x1 - 3; gx += step) { if (gx > x0 + 3) q.push([gx, waveY(L, gx)]); }
    q.push([x1, waveY(L, x1)]);
    n = q.length - 1;
    var d = 'M' + q[0][0].toFixed(1) + ' ' + q[0][1].toFixed(1);
    for (i = 0; i < n; i++) {
      var a = q[Math.max(i - 1, 0)], b = q[i], c = q[i + 1], e = q[Math.min(i + 2, n)];
      d += 'C' + (b[0] + (c[0] - a[0]) / 6).toFixed(1) + ' ' + (b[1] + (c[1] - a[1]) / 6).toFixed(1) + ' ' + (c[0] - (e[0] - b[0]) / 6).toFixed(1) + ' ' + (c[1] - (e[1] - b[1]) / 6).toFixed(1) + ' ' + c[0].toFixed(1) + ' ' + c[1].toFixed(1);
    }
    return d;
  }
  function ss(a, b, x) { var v = Math.max(0, Math.min(1, (x - a) / (b - a))); return v * v * (3 - 2 * v); }
  function mix(c1, c2, m) { return 'rgb(' + Math.round(c1[0] + (c2[0] - c1[0]) * m) + ', ' + Math.round(c1[1] + (c2[1] - c1[1]) * m) + ', ' + Math.round(c1[2] + (c2[2] - c1[2]) * m) + ')'; }
  // a layer that will be needed is never fully transparent, so the browser has it painted before it fades in
  function show(node, v) { node.style.opacity = Math.max(0.004, Math.min(1, v)).toFixed(3); }

  var shown = -1;
  function draw() {
    if (!geo) return;
    var g = geo, k = g.k, p = 0.5 - 0.5 * Math.cos(Math.PI * u);
    var m = 1 - p, b0 = m * m * m, b1 = 3 * m * m * p, b2 = 3 * m * p * p, b3 = p * p * p;
    var sunX = b0 * g.sx + b1 * g.sx + b2 * g.x2 + b3 * g.ex, sunY = b0 * g.sy + b1 * g.yc + b2 * g.yc + b3 * g.ey;
    sun.style.transform = 'translate3d(' + sunX.toFixed(1) + 'px, ' + sunY.toFixed(1) + 'px, 0)';
    if (p !== shown) {   // everything that only depends on the time of day
      shown = p;
      var ink = ss(0.56, 0.76, p), water = ss(0.3, 0.92, p);
      root.style.setProperty('--text', mix([237, 234, 227], [28, 28, 28], ink));
      root.style.setProperty('--muted', mix([169, 167, 160], [88, 86, 80], ink));
      root.style.setProperty('--inv', ink.toFixed(3));
      show(dawn, ss(0.02, 0.45, p)); show(daySky, ss(0.42, 0.95, p));
      disc.style.transform = 'scale(' + (1 - 0.2 * p).toFixed(3) + ')';
      show(glowN, 1 - ss(0.1, 0.55, p)); show(glowD, ss(0.18, 0.75, p));
      show(sunN, 1 - ss(0.25, 0.75, p)); show(sunD, ss(0.12, 0.6, p));
      show(seaN, 1 - water); show(seaD, water);
      glN.setAttribute('opacity', (1 - ss(0.35, 0.8, p)).toFixed(3));
      glD.setAttribute('opacity', ss(0.45, 0.9, p).toFixed(3));
      if (iconSun) { iconSun.setAttribute('opacity', (1 - ink).toFixed(3)); iconMoon.setAttribute('opacity', ink.toFixed(3)); }
    }
    // the reflection lies on the water under the sun, wherever the sun is; by day it is whiter, wider and starts farther out
    var under = vx + vw / 2 + (sunX - g.mx) / k;
    for (var i = 1; i < N && i <= pathsN.length; i++) {
      var L = lines[i];
      var breathe = 0.5 + 0.5 * Math.sin(t * L.g1 + L.g2);
      var reach = 1 - p * (1 - ss(0.06, 0.4, L.s));
      var half = (8 + 92 * Math.pow(L.s, 1.15)) * (0.42 + 0.58 * breathe) * (1 + 0.9 * p) * reach;
      var cx = under + (2 + 11 * L.s) * Math.sin(t * 0.5 + i * 1.7), d = 'M0 0';
      if (half > 1.5) {
        d = curve(L, cx - half, cx + half);
        var flick = Math.sin(t * 0.63 + i * 2.1);
        if (flick > 0.1 - 0.5 * p && i > 2) {
          var gx = cx + L.side * (half + 7 + 12 * L.s), gl = (5 + 34 * L.s) * Math.max(0.1, flick + 0.3 * p);
          d += curve(L, Math.min(gx, gx + L.side * gl), Math.max(gx, gx + L.side * gl));
        }
      }
      pathsN[i - 1].setAttribute('d', d);
      pathsD[i - 1].setAttribute('d', d);
    }
  }

  function label() {
    if (!btn) return;
    var day = target > 0.5;
    btn.setAttribute('aria-pressed', day ? 'true' : 'false');
    btn.setAttribute('aria-label', day ? 'Switch to night' : 'Switch to day');
  }
  function refit() { stale = true; fit(); draw(); }
  fit(); draw(); label();
  window.addEventListener('resize', refit);
  // the headline changes size once its font arrives, and the sun's resting place hangs off it
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(refit);
  if (btn) {
    btn.hidden = false;
    btn.addEventListener('click', function () {
      target = target > 0.5 ? 0 : 1;
      try { window.localStorage.setItem('ithil-mode', target > 0.5 ? 'day' : 'night'); } catch (e) {}
      if (calm) u = target;
      label(); refit();
    });
  }
  if (calm) return;
  var t0 = -1, last = 0, skip = false;
  function tick(now) {
    if (t0 < 0) t0 = now;
    var dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    last = now;
    var moving = u !== target;
    if (moving) u = target > u ? Math.min(target, u + dt / DURATION) : Math.max(target, u - dt / DURATION);
    skip = !skip;  // about 30 frames a second is plenty for slow water; the sunrise runs at full rate
    if ((moving || !skip) && (fit() || moving)) { t = (now - t0) / 1000; draw(); }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
