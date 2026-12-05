// Helpers shared by the page scripts. Loaded once per page, before the others; every other script attaches one
// function to `schemantic`, which Python calls with page.evaluate.
window.schemantic = (() => {
  const S = {};
  S.plate = () => document.getElementById("plate");
  // A box relative to the plate's top-left corner, as {l, t, r, b}.
  S.rel = (el, P = S.plate().getBoundingClientRect()) => {
    const r = el.getBoundingClientRect ? el.getBoundingClientRect() : el;
    return { l: r.left - P.left, t: r.top - P.top, r: r.right - P.left, b: r.bottom - P.top };
  };
  S.num = (v) => Number.parseFloat(v) || 0;
  S.r2 = (v) => Math.round(v * 100) / 100;
  S.esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  // Design tokens from tokens.css (and a theme), so visual values live in one place.
  S.token = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  S.px = (name) => Number.parseFloat(S.token(name));
  // A CSS colour as sRGB [r, g, b, a], or null when it is fully transparent or not a colour (an SVG fill of none).
  // Chromium reports rgb() for most colours but keeps oklch(), color-mix() and color() in their own syntax; those go
  // through a 1x1 canvas, which converts them to sRGB.
  let probe = null;
  S.rgba = (c) => {
    const s = (c || "").trim();
    const m = s.match(/^rgba?\(([^)]+)\)$/);
    let p;
    if (m) {
      p = m[1]
        .split(/[\s,/]+/)
        .filter(Boolean)
        .map(Number);
      if (p.length < 4) p.push(1);
    } else {
      if (!s || !CSS.supports("color", s)) return null;
      if (!probe) {
        const canvas = document.createElement("canvas");
        canvas.width = canvas.height = 1;
        probe = canvas.getContext("2d", { willReadFrequently: true });
      }
      probe.clearRect(0, 0, 1, 1);
      probe.fillStyle = s;
      probe.fillRect(0, 0, 1, 1);
      const d = probe.getImageData(0, 0, 1, 1).data;
      p = [d[0], d[1], d[2], d[3] / 255];
    }
    return p[3] === 0 ? null : p;
  };
  // Colour `top` composited over `bottom` (both [r, g, b, a]).
  S.over = (top, bottom) => {
    const a = top[3] + bottom[3] * (1 - top[3]);
    if (!a) return [0, 0, 0, 0];
    return [0, 1, 2].map((k) => (top[k] * top[3] + bottom[k] * bottom[3] * (1 - top[3])) / a).concat(a);
  };
  S.hex = (rgba) =>
    `#${rgba
      .slice(0, 3)
      .map((v) => Math.round(v).toString(16).padStart(2, "0"))
      .join("")}`;
  // A dash pattern fitted to a round-capped run through pts: whole dashes at both ends and at least two, so a
  // short async arrow reads as dashed, not solid or dotted. A round cap adds half the stroke width to each end of a
  // dash, so the drawn dash is that much shorter and the gap that much longer. Dots (dash under the width) stay.
  S.fitDash = (pattern, pts, width) => {
    const [d, g] = pattern.split(/\s+/).map(Number);
    if (!(d > width)) return pattern;
    let len = 0;
    for (let k = 1; k < pts.length; k++) len += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]);
    const n = Math.max(2, Math.round((len + g) / (d + g)));
    const unit = len / (n * d + (n - 1) * g);
    return `${S.r2(Math.max(d * unit - width, 0.5))} ${S.r2(g * unit + width)}`;
  };
  S.overlapArea = (a, b) =>
    Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t));
  S.hits = (a, b) => Math.min(a.r, b.r) - Math.max(a.l, b.l) > 0 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 0;
  // How often two routes (lists of points with straight, axis-aligned runs) cross at right angles. Touching at an
  // end, where two arrows meet the same box, is not a crossing.
  S.crossings = (a, b) => {
    const inside = (v, x, y) => v > Math.min(x, y) + 2 && v < Math.max(x, y) - 2;
    let n = 0;
    for (let i = 1; i < a.length; i++)
      for (let k = 1; k < b.length; k++) {
        const [p, q, u, v] = [a[i - 1], a[i], b[k - 1], b[k]];
        const across = (h, w) =>
          h[0][1] === h[1][1] &&
          w[0][0] === w[1][0] &&
          inside(w[0][0], h[0][0], h[1][0]) &&
          inside(h[0][1], w[0][1], w[1][1]);
        if (across([p, q], [u, v]) || across([u, v], [p, q])) n++;
      }
    return n;
  };
  return S;
})();
