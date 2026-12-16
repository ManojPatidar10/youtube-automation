/* Hand-drawn line icons (48x48 grid). Original artwork: no icon library, no stock assets.
   Studio.icon(name, {stroke}) returns an <svg> that inherits currentColor. */
(function () {
  'use strict';
  const { sv } = Studio;
  const P = {
    phone: '<rect x="14" y="4" width="20" height="40" rx="5"/><path d="M21 10h6"/><circle cx="24" cy="37.5" r="1.2"/>',
    bank: '<path d="M6 18 24 7l18 11Z"/><path d="M12 23v10M20 23v10M28 23v10M36 23v10"/><path d="M8 34h32M5 40h38"/>',
    hub: '<circle cx="24" cy="24" r="6"/><circle cx="24" cy="6.5" r="3.5"/><circle cx="41.5" cy="24" r="3.5"/><circle cx="24" cy="41.5" r="3.5"/><circle cx="6.5" cy="24" r="3.5"/><path d="M24 10v8M38 24h-8M24 38v-8M10 24h8"/>',
    shop: '<path d="M8 18 11 8h26l3 10"/><path d="M8 18a4 4 0 0 0 8 0 4 4 0 0 0 8 0 4 4 0 0 0 8 0 4 4 0 0 0 8 0"/><path d="M11 25v15h26V25"/><path d="M20 40V30h8v10"/>',
    lock: '<rect x="12" y="21" width="24" height="19" rx="4"/><path d="M17 21v-6a7 7 0 0 1 14 0v6"/><circle cx="24" cy="30.5" r="1.6"/>',
    check: '<path d="M9 25.5 19.5 36 39 13"/>',
    cross: '<path d="M12 12 36 36M36 12 12 36"/>',
    arrow: '<path d="M7 24h33M28 12l12 12-12 12"/>',
    rupee: '<path d="M14 10h21M14 18h21M14 10h7c9 0 9 16 0 16h-7l15 14"/>',
    user: '<circle cx="24" cy="16" r="7"/><path d="M10 41a14 14 0 0 1 28 0"/>',
    server: '<rect x="8" y="8" width="32" height="13" rx="3"/><rect x="8" y="27" width="32" height="13" rx="3"/><path d="M14 14.5h2M14 33.5h2M22 14.5h12M22 33.5h12"/>',
    doc: '<path d="M12 5h16l8 8v30H12Z"/><path d="M28 5v8h8M18 22h12M18 29h12M18 36h8"/>',
    globe: '<circle cx="24" cy="24" r="18"/><path d="M6 24h36M24 6c-9 9-9 27 0 36M24 6c9 9 9 27 0 36"/>',
    bolt: '<path d="M27 4 10 27h12l-2 17 18-24H25Z"/>',
    clock: '<circle cx="24" cy="24" r="18"/><path d="M24 13v11l8 5"/>',
    pin: '<path d="M24 44S9 29.5 9 19a15 15 0 0 1 30 0c0 10.500-15 25-15 25Z"/><circle cx="24" cy="19" r="5"/>',
  };
  Studio.icon = function (name, opts = {}) {
    const el = sv('svg', { viewBox: '0 0 48 48', fill: 'none', stroke: opts.color || 'currentColor', 'stroke-width': opts.stroke || 3.2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    el.innerHTML = P[name] || P.doc;
    return el;
  };
  Studio.iconNames = Object.keys(P);
})();
