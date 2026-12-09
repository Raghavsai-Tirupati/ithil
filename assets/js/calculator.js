// /ai-spend-calculator: everything runs in the browser. Nothing typed here is sent anywhere.
// Model (same assumptions as the cost section of our tool-calling study):
//   current spend     = requests x (input tokens x input price + output tokens x output price) / 1,000,000
//   small-model cost  = fixed monthly overhead + serving cost, where serving is a low-to-high range per
//                       million requests and never drops below one million requests' worth of capacity.
(() => {
  const form = document.getElementById('calc');
  if (!form) return;
  const $ = (id) => document.getElementById(id);
  const num = (id) => { const v = parseFloat($(id).value); return Number.isFinite(v) && v >= 0 ? v : 0; };
  const money = (n) => (n < 0 ? '−' : '') + '$' + Math.round(Math.abs(n)).toLocaleString('en-US');
  const range = (a, b, f) => { const x = f(a), y = f(b); return x === y ? x : x + ' to ' + y; };
  const pct = (n) => Math.round(n * 100) + '%';
  const money2 = (n) => '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const round2 = (n) => { const m = Math.pow(10, Math.max(0, Math.floor(Math.log10(Math.max(n, 1))) - 1)); return Math.round(n / m) * m; };
  let used = false;

  const breakEven = (perReq, overhead, serve) => {
    if (perReq <= 0) return Infinity;
    const flat = (overhead + serve) / perReq;            // while one million requests' worth of capacity is enough
    if (flat <= 1e6) return flat;
    const marginal = perReq - serve / 1e6;               // beyond that, serving scales with volume
    return marginal > 0 ? overhead / marginal : Infinity;
  };

  const update = () => {
    const req = num('req');
    const bill = num('bill');
    const tokenCost = req * (num('tin') * num('pin') + num('tout') * num('pout')) / 1e6;
    const cur = bill > 0 ? bill : tokenCost;
    const overhead = num('overhead');
    const sLo = Math.min(num('slo'), num('shi')), sHi = Math.max(num('slo'), num('shi'));
    const units = Math.max(1, req / 1e6);
    const lo = overhead + sLo * units, hi = overhead + sHi * units;
    const saveLo = cur - hi, saveHi = cur - lo;

    $('out-cur').firstChild.textContent = money(cur);
    $('out-cur-note').textContent = req > 0 ? money2(cur / req * 1000) + ' per 1,000 requests' + (bill > 0 ? ', from your bill' : ', from tokens and prices') : 'Enter your monthly requests';
    $('out-small').firstChild.textContent = range(lo, hi, money);
    $('out-save').firstChild.textContent = cur <= 0 ? '—' : saveHi <= 0 ? 'None' : (saveLo <= 0 ? 'Up to ' + money(saveHi) : range(saveLo, saveHi, money));
    $('out-save-note').textContent = cur > 0 && saveHi > 0
      ? (saveLo > 0 ? range(saveLo / cur, saveHi / cur, pct) + ' lower, modeled' : 'Up to ' + pct(saveHi / cur) + ' lower, modeled')
      : (cur <= 0 ? '' : 'Modeled small-model cost is above your current spend');

    const be = req > 0 ? breakEven(cur / req, overhead, (sLo + sHi) / 2) : Infinity;
    const beText = Number.isFinite(be)
      ? 'Break-even at your cost per request: about ' + round2(be).toLocaleString('en-US') + ' requests a month.'
      : 'At your cost per request, the modeled small model never breaks even.';
    let verdict;
    if (cur <= 0 || req <= 0) verdict = 'Enter your volume and what you pay to see the estimate.';
    else if (saveHi <= 0) verdict = 'Keep what you have. At this spend a self-hosted small model is modeled to cost more than your current API. Shorter prompts, prompt caching and a cheaper API tier are better levers here.';
    else if (saveLo <= 0 || saveLo / cur < 0.3) verdict = 'Borderline. The modeled saving depends on the overhead and serving assumptions, so it could be small or negative. An audit would replace those assumptions with numbers from your workload.';
    else verdict = 'Worth testing. The saving only counts if a small model holds your accuracy, and that is what the free audit measures on your own examples.';
    $('out-verdict').textContent = verdict;
    $('out-be').textContent = cur > 0 && req > 0 ? beText : '';
  };

  form.addEventListener('input', () => {
    update();
    if (!used) { used = true; try { window.va && window.va('event', { name: 'calculator_used' }); } catch (e) { /* ignore */ } }
  });
  form.addEventListener('submit', (e) => e.preventDefault());
  update();
})();
