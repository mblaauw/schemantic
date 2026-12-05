# Lint findings and their fixes

Generated from `schemantic/findings.py` by `python -m schemantic docs`; edit the table there.

Every finding names an element id (`gateway`, `services.card2`, `flows/3`, `footer.open_questions`). A check's `hint`, the first fix to try, comes with its first finding and in the report's `summary`, one line per check with its count, errors first. Fix it in the spec. Errors block delivery; warnings are judgement calls that usually mean "add substance".

## Spec checks (no browser)

| check | means | fix |
| --- | --- | --- |
| `yaml` | the file is missing, is not valid YAML (the detail gives line and column) or holds no mapping | fix the file; quote strings that contain `: ` or start with a special character |
| `placeholder` | text a starter left (`schemantic new`): a string that starts with `TODO:`, or a ref that is only `<source>: TODO` | write what the sources say in its place, or drop the field or element; the id is its path |
| `text-char` | text holds a control character (often pasted from a PDF or Word), which an SVG cannot carry | delete the character, or replace it with a space; the id is the path to the text |
| `schema` | a field is missing, misspelled, too long or of the wrong type | the `id` is the path to the field; shorten text or correct the key |
| `id` | two panels share an id, two cards share an id, or a card id equals a panel id or a card's automatic id | rename one; the detail names both places |
| `archetype` | `schemantic new` names an archetype there is no starter for | use one of the names in the detail; `references/archetypes.md` says when to use each |
| `layout` | layout keys do not fit the archetype, a panel is placed twice or not at all, an area is not a rectangle, widths/heights do not match the grid, or `footer.columns` does not match the footer panels | follow the detail; every panel id appears in the layout exactly once |
| `budget` | more than 5 columns | split the plate or merge panels |
| `pattern` | a matrix or table row has the wrong number of cells, or a metric has no source | one cell per column; a metric gets `refs`, or `assumed: <why>` |
| `rating` | a card's `rating` has no source, or the plate does not say what its ratings mean | give the card `rating_ref`, or `assumed: <why>`; give the plate `rating_means` |
| `flow` | a flow names an id that does not exist, connects an element to itself outside a state-machine, or connects a card to its own panel | use a panel id, or give the card an `id`; connect two different boxes |
| `orphan` | no flow reaches a panel or any of its cards on a plate whose other panels connect (warning; roadmap lanes and layer-cake rails are exempt) | add the flow the sources describe, or one they imply with `assumed: <why>`; with no basis at all, never invent one to clear this: leave the warning and say why in your reply, make the relation an open question, or drop the panel if it does not serve the message |
| `story` | a story names an id that does not exist, or no flow runs from one of its steps to the next; or a story is checked but not drawn, so the reader does not see it (warning) | add the flow between the two steps the detail names, card to card when the route goes through cards (give both cards an id); if the sources name no such step, the story claims too much. Give a story the title names `draw: true`; a plate draws two |
| `route-end` | a route stops short of what it is about: a story through a panel that holds cards, an arrow labelled with a card's name that ends on the panel around it, or a card the title or subtitle names that no arrow reaches, or that no drawn route passes (warning) | give the cards ids and run the arrow to the card it is about; if the sources speak of the whole panel, say so in the label without a card's name. A card the title names belongs on a drawn route: draw a second story through it, or take it out of the title |
| `series` | parts of one series disagree: numbering, `of`, language, what arrows mean, or one thing drawn in two colours (people in one part, a platform component in another) | make the parts agree: one language, and the same role for a thing wherever it appears (a panel's role, or the role of the panel a card sits in); arrows may mean different things per part when that is true, said in each subtitle |
| `canvas` | `part` without `of` (or the reverse), `part` larger than `of`, or a theme file that does not exist | give both, with `1 ≤ part ≤ of`; check the theme path (relative to the spec) |
| `legend-off` | `footer.legend: none` on a plate that marks something as assumed | keep the legend (`legend: auto`), or find a source for the assumption |
| `role` | a panel role is neither built in nor defined by the theme, or the theme gives it no legend label in the plate's language | use platform, data, external or actor, or define the role and its label in the theme |
| `slide-budget` | a slide (canvas.profile: slide) holds more than 5 panels or 18 cards (warning) | make it two slides, each with its own message, or cut the cards the message does not need |
| `role-fit` | a panel's colour says people but its cards look like systems, or the reverse, or it mixes both (warning) | give the panel the role of what it holds (actor for people and teams, platform, data or external for systems), or split people and systems into two panels |
| `focus` | more than one panel or card has `focus: true` | keep focus on the one element the title is about |
| `flows-mean` | the plate has flows but no `flows_mean` (warning) | say what an arrow means: data, request, dependency, control or sequence |
| `timeline` | on a roadmap, an arrow ends at an item that starts before the item it comes from, so it reads back in time (warning) | point each arrow from what comes first to what builds on it, and say `flows_mean: sequence` |
| `traceability` | the spec declares `sources`, and a card, arrow, status or warning has no source and is not marked `assumed`; a ref names an undeclared source; a ref's quote is not in the file a source's `path` names; or more than a third of the cards and arrows are assumed (warning) | add `refs: ["<source id>: <path or quote>"]` from the inventory (`status_ref` for a status); what the sources do not say gets `assumed: <why>`, which the plate shows, or becomes an open question |
| `brief-only` | the brief admits an assumption about who runs a thing (external, platform, outside the team's control) that the plate shows as a panel's colour, unmarked (warning) | give that panel `assumed: <why>`, so the plate tags it; a reader never sees the brief. If the sources do say who runs it, drop the assumption |
| `chip-mirror` | a warning chip or warning flag is not under open questions | `open_questions: {from_chips: true}` |
| `icon` | unknown icon | use one of the closest names in the hint, or search: `schemantic icons <word>` |
| `language` | a translated technical term in an `nl` plate | use the English term (the id of the finding) |

## Layout checks (measured in Chromium)

| check | means | fix |
| --- | --- | --- |
| `card-width` | a wide panel stacks its cards in one column, and their text fills less than half of each (warning) | drop `card_columns` so cards flow into columns of 280 px, or raise it; or give the panel less width |
| `text-overflow` | a word or line runs outside its box | shorten the text; avoid one long word in a narrow tile; fewer `card_columns`; more `weights` for that block |
| `containment` | a block is taller or wider than its panel | fewer cards or bullets; move a card to another panel; split the plate |
| `canvas-fit` | something extends past the canvas margin | cut content; a shorter footer (fewer principles); `landscape-4x3` instead of 16x9 |
| `overlap` | two boxes overlap | usually follows from containment; fix that first |
| `type-floor` | text below 12 px | only from theme overrides; restore the type ramp in `tokens.css` |
| `contrast` | text colour too close to its background | only from theme overrides; fix the token pair |
| `arrow-routing` | no clear route, or a route crosses a panel or card | move the card to the side of its panel nearest the other end; place the two panels next to each other; in a 2x2 grid of cards, a card joined to all three others leaves one diagonal no route can take, so put those cards in one row or column; only then join the panels, and say in your reply which cards the route means |
| `arrow-label` | no room for a label, or it touches a box | shorten the label, drop it, or explain the flow in a card note |
| `arrow-crossing` | an arrow crosses another arrow at a right angle | connect a card instead of its panel, or the other way round; swap the two panels so the arrows run side by side; drop a flow the message does not need |
| `arrow-crowding` | three or more arrows run side by side in one gutter, a lane apart, or in a chain (one beside the next) within two lanes, so a finger cannot tell them apart (warning; they never cross, so arrow-crossing says nothing) | put the panels the arrows join in one row; give a tall panel `card_columns: 2` so its cards line up with their neighbours; turn a card every route must reach into a panel subtitle; or end an arrow on its panel instead of a card |
| `print-size` | on paper the plate is scaled down to fit the sheet, and its smallest text would print below 6 pt | print on a3-landscape, or cut content so the plate is shorter; a4-landscape suits a plate of a few panels |
| `rail-layer` | a rail card cannot sit level with the layer it names (warning) | fewer or shorter cards above it in the rail, a later layer for one of them, or no layer for cards that concern every layer |
| `footer-share` | the footer takes more than an eighth (12.5%) of the plate's height, and more than two lines over the legend (warning) | fewer principles (three that a team could check), shorter open questions, no context panel unless the roles matter to the message; the footer is context for the body |
| `widow` | the topic, title or subtitle ends with a single word on a line of its own | cut a few words, or rephrase so the line breaks between phrases; a headline reads best on one line |
| `chip-length` | a chip runs to three lines | shorten it to one clear sentence |
| `void` | a run of empty space inside a body panel (warning over 64 px, error over 160 px), below a short panel next to taller ones in its row or inside a zone frame (warning over 48 px), in an empty cell of `layout.areas`, or as a blank band under the footer or around a plate on paper (warning over 96 px); or cards a row-spanning panel spreads apart by most of a card's height | add real content (bullets, a pattern, an info chip); move the panel next to one of its height; merge it with a neighbour; let a panel span an empty cell; give a spread panel fewer rows; in nested zones, put short panels in a row under the zones (`outside_at: bottom`); on paper or a fixed height, let the plate grow taller (fewer `card_columns`, another row) or use `height: fit`; never filler |
| `svg-parity` | the SVG differs from the measured layout | a renderer problem, not a spec problem: report it with the `detail` and the files in `out/_work/` |
| `paint` | a theme uses CSS the SVG cannot draw (shadows, gradients, transforms, opacity, text-transform, letter-spacing, decoration, italics, outlines, non-solid borders, ::before/::after content) | remove it from the theme: the plate's styles are backgrounds, solid borders, radii, text (family, size, weight, colour) and icons, so the SVG matches the page |
| `font` | text uses a font family that is not bundled, or characters the bundled fonts lack (CJK, emoji, some symbols) | use Inter (or DejaVu Sans Mono for code) and write the word instead of the symbol or emoji; the SVG embeds only bundled fonts, so anything else looks different on another machine |
| `network` | the plate tried to load something from the network (a theme with a remote font or image) | put the file next to the theme and use a relative path, or drop it: a plate loads nothing from the network, so it builds the same on a machine without one |
| `browser` | Chromium did not start, or did not answer in time (a busy or sleeping machine, or a missing browser) | build again; if it fails twice, run `schemantic doctor`, which says what is missing; it is not a spec problem |
| `output` | a file could not be written: the output folder is read-only, not yours, or the disk is full | give `--out` a folder you can write to, outside the skill's folder; it is not a spec problem |
| `internal` | Schemantic itself failed | not a spec problem: report the detail and the spec |
