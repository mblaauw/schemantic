// Rail cards placed by layer. A card in a rail (a panel beside several layers) may name the layer it concerns; it
// then sits level with that layer's cards, so the rail reads across. Cards without a layer follow the one before
// at the usual gap. A card that cannot reach its layer (the cards above it take the space) is marked for lint, and a
// rail whose cards would no longer fit keeps its even spread. Runs after fit, before routing; no panel changes size.
schemantic.rails = () => {
  for (const list of document.querySelectorAll("#plate .spread .blocks > .cards")) {
    const cards = [...list.children];
    if (!cards.some((c) => c.dataset.layer)) continue;
    const r = list.getBoundingClientRect();
    const gap = Number.parseFloat(getComputedStyle(list).rowGap) || 0;
    const h = cards.map((c) => c.getBoundingClientRect().height);
    const y = [];
    let at = r.top;
    cards.forEach((c, i) => {
      const layer = c.dataset.layer
        ? document.querySelector(`#plate [data-id="${CSS.escape(c.dataset.layer)}"]`)
        : null;
      const level = layer ? (layer.querySelector('[data-kind="card"]') || layer).getBoundingClientRect().top : at;
      y[i] = Math.max(level, at);
      if (layer && y[i] > level + 1) c.dataset.layerMissed = "";
      at = y[i] + h[i] + gap;
    });
    if (at - gap > r.bottom + 0.5) {
      for (const c of cards) if (c.dataset.layer) c.dataset.layerMissed = "";
      continue;
    }
    list.style.alignContent = "start";
    let prev = r.top;
    cards.forEach((c, i) => {
      c.style.marginTop = `${Math.max(0, y[i] - prev - (i ? gap : 0))}px`;
      prev = y[i] + h[i];
    });
  }
};

// A rail card level with its layer says so: a dotted guide across the gutter between them, so the space between rail
// cards reads as alignment, not as a hole. Drawn after routing, and only where no connector or label runs near it, so
// a guide never doubles an arrow. Returns the number of guides drawn.
schemantic.guides = (segs) => {
  const S = schemantic;
  const plate = S.plate();
  const P = plate.getBoundingClientRect();
  const { r2 } = S;
  const clear = S.px("--arrow-gap");
  const near = 10;
  const busy = [];
  for (const s of segs || []) {
    for (let k = 1; k < s.points.length; k++) {
      const [a, b] = [s.points[k - 1], s.points[k]];
      busy.push({ l: Math.min(a[0], b[0]), r: Math.max(a[0], b[0]), t: Math.min(a[1], b[1]), b: Math.max(a[1], b[1]) });
    }
    if (s.label?.box) busy.push(s.label.box);
  }
  const items = [];
  for (const c of plate.querySelectorAll(".spread .blocks > .cards > [data-layer]:not([data-layer-missed])")) {
    const layer = plate.querySelector(`[data-kind="panel"][data-id="${CSS.escape(c.dataset.layer)}"]`);
    const rail = c.closest('[data-kind="panel"]');
    if (!layer || !rail) continue;
    const [cr, lr, rr] = [S.rel(c, P), S.rel(layer, P), S.rel(rail, P)];
    const first = layer.querySelector('[data-kind="card"]');
    const fh = first ? S.rel(first, P).b - S.rel(first, P).t : cr.b - cr.t;
    const y = cr.t + Math.min(cr.b - cr.t, fh) / 2;
    const [x1, x2] = rr.r <= lr.l ? [rr.r + clear, lr.l - clear] : [lr.r + clear, rr.l - clear];
    if (x2 - x1 < 16) continue;
    const zone = { l: x1, r: x2, t: y - near, b: y + near };
    if (
      busy.some(
        (b) => Math.min(b.r, zone.r) - Math.max(b.l, zone.l) >= 0 && Math.min(b.b, zone.b) - Math.max(b.t, zone.t) >= 0,
      )
    )
      continue;
    items.push(
      `<line x1="${r2(x1)}" y1="${r2(y)}" x2="${r2(x2)}" y2="${r2(y)}" stroke="${S.token("--guide")}" stroke-width="${S.px("--guide-width")}" stroke-linecap="round" stroke-dasharray="${S.token("--dash-guide")}"/>`,
    );
  }
  if (!items.length) return 0;
  const ov = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  ov.setAttribute("data-raw-svg", "");
  ov.setAttribute("width", P.width);
  ov.setAttribute("height", P.height);
  ov.style.cssText = "position:absolute;left:0;top:0;pointer-events:none;overflow:visible";
  ov.innerHTML = `<g id="guides" inkscape:label="guides">${items.join("")}</g>`;
  plate.appendChild(ov);
  return items.length;
};
