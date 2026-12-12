// Home: fits the painted sea to its box and makes the sun's reflection glint on the water.
// Inlined into the page by tools/lab.py so the scene is framed before the first paint.
(function () {
  var el = document.getElementById('ithil-sea');
  if (!el) return;
  var svgs = el.querySelectorAll('svg'), glints = el.querySelectorAll('[data-g]');
  var N = 16, HORIZON = 180, BOTTOM = 470, SUN = 806, lines = [];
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
  var step = 12, box = '', t = 0;

  // The scene is 500 units tall; how much of its width shows depends on the box. The sun sits
  // two thirds across on wide screens and in the middle on narrow ones.
  function fit() {
    var b = el.getBoundingClientRect();
    if (!(b.width > 0 && b.height > 0)) return false;
    var w = Math.max(300, Math.min(3600, 500 * b.width / b.height));
    var x0 = SUN - (0.5 + 0.17 * Math.max(0, Math.min(1, (w - 500) / 700))) * w;
    var next = x0.toFixed(1) + ' -30 ' + w.toFixed(1) + ' 500';
    if (next !== box) {
      box = next; step = w > 1500 ? 18 : 12;
      for (var i = 0; i < svgs.length; i++) svgs[i].setAttribute('viewBox', box);
    }
    return b.bottom > 0 && b.top < (window.innerHeight || 1e5);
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
  function draw() {
    for (var i = 1; i < N && i <= glints.length; i++) {
      var L = lines[i];
      var breathe = 0.5 + 0.5 * Math.sin(t * L.g1 + L.g2);
      var half = (8 + 92 * Math.pow(L.s, 1.15)) * (0.42 + 0.58 * breathe);
      var cx = SUN + (2 + 11 * L.s) * Math.sin(t * 0.5 + i * 1.7);
      var d = curve(L, cx - half, cx + half);
      var flick = Math.sin(t * 0.63 + i * 2.1);
      if (flick > 0.1 && i > 2) {
        var gx = cx + L.side * (half + 7 + 12 * L.s), gl = (5 + 34 * L.s) * flick;
        d += curve(L, Math.min(gx, gx + L.side * gl), Math.max(gx, gx + L.side * gl));
      }
      glints[i - 1].setAttribute('d', d);
    }
  }
  fit(); draw();
  window.addEventListener('resize', function () { fit(); draw(); });
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var t0 = -1, skip = false;
  function tick(now) {
    if (t0 < 0) t0 = now;
    skip = !skip;  // about 30 frames a second is plenty for slow water
    if (!skip && fit()) { t = (now - t0) / 1000; draw(); }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
