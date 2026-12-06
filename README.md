# Schemantic

**From meaning to structure to pixels.** Schemantic turns a description of a system into a finished one-page
architecture plate: a small YAML spec in; a vector SVG, a PNG raster of it, and a text outline out.

![A plate showing where a fictional clinic portal runs: the records system in the clinic's datacentre, the portal in the cloud, one integration API between them](assets/gallery/kliniek-zones.webp)

## What you ask, and what you get

Schemantic is a Claude skill. Give Claude what you have and say what you want in plain words:

- "Make an architecture plate of these meeting notes."
- "Draw how a request gets from the web shop to the order service in this repository."
- "One page for the steering group: what changes when we move off the nightly batch."

Notes like these:

> The portal goes to the cloud, but patient records stay in our own datacentre, full stop. The portal may only reach
> the records system through the integration API, with a client certificate. Open point: do we cache appointments in
> the cloud or always ask the records system?

become the plate above. Its title is the claim the notes make, and the one question the notes leave open is marked
where it applies and listed under the plate. When the sources are files, each element can cite the line it comes
from, and lint checks that the quote is there (see below). You get the PNG, an
SVG a designer can edit, the spec (so a correction is one sentence: "the backup is kept for 90 days"), and a text
outline of the plate.

## Install as a skill

[`SKILL.md`](SKILL.md) takes Claude from notes, a design document, a repository or a process description to a
lint-clean plate. Link the folder into your skills directory:

```bash
ln -s "$PWD" ~/.claude/skills/schemantic
```

On first use the skill runs `scripts/doctor.py`, which uses a Python that already has the dependencies or creates a
venv in `~/.cache/schemantic`. It never writes into the skill folder, so a read-only install works.

## Plates that say what they know

A plate names where everything on it comes from. A card, arrow, status or warning cites a source, and when the source is
on disk, lint checks that the quote is really there. What the sources do not say is drawn with `assumed: <why>`: a tag on the
card, an amber dashed arrow, a line in the legend, so a reader can tell it from a fact.

A correction is one sentence, not a new plate: the skill changes that element, and the build reports what else moved.

## Gallery

One plate per archetype, each built from a fictional spec in [`examples/`](examples/); the Dutch ones show the
`nl` locale, where prose is Dutch and technical terms stay English. [`docs/layouts.md`](docs/layouts.md)
draws every layout as a simple sketch, with when to use it.

| | |
| --- | --- |
| ![column-flow](assets/gallery/orderplatform-toegang.webp) **column-flow**: a path, with status tags, a flag and focus | ![hub-and-spokes](assets/gallery/orderplatform-eventbus.webp) **hub-and-spokes**: one bus, async flows, a card-to-card connector |
| ![layer-cake](assets/gallery/ontwikkelplatform-lagen.webp) **layer-cake**: layers with security and observability rails | ![swimlane](assets/gallery/incident-swimlane.webp) **swimlane**: actors, phases and numbered handoffs |
| ![nested-zones](assets/gallery/kliniek-zones.webp) **nested-zones**: where everything runs | ![before-after](assets/gallery/invoicing-before-after.webp) **before-after**: what each part becomes, with change status |
| ![roadmap](assets/gallery/portal-roadmap.webp) **roadmap**: workstreams over quarters, with now marked | ![sequence](assets/gallery/token-check-sequence.webp) **sequence**: one request between lifelines, numbered by row |
| ![capability-map](assets/gallery/retail-capability-map.webp) **capability-map**: what exists by domain, with the gaps dashed | ![comparison](assets/gallery/search-engine-comparison.webp) **comparison**: options against criteria, with the pick marked |
| ![hierarchy](assets/gallery/platform-org-hierarchy.webp) **hierarchy**: a tree whose arrows follow from its children | ![quadrant](assets/gallery/migration-quadrant.webp) **quadrant**: a two-by-two, where the position is the message |
| ![data-model](assets/gallery/tool-library-data-model.webp) **data-model**: entities with fields and keys, and how many on each side | ![state-machine](assets/gallery/ferry-booking-state-machine.webp) **state-machine**: states and what moves them on, back and round as well as forward |
| ![decision-tree](assets/gallery/harbour-permit-decision-tree.webp) **decision-tree**: questions down to outcomes, with the answer on each arrow | |

## Use it without Claude

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" && python -m playwright install chromium
python -m schemantic build examples/orderplatform-toegang.yaml --out out
```

`build` checks the spec, lays the plate out in Chromium, routes the connectors, lints the result, and writes
`out/<name>.svg`, `.png` and `.md` (the outline). It prints a JSON report and exits 1 on errors; every finding names
an element, and a summary gives each check's count and first fix. Other commands: `new <archetype> <path>` (a starter spec with TODOs to fill),
`lint`, `baseline` (keep a delivered plate before a correction; later builds report what differs), `series` (check the parts of a
series against each other), `doctor`, `icons <word>`, `gallery`, `docs`, `offline`, `verify`, `smoke`; `--review` adds crops of the
plate a model can read (after the first round, of the parts that changed). Print with `canvas.size: a3-landscape` and `--dpi 300`;
show it in a meeting with `canvas.size: landscape-16x9` and `canvas.profile: slide`; hand off to a design tool with `--outline-text`.

Restyle with a theme (`canvas.theme` or `--theme`): [`warm.css`](examples/themes/warm.css) recolours and adds a role;
[`drafting.css`](examples/themes/drafting.css) gives the plate the voice of an engineering drawing, with condensed
headings and the focus in red pencil; [`candid.css`](examples/themes/candid.css) turns up what the sources leave open,
for a review where the gaps are the point. A plate for readers who know the conventions can drop its legend
(`footer.legend: none`) or keep its question labels without listing them again (`open_questions.list: false`).

Rendering needs no network. For a machine without one, `schemantic offline <folder>` writes a kit (pinned and hashed
wheels, Chromium, checksums, an installer with a smoke test); see [`docs/offline.md`](docs/offline.md).

## The spec in one look

<!-- lint -->
```yaml
canvas:  {size: landscape-4x3, lang: nl, series: orderplatform, part: 2, of: 3}
topic:   "Orderplatform na fase 2: toegang en data flow"
title:   "Eén identity provider en één gateway bepalen wie wat bereikt"
archetype: column-flow
layout:
  areas:
    - "clients identity gateway services"
    - "data    data     data    data"
panels:
  - id: clients
    title: "Clients en gebruikers"
    role: external                     # platform | data | external | actor
    cards:
      - {icon: browser, name: "Webshop frontend", note: "leest de product catalog"}
flows_mean: request
flows:
  - {from: clients, to: identity}
  - {from: identity, to: data, label: "scoped credentials"}   # a label needs a run with room beside it
footer:
  principles:
    - "Klanten, partners en medewerkers loggen in via één identity provider."
    - "Data blijft bij de bron; delen loopt via het lakehouse."
```

The sample is completed against `examples/orderplatform-toegang.yaml` and linted by the tests. The contract is
[`schemantic/schema/plate.schema.json`](schemantic/schema/plate.schema.json) (with editor completion through `yaml-language-server`); the
field guide is [`references/spec-guide.md`](references/spec-guide.md).

## Status

The latest release is 0.3.0; the table below also holds what is unreleased (`CHANGELOG.md` says which).
[`evals/README.md`](evals/README.md) measures how well an agent uses it.

| Built |
| --- |
| Archetypes: column-flow, hub-and-spokes, layer-cake, swimlane, nested-zones, before-after, roadmap, sequence, capability-map, comparison, hierarchy, quadrant, data-model, state-machine, decision-tree |
| Patterns: tier strip, process strip, tree, matrix, table, fields, metric |
| Connectors: straight, L, Z and U routes; card endpoints; sync, async, optional, assumed; steps; stories |
| Roles, themes, change status, card flags, focus; locales `nl` and `en` |
| Lint with hints for every check; SVG parity; goldens and snapshots on Linux and macOS |
| The skill: analysis method, brief, sources and assumptions, starters, review crops and questions, corrections, evals |

## How it works

Schemantic works like a compiler. The spec says what the plate holds and how it is composed: the agent picks an
archetype and places panels in words (columns, a hub, layers, lanes, zones), never in pixels. Chromium computes the
geometry of that composition with CSS Grid; page scripts size the canvas, route connectors around the measured boxes
and lint the result. The measured page becomes a layout document (every box, text line, icon and connector, at its
position), and the SVG is written from that document with a subset of the bundled fonts; the PNG is a raster of the
SVG. Styles stay within what the SVG can draw, and lint names anything outside it. Print sizes (A3, A4, `--dpi`) are
there. Every build checks the SVG against Chromium's own rendering, and the tests check it in a second renderer,
librsvg: with `--outline-text` the plate renders the same there, on screen sizes and on paper. Viewers that ignore
fonts embedded in an SVG (librsvg among them, and some design tools) set live text in a system font, so lines can
run longer or shorter; hand those the outlined SVG. `--pdf` also writes a one-page vector PDF, the exact sheet for a
paper plate, with text that can be searched and copied. See
[`docs/architecture.md`](docs/architecture.md) for the pipeline and the router, and
[`docs/design-notes.md`](docs/design-notes.md) for why it is built this way.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md): setup, tests, the golden and gallery policy, and the rules.

## Licences

- **Code:** MIT, see [`LICENSE`](LICENSE).
- **Icons:** [Tabler Icons](https://tabler.io/icons) 3.19, MIT (`schemantic/icons/LICENSE-tabler-icons.txt`).
- **Fonts:** [Inter](https://rsms.me/inter/) 4.1, SIL Open Font License (`schemantic/fonts/LICENSE-inter.txt`),
  [DejaVu Sans Mono](https://dejavu-fonts.github.io/) 2.37 (`schemantic/fonts/LICENSE-dejavu.txt`), and
  [IBM Plex Sans Condensed](https://github.com/IBM/plex) 3.001, SIL Open Font License
  (`schemantic/fonts/LICENSE-plex.txt`), unmodified; DejaVu converted from TTF to WOFF2.
