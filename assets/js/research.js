// Research figures: tab switches and the cost slider. Content is in the HTML; this only toggles it.
document.querySelectorAll('[data-switch]').forEach((w) => {
  const btns = w.querySelectorAll(':scope > .seg button');
  btns.forEach((b) => b.addEventListener('click', () => {
    btns.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    w.querySelectorAll(':scope > [data-panel]').forEach((p) => { p.hidden = p.dataset.panel !== b.dataset.for; });
  }));
});
document.querySelectorAll('[data-calc]').forEach((w) => {
  const range = w.querySelector('input[type=range]');
  const out = w.querySelector('output');
  const money = (n) => (n >= 100 ? '$' + Math.round(n).toLocaleString('en-US') : '$' + n.toFixed(2));
  const update = () => {
    const reqs = Math.round(10 ** range.value / 1000) * 1000;
    out.textContent = reqs.toLocaleString('en-US');
    range.style.setProperty('--fill', ((range.value - range.min) / (range.max - range.min)) * 100 + '%');
    range.setAttribute('aria-valuetext', reqs.toLocaleString('en-US') + ' requests a month');
    w.querySelectorAll('[data-rate]').forEach((el) => { el.textContent = money(el.dataset.rate * reqs / 1000); });
  };
  range.addEventListener('input', update);
  update();
});
