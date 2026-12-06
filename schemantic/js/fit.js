// Set the canvas height before anything is measured. fit: the plate takes its content height, rounded up to 8 px
// (a slide keeps at least `minHeight`, handled as fixed). fixed: the preset height; the surplus goes evenly to the
// row gutters and the gap above the footer, capped per gap, and what is left stays under the footer, never inside a
// panel.
const EVEN_ROW_PX = 36;
const CARD_GROW = 0.3;
const EVEN_LEFT_PX = 32;

schemantic.fit = ({ mode, height, gaps, cap, minHeight, even, level }) => {
  const plate = schemantic.plate();
  // Cards joined inside their panel get gaps an arrow fits in, but only in the direction the arrows run: rows joined
  // only sideways keep the ordinary gap between them, which would otherwise read as a hole.
  for (const grid of plate.querySelectorAll(".cards[data-links]")) {
    const top = (id) => grid.querySelector(`:scope > [data-id="${CSS.escape(id)}"]`)?.getBoundingClientRect().top;
    const across = JSON.parse(grid.dataset.links).some(([a, b]) => Math.abs(top(a) - top(b)) > 2);
    if (!across) grid.style.rowGap = "8px";
  }
  // A last row that does not fill the grid leaves a hole beside its last card: that card takes the rest of the row. Cards
  // a layout places itself (a column, a row) stay where they are, and so do grids whose rows must line up.
  for (const grid of plate.querySelectorAll(".blk.cards:not([data-keep])")) {
    const cards = [...grid.children].filter((el) => el.classList.contains("card"));
    if (cards.some((c) => c.style.gridColumn || c.style.gridRow)) continue;
    const columns = getComputedStyle(grid)
      .gridTemplateColumns.split(/\s+/)
      .filter((w) => parseFloat(w) > 0).length;
    const over = cards.length % columns;
    if (over) cards[cards.length - 1].style.gridColumn = `span ${columns - over + 1}`;
  }
  // A panel a little shorter than the tallest beside it ends in a hole of its own: its cards take up the difference, when
  // that adds little to each row. A much shorter panel stays as it is, and lint says so, unless the layout's rows read as
  // one line (level): there every panel ends with its row.
  const rowmates = [...plate.querySelectorAll("#body > .panel:not(.spread), .spoke-row > .panel")];
  const box = (el) => el.getBoundingClientRect();
  const tallest = rowmates.map((p) =>
    Math.max(
      ...rowmates
        .filter((o) => o.parentElement === p.parentElement && Math.abs(box(o).top - box(p).top) < 2)
        .map((o) => box(o).bottom),
    ),
  );
  rowmates.forEach((p, i) => {
    if (!even) return;
    if (p.querySelector(".chips-bottom")) return;
    if (level) {
      if (tallest[i] - box(p).bottom > 1) p.classList.add("evened");
      return;
    }
    const grid = p.querySelector(":scope > .pb > .blocks > .cards");
    if (!grid) return;
    // Each card's row, read before any card changes size (a taller card moves the ones below it).
    const cards = [...grid.children].filter((el) => el.dataset.kind === "card");
    const at = cards.map((el) => Math.round(box(el).top));
    const tops = [...new Set(at)].sort((a, b) => a - b);
    const rows = tops.map((t) => Math.max(...cards.filter((_, c) => at[c] === t).map((el) => box(el).height)));
    if (!rows.length) return;
    const surplus = tallest[i] - box(p).bottom;
    if (surplus > EVEN_ROW_PX * rows.length) return;
    // A quadrant's cell fills its row whatever it holds, and centres each card on its text: its cards take it all.
    // So does a panel already as tall as its row: there is nothing to share out.
    if (p.classList.contains("cell") || surplus <= 1) {
      p.classList.add("evened");
      return;
    }
    // The frame ends level with its row; each row of cards grows by at most 30% of its own height, since a card
    // taller than its text reads as a hole. What is left stays under the cards, inside the frame, when it is little;
    // else the panel ends with its content, and lint names the space beside it.
    const grow = surplus / rows.length;
    const grown = rows.map((h) => Math.min(grow, h * CARD_GROW));
    if (surplus - grown.reduce((a, b) => a + b, 0) > EVEN_LEFT_PX) return;
    cards.forEach((el, c) => {
      const r = tops.indexOf(at[c]);
      el.style.minHeight = `${rows[r] + grown[r]}px`;
    });
    grid.dataset.grown = "";
    p.classList.add("evened");
  });
  plate.style.height = "auto";
  const natural = plate.getBoundingClientRect().height;
  if (mode === "fit" && natural >= minHeight) {
    const h = Math.ceil(natural / 8) * 8;
    plate.style.height = `${h}px`;
    return h;
  }
  if (mode === "fit") height = minHeight;
  const surplus = height - natural;
  if (surplus > 0 && gaps > 0) plate.style.setProperty("--gap-extra", `${Math.min(surplus / gaps, cap)}px`);
  plate.style.height = `${height}px`;
  return height;
};
