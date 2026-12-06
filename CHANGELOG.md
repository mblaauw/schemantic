# Changelog

All notable changes to this project. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `build --pdf` writes a one-page vector PDF: the exact sheet for a paper plate, text that can be searched and copied.
- Every finding names the spec `line` it is about and a `name` a reader knows (a card, an arrow's ends). Schema
  findings give the limit and how far over, list the allowed keys with the nearest one for a typo, and never echo a
  long value; an arrow to a missing id suggests the nearest id; a quote not in its source comes with the nearest line.
- One build names every mistake when the spec's shape is right: a value the schema refuses no longer hides the
  semantic findings until the next round.
- Review crops are packed on labelled sheets: a first round of 11 to 13 images is now 4 to 6 reads.
- The doctor prints `plate`, the one command every step starts with, quoted for the shell.
- `arrow-crowding` also finds routes that crowd a gutter as a chain: one beside the next within two lanes, though no
  stretch holds all three. An eval plate the judge faulted for three routes running together had exactly this.
- A build that is not ready because a warning stays now also asks for the crops: in an eval round, no run that kept a
  warning read them.
- Two themes with a point of view, in `examples/themes/`: `drafting.css` sets titles and headers in the bundled IBM Plex
  Sans Condensed (`--font-display`, a new token) with steel roles and the focus in red pencil; `candid.css` turns up the
  assumed tags, assumed arrows and open questions, for a review plate where the gaps are the point.
- A quieter footer when the readers know the conventions: `footer.legend: none` leaves the legend out, and
  `open_questions: {list: false}` keeps each question's label in the body without listing it again. Lint refuses
  `legend: none` on a plate that marks assumptions (`legend-off`): without the legend, a reader cannot tell them from facts.
- A rail card placed level with its layer draws a faint dotted guide across the gutter to that layer, where no connector
  runs. The rail's spacing reads as alignment instead of holes between its cards.
- An external panel carries an external-link mark in its header and in the legend, so external and platform differ in
  shape as well as tint.
- `references/corrections.md` holds the correction procedure; `SKILL.md` points to it, checks the claim and layout with
  the user before the spec when the user is there, says what to tell them when setup fails, and delivers the plate,
  message and open questions before the file paths.
- `<name>.build.json` records the warnings a plate was delivered with, and `evals/run_all.py` counts them per model. A check
  only helps when agents act on it, and the last round could not say how many warnings its plates still had.
- A `hierarchy` marks a line of its tree as assumed: `layout.assumed: {<panel>: <why>}` draws the line to that panel's parent
  amber and dashed. The tree's arrows follow from `children`, so until now a reporting line the sources only suggest could be
  admitted in the brief alone; two hierarchy plates in the last eval were faulted for it.
- A `comparison` argues its case: its criteria sit 12 px apart as rows of one table (they were spaced for arrows a
  comparison never draws), the legend says what each verdict icon means, and `decides: true` outlines the verdict that
  settles the choice in that verdict's colour, with a legend entry. On a fixed-height canvas the spare height now goes
  above and under the footer, not between the criteria.
- A `comparison` says in its legend whose verdicts its icons give: "our reading of the sources", or `layout.verdicts` when
  the sources rate the options themselves. Half the comparison plates in the last eval were faulted for drawing their own
  reading as fact, admitted only in the brief.
- A `sequence` draws one branch: a drawn story there is a branch off the numbered order (a decline, a refusal), lettered A, B
  while the numbers pass over it, and named in the legend. Five of six sequence plates in the last eval named a decline in
  the subtitle and drew nothing, as the example itself did; the example now draws its refused token.
- Lint warns when the brief admits an assumption about who runs a thing while the panel it colours carries no `assumed`
  (`brief-only`). A reader never sees the brief, and "only the brief admits it" was the judges' most repeated truth defect.
  Replayed on the last eval, it fires on 12 plates: the judges faulted 7 for exactly this, 4 more are the same case
  unjudged, and 1 was a false alarm that is fixed.
- Lint warns when a card the title or subtitle names is on no drawn route (`route-end`), and when a story is checked but not
  drawn (`story`). Replayed on the last eval's plates, the first fires on 15, of which the judges faulted 13 for a path defect;
  the second on 5, of which 4. The worked examples in `references/analysis.md` now draw their stories; two of them did not,
  and agents copy examples.
- A plate draws two stories: the first is numbered as before, and a second story with `draw: true` gets hollow badges A, B, C
  on the flows that are its own, with its name in the legend. The commonest path defect in the last eval was a title naming
  two routes with one drawn, which the limit of one drawn story forced.
- `evals/replay.py`: lints the specs of a judged eval round with the code as it is now and sets each check beside what the
  judges said, so a new check is tried on a hundred judged plates before any agent runs.

### Changed
- A panel evened out to its row no longer stretches its cards to fill it: each row of cards grows by at most 30% of its
  height, and the rest stays under the cards. Where that rest would be more than 32 px, the panel ends with its content
  and `void` names the space beside it. Judges faulted stretched cards with an empty lower half on most column-flow plates.
- Cards joined inside their panel get the arrow-sized gap only in the direction the arrows run: two rows joined only
  sideways keep the ordinary gap between them (was 46 px, which read as a hole).
- SKILL.md is rewritten for any harness and model: about 4,000 words to read before the first spec instead of 11,300.
  It says which section of each reference to read, states what the first setup downloads, turns the audit into a
  seven-line checklist, and says what to do in a harness that cannot read images.
- `build` and `lint` print a short report (what to do, then what was made); the whole one is written to
  `_work/<name>.report.json`. Without `--out`, the plate goes to `out/` beside the spec.
- An output folder that cannot be written is the `output` check, not "a Schemantic bug".
- `arrow-crowding` holds back `ready`, like the other warnings the judges fault.
- The type floor is 12 px (was 11): tags, field types, arrow labels and legend entries were about 10 px on a projected
  slide. Body text is 13 px, connector labels 12.5 px; lint's `type-floor` follows.
- Comparison verdicts are tinted by meaning (green, amber, red) as well as shaped, so a column scans at a glance.
- Quadrant cards that share out a tall cell keep their content in the middle, instead of a name over an empty half.
  The hierarchy example's group panels are headers with a subtitle instead of stub cards.
- Nested zones deepen in steps of about 4% instead of 2%, and external panels are a step lighter than platform ones.
- The SVG snaps box edges to whole pixels, as Chromium paints them. A theme with a strong outline on a dark header
  showed the old half-pixel offset as a parity band.
- The README opens on an English plate and on what to ask for and what comes back; the CLI comes after the gallery.
- Examples: every plate has a topic line, and the sequence's refused token says when it happens.
- Guidance for three defects no check can see, each found on several plates of the last eval: a hedge ("by our estimate") is
  not an open question; a thing stays in the group the sources give it (an event bus listed under Data is not a panel of its
  own); and on a `before-after`, work done by hand is a panel of people, who stay on the after side when they still do it.
- A state in a `state-machine` is its title and a subtitle, without cards. The starter and the example gave every state a card
  with a coined name ("Seat asked for"), and agents followed: two runs in the last eval failed for invented card names, and a
  third invented where a tool waits. Both are redrawn, and the guide says why.
- A step badge sits beside a short dashed arrow, not on it: across one gutter the disc hid the whole shaft, so an assumed
  arrow or a reply on a numbered route could not be told from a fact. Solid arrows and long runs keep the badge on the line.
- `void` warns sooner at a panel: from 48 px below a panel or zone that ends above its row, and from 64 px inside a panel; an
  empty cell and a blank band stay at 96 px. Measured on the judged plates of the last eval: all 17 with 48 px or more below a
  panel were faulted for holes, and all 4 with 64 px or more inside one, while lint warned on 2 and 1 of them. Two examples
  had such a gap and are filled in (`kliniek-zones`, `ontwikkelplatform-lagen`).
- Panels in a row now end level on `hierarchy`, `decision-tree`, `state-machine` and `data-model`, however much shorter one is:
  the last eval's largest defect group was holes, many of them a blank band under the shorter panels of a row. The cards or the
  last block take up the height, and a panel of only a header is all header.
- A `data-model` may leave a cell empty without a warning, and warns about an entity spanning columns instead, since a stretched
  entity is mostly blank.
- Every pattern now reaches the outline and the source checks, not only `table` and `fields`: tiers, steps, tree lines and matrix
  cells are in the `.md` and the SVG's description, and once a plate declares `sources`, each pattern needs `refs` or `assumed`.
  A plate with sources and older patterns gets new `traceability` warnings. A `tier-strip` also takes a `caption`.
- The outline's patterns are nested lists in Markdown, and name an uncaptioned pattern in the plate's language.
- The legend calls an info chip "Note" ("Toelichting"), since an assumption now has its own tag.

### Added
- The `state-machine` layout: states as panels, with labelled transitions that may go back or return to their own state, and
  `start` and `ends` tagged. Lint warns about states that cannot be reached or left. The router now draws an arrow from a box
  back to itself, and a single row of states gets room under it for arrows that go back.
- The `decision-tree` layout: questions down to outcomes, with the answer on each arrow and the tree worked out from the flows.
  A panel may be only its header. On both, the layout sets the colours. Both have a starter, an example and an eval case.
- The `metric` pattern: a number with what it counts, and `rating` on a card: a level from 1 to 5, explained by the plate's
  `rating_means`. Both are errors without a source or an `assumed` reason, even on a plate that declares no `sources`.
- The `data-model` layout: entities with fields, joined by arrows that say how many on each side (`cardinality`,
  `flows_mean: relation`), with a starter, an example and an eval case.
- The `fields` pattern: names, types and keys, for what a table, event or API holds. Its key markers are in the legend.
- The `table` pattern: rows of text under column names, for the facts a `matrix` cannot hold. It names its source or says it
  is `assumed`, and its rows are in the outline.
- `docs/layouts.md`: every layout and pattern as a sketch, with the reader's question it answers and a finished plate; and
  the parts of a panel, the marks, the arrows and the footer, each named by its field.
- Evals of all this, judged blind (`evals/README.md`): under one set of rules, 9 of 48 runs pass (3 before), at 2.31 defects
  per plate (3.54), with nothing invented in 39 of 48 (11). `judge.md` changed, and that alone nearly doubled the defects on
  the same plates, so last round's numbers do not compare. Corrections change only what was asked in 22 of 24 runs.
- Corrections: `schemantic baseline` keeps the delivered plate, and each build after it reports `since_baseline`: the outline
  lines gone and new, the parts changed and the parts moved. `SKILL.md` step 8 says how to carry out one sentence and nothing
  else; `evals/corrections.py` measures it. A correction cites the user only on a spec that already declares `sources`.
- `route-end` warns when a route stops short of what it is about: a story through a panel that holds cards, an arrow labelled
  with a card's name that ends on the panel, a card the title names that no arrow reaches. On the last eval's plates, 15 of
  the 19 runs it fires on also had a judged path defect.
- `role-fit` also flags one thing in two colours on a plate, and fewer people among systems.
- A last card takes the rest of its row, and a panel nearly as tall as its row takes up the difference, unless a route needs
  that gap. Starters now connect cards, not panels.
- A plate marks what the sources do not say: `assumed: <why>` tags a card or panel and draws an arrow amber and dashed, with a
  legend entry; the outline and the report's `assumptions` list them.
- `traceability` now covers arrows, statuses and warnings (`refs`, `status_ref`), and a source's `path` lets lint check
  that each quote is really in the file. More than a third of a plate assumed is called out.
- `evals/judge_prompt.md`: the judges' wording is fixed, and `harness.py blind` writes their prompts. One sentence had
  added 25% to the defects on the same plates.
- Evals of the worked series, `role-fit` and the new layouts: series plates improve (4.50 to 3.50 defects), most cases
  hold, phase change worsens, and nothing invented falls (42/48 to 37/48). See `evals/README.md`.
- Evals of 0.3.0 (30 October), all eight cases, three runs each, judged blind: 8 of 48 runs pass the judge (4 before), at
  2.12 (Sonnet) and 2.25 (Haiku) defects per plate. Paths fall from 41 to 28 of the defects; holes rise from 15 to 21,
  and series plates get worse. See `evals/README.md`.
- `references/analysis.md` has a worked series: a part whose title makes two claims, with a stand-in panel named for
  what it holds, never "Part 1".
- `role-fit` warns about a panel that mixes people and systems (at least two of each, more than a third of each), and
  suggests splitting it. It used to warn only when two thirds looked wrong. One person beside a row of tools passes.
- Five more archetypes, each with a starter, an example and its own checks: `sequence` (one request between lifelines,
  numbered by row), `capability-map` (what exists by domain, the gaps dashed), `comparison` (options against criteria,
  the pick marked), `hierarchy` (a tree whose arrows follow from `children`) and `quadrant` (a two-by-two).

### Fixed
- A ref may quote a `TODO` from its source; only a starter's bare `notes: TODO` counts as a placeholder.

### Changed
- The docs teach what the checks ask: worked examples cite a source on every arrow and warning, or mark it `assumed`, and the
  `orphan` and `arrow-routing` fixes no longer send assumptions to the brief.
- The `series` hint on arrow meanings says a difference is fine when true and said in the subtitle. Agents were
  relabelling calls as data to quiet it.

### Fixed
- Parts of a series built into one folder overwrote each other's review crops, and each was compared with the part
  before it for what changed. Crops now go to `_work/review/<name>/`.
- The outline of a nested-zones plate left out the zones, the point of such a plate. It now lists them, nested, with
  the panels in each and those outside every zone.
- `--review` deleted earlier crops on every build, so an agent that rebuilt before reading never saw the parts that did
  not change last. Every crop is written each time, and `review_unchanged` lists the crops of the other parts with
  their paths.
- `outside_at: bottom` could not solve the deployment plate it was made for: wider accounts stood a small zone beside a
  cluster, stretched, and lint called it an error. A zone that holds zones now takes its parent's whole width, so the
  small zone wraps underneath.

### Changed
- The skill and the `orphan` hint say to draw a step the sources imply and list it as an assumption, and to leave out
  only what has no basis. "Never invent" had agents dropping steps such as the arrow out of Bronze.
- `footer-share` passes a footer of two lines over a two-line legend (116 px) on any plate: eval agents could not cut
  it further on a short plate, and left the warning standing. The judge's eighth still counts such a footer.

## [0.3.0] - 2026-10-30

The skill's own tools and a stronger picture. Stories name the routes a plate claims and can be numbered on it; starters
(`schemantic new`) and review crops (`build --review`) carry the workflow; the report sums up findings and says what
changed. The router reaches more cards, and new checks cover holes, role colours, footers and slides. Every eval plate
builds clean, but few pass the judge yet (`evals/README.md`): the latest skill rules, connecting cards by default among
them, are not measured.

### Added
- `layout.outside_at: bottom` on nested zones: outside panels stand in a row under the zones. A short panel in the
  side column floats beside tall zones with blank space around it, the hole judges flagged most on deployment plates.
- Evals rerun three times per case (30 October), judged blind: every plate builds clean; 2 of 24 runs pass the
  judge on each model, at 2.25 (Sonnet) and 2.5 (Haiku) defects per plate, as before. Swimlanes are nearly solved;
  paths are still a third of all defects, mostly routes the router refuses card to card. `evals/harness.py` sets
  up the runs, blinds them for the judge and brings the verdicts back. See `evals/README.md`.
- Change-aware builds: the report's `changed` names the parts (title block, panels, footer) that differ from the
  previous build in the folder, compared from each part's own corner, so a part that only moved down is unchanged.
  After the first review round, `--review` crops only the parts changed since the last round, besides the whole
  plate, and `review_unchanged` names the rest; `--review all` crops every part again. A round that fixes one panel
  now gives the model two images to read instead of ten.
- Drawn stories: `draw: true` on a story numbers its flows 1 to n on the plate and names the route in the legend, so
  the route the title promises is something the reader sees, not only something lint checks. One per plate; its
  flows take no `step` of their own. On an arrow across one narrow gutter the badge is pinned on the arrow's tail.
  Every starter draws its story; the clinic and roadmap examples draw theirs.
- Rail cards placed by layer: `layer: runtime` on a rail card puts it level with that layer's cards, so a rail reads
  across and an arrow to that layer runs straight. Checked (a real layer, rails only, top to bottom); a card that
  cannot reach its layer is a `rail-layer` warning. The layer plate's rails now name their layers.
- A stronger focus: with a focus on the plate, the other panels get quiet headers (their role's tint), and the
  focus can be an arrow (`focus: true` on a flow: twice as heavy, in the accent colour). The clinic plate focuses
  the one arrow from the cloud into the datacentre.
- `role-fit` warning: a panel coloured as people whose cards look like systems, or the reverse, judged by the cards'
  icons. The event bus's Operations panel is now platform (its cards are tools, not people).
- The slide profile (`canvas.profile: slide`): a larger type ramp, a 13 px type floor, and a `slide-budget` warning
  past 5 panels or 18 cards. Step badges and tree text follow the type tokens.
- The `roadmap` archetype: workstreams as lanes, periods as columns with `now` marked, items that `span` periods.
  Example: `examples/portal-roadmap.yaml`. `landscape-map` is no longer a planned name; `banded-matrix` is the one
  left.

- Evals rerun with the skill (29 October): defects per plate 2.8 to 2.2 (Sonnet) and 2.0 to 1.6 (Haiku); no footer
  defects left; holes and paths are the next targets. See `evals/README.md`.
- From the eval rerun's top defects: the void check also measures the space below a short panel next to taller
  ones in its row, and empty runs inside zone frames (same 96 px); the router has a second lane in each outer
  margin, so a long swimlane handoff back to the top lane can go round past one already there (two runs had
  dropped a step for it); and the skill and review question make a route named in the title something to trace
  card by card. A lint for routes named in the title was tried on the eval plates and left out: matching card names
  in titles flagged plates with no route at all.
- Evals rerun again (29 October, after those fixes): Sonnet passes the judge on 2 of 8 cases, its first passes, at
  2.1 defects per plate; Haiku rises to 3.5. A blind re-judge of the earlier Haiku plates puts 0.6 of that on the
  stricter review questions; the rest is holes of kinds no check measures yet. See `evals/README.md`.
- From that rerun's holes, the `void` check measures three more kinds: an empty cell in `layout.areas` (a `.`), a
  row-spanning panel whose cards are spread apart by more than three quarters of a card's height (rich cards 47 px
  apart pass, name-only cards 40 px apart do not), and a blank band: under the footer of a fixed canvas the rows
  cannot fill, or above and below a plate much shorter than its paper sheet. Review question 5 names them, and says
  a hole you can see is a defect even when lint is clean. On the rerun's plates the check flags the holes the judge
  named on four of the six Haiku plates with holes (not the two whose gaps are under 96 px); every example stays
  clean.
- Zone frames side by side end with their content, as panels do (a Haiku run left two account frames half empty
  beside a tall one, and could not fill them); a frame far shorter than the one beside it is a `void` warning. The
  clinic plate's datacentre frame now ends at its content.
- Haiku rerun after the hole checks: 3.5 to 2.5 defects per plate, holes on 2 plates instead of 6, nothing invented
  on any plate. Paths are the main defect left. See `evals/README.md`.
- A test renders the outlined SVG in a second renderer, librsvg (`rsvg-convert`), and holds it to Chromium's PNG;
  CI installs librsvg on Linux. The README now says what holds outside a browser: the outlined SVG renders the same,
  live text depends on the viewer's fonts.
- Schemantic's own pipeline as a plate, from `docs/architecture.md`: the spec in `docs/plates/`, the image at the top
  of that page, and linted with the examples.
- `orphan` warning: on a plate with flows, a panel that no flow reaches (neither it nor one of its cards) reads as
  left over. Roadmap lanes and layer-cake rails are exempt; their place already says how they relate. The clinic
  plate had one: its insurers now check claim status through the integration API.
- `stories`: the routes a plate tells, as named paths of card or panel ids. They are not drawn; the `story` lint
  checks that a flow runs from every step to the next, and says when only the panels around two cards are joined
  (the review's "jump"). Unlike the title-matching lint left out earlier, the author declares the route, so nothing
  is guessed. The outline lists the stories; the clinic and incident plates have one each.
- `schemantic new <archetype> <path>`: a starter spec for every built archetype, with a brief, sources, refs, flows,
  a story, a principle and an open question, and TODO wherever the sources must speak. The `placeholder` lint names
  each TODO left by its path; filled in, every starter builds clean.
- `build --review` (and `lint --review`): crops of the plate a model can read, in `<out>/_work/review/`: the whole
  plate, the title block, each panel with its gutter, and the footer, at about twice their size; a wide part is cut
  into overlapping pieces. The report lists each crop with its part and scale.
- `card-width` warning: a wide panel that stacks its cards in one column while their text fills less than half of each
  (the long, thin cards with an empty right half that `card_columns: 1` makes). Cards flow into columns by default,
  so this names the spec that holds them back.
- `flows_mean: sequence` ("Comes before"): arrows that run forward in time, from what comes first to what builds on
  it. On a roadmap, the `timeline` warning names an arrow that points back in time; the roadmap example and starter
  now use sequence, so their arrows run left to right instead of back against the periods.

### Changed
- The skill's plan audit asks that the title, subtitle, principles and notes say only what the sources say, and that a
  question the sources settle is drawn as a fact, not asked; a card with only a name in the sources gets no note; and
  step 6 asks for every crop, not only the whole plate. All four came up in the eval reruns; none is measured yet.
- The skill connects cards by default, ending an arrow on a panel only when the sources speak of the whole panel, and
  asks for an arrow for every step the title or subtitle states. It said "connect panels by default", and half of all
  arrows ended on panels; the router fixes alone did not lower path defects (`evals/README.md`). The `arrow-routing`
  hint no longer starts with joining the panels.
- The `orphan` hint says never to invent a flow to clear it: when the sources name none, leave the warning and say
  why, or make the relation an open question. In the eval rerun one agent drew an order of stages the plan never
  states, only to clear it.
- `footer-share` warns above an eighth of the plate's height (12.5%), the share review question 6 names; it warned
  at 15%, so the eval judge failed plates at 13 to 15% that lint passed. A footer of a line or two (96 px) passes on
  any plate: on a short plate there is nothing left to cut. The hero plate's roles panel drops the two roles its
  body already shows, to stay under.
- Grouped findings: the report opens with `summary`, one line per check (errors first, in the order found) with its
  count and hint, and its first line is the fix to make first. A hint repeated by the same check is given once, on
  the check's first finding. A placeholder's detail is just the text left (`still a placeholder: '...'`). A fresh
  starter's report falls from 9.9 KB to 6.4 KB; `series` reports the same way.
- The review questions say which part of each question lint already answers (story, timeline, role-fit, void,
  footer-share, traceability, series), so the model judges what no check can: the message, words, truth and open
  ends. Later rounds ask the whole-plate questions of the overview and the rest of the new crops only.
- `evals/README.md` leads with the latest result per model and says what is not measured yet; the earlier runs follow
  as history.
- The skill's steps run in an order an agent can follow: settle the message and the layout, then `new` writes the
  file and the brief goes into it first. Before, the brief was written into a spec that only existed two steps later,
  from a starter that needed the layout chosen in between. The audit now also asks that every route the title names
  is a story.
- Arrows and step badges are slate ink instead of blue, so a blue arrow means the focus. Blue is left to the platform
  role and the focus; every plate's arrows change colour.
- Tests run in parallel (`pytest -n auto`, pytest-xdist), locally and in CI: about 3 minutes become 1.4 on an 8-core
  machine. CI runs Python 3.10 on Linux only (3.14 on Linux and macOS), so a pull request waits for three test jobs
  instead of four, and for one macOS runner instead of two.
- The checks that read only the layout document (paint, fonts, widowed title lines, print size) live together in
  `lint.py`; `export.py` only writes the SVG.
- `schemantic gallery` also rebuilds the plates in `docs/plates/` into `docs/img/`; the architecture page's image had
  kept the old filled headers.
- A roadmap's `now` period is tinted down through every lane, not only marked in the band on top.
- Before-after: a quiet grey chevron in the gutter between two facing panels reads "becomes", so the pairs read as
  what turned into what. It is not an arrow; arrows keep the meaning `flows_mean` gives them.
- The event bus example puts its matrix beside the hub's cards (`arrange: row`), closing the empty half next to it;
  the plate is 130 px shorter and the Operations spoke spreads its cards half as far.
- One loud place per plate. Panel headers are quiet by default (their role's tint, the title in the role's colour);
  only the panels a `focus` is about get a filled header, and without a focus the hub of a hub-and-spokes plate.
  Plates that were a wall of navy headers now lead the eye; the legend's role swatches show the tint they explain.
- A calmer title block: the subtitle is set in body colour at regular weight, explaining the title's claim instead
  of competing with it in accent blue.
- One meaning per colour: info chips (assumptions, notes) are neutral slate, so blue is the arrows, the focus and the
  platform role.
- Without `card_columns`, a panel's cards take as many columns of at least 280 px (`--card-min`) as fit, instead of
  stretching one short line across a wide panel; the before-after plate is a fifth shorter.
- A wheel could not render: templates, fonts, icons, locales and the schema sat outside the package, so only a
  checkout worked. They now live in `schemantic/` (`schemantic/templates/tokens.css`,
  `schemantic/schema/plate.schema.json`, …) and travel as package data; a test keeps that list complete. Specs that
  point `yaml-language-server` at the schema need the new path.
- Async arrows on a short run read as solid: round caps ate half of every gap. Dash patterns are now fitted to their
  run, with whole dashes at both ends, at least two of them, and the caps allowed for; the legend sample too.
- The legend's title sat a few pixels below its entries; it now shares their baseline.
- A flag on a footer context card was dropped without a word: not drawn, not asked, not in the outline. It now
  shows its label and joins the open questions after the body's; the outline lists the context cards.
- CI runs once per change (pull requests, and pushes to main), cancels a run a newer push replaces, and has a time
  limit per job.
- Text in a panel header is checked against the header, so a lane title spilling out of its narrow header is a
  `text-overflow` error. The swimlane phase band stays next to the lanes when a canvas spreads spare height.

### Removed
- `banded-matrix`, the planned archetype that was never built: the schema now names only built archetypes, so a
  spec that names it fails the schema. A capability or ownership matrix fits in a panel as a `matrix` pattern. The
  README's planned column (with two patterns nobody was building) goes with it, and its status line says where `main`
  stands against the last release.

### Removed (deprecated in 0.2)
- The `render` command and its 0.1 report format, and the `scripts/render.py` and `scripts/lint.py` shims: use
  `build` or `lint` (`scripts/plate.py build` from a skill folder).
- `--scale`: use `--dpi` (96 is one pixel per CSS pixel).
- `layout.row_heights` and the fixed-row mode behind it: rows take their content height. It is now a schema error.
- The role name `storage` (it is `data`), and with it the `deprecated` check, since nothing is deprecated.

### Fixed
- A card-to-card arrow into a card under its panel's header, or from a wide card under a row of panels, was refused
  whenever the straight line was blocked (eval agents then joined the panels instead). The router now also tries
  an L up or down a gutter where it crosses a card, and the header of an arrow's own panel blocks only with its
  words: the arrow passes through the empty band beside the title, never the title.
- A flow between two cards of one panel (Bronze to Silver to Gold) left the panel and came back, or was refused:
  the 8 px between cards is shorter than an arrowhead. A panel with such a flow spaces its cards 46 px apart, so
  the arrow runs straight from one card to the next, with room for a step badge or a head at each end.
- A swimlane handoff over a lane went round the edge of the plate (every Sonnet swimlane in the eval rerun): a
  lane counted as one box. Only a lane's header and its cards are in the way now, so the handoff crosses the empty
  cell of the lane between, straight down its column; lint lets it, but not through a lane's header.
- `docs/architecture.md`, "Adding an archetype": it still said to move the name from planned to built, and left out
  the starter, the `loud` and `standalone` hooks, the schema's enum and the gallery.
- The worked examples in `references/analysis.md` taught the eval's top defect: titles that name a route, drawn
  panel to panel with no story. Each now joins the route's cards and writes it as a story. The expense example
  sent every claim through finance, though its source says only claims over 500 euro go there; both paths are now
  drawn, and its principle about receipts (not in the source) is gone.
- The doctor installed pytest and pytest-xdist into every user's venv: `requirements.txt` now holds the runtime
  dependencies only (contributors install `.[dev]`).
- The doctor only checked that the dependencies import, so a venv an older release built was used even when a newer
  release needs newer versions. It now checks each requirement's version and installs again when one is missing or
  outdated.

## [0.2.0] - 2026-10-29

### Added (series checks, before-after)
- `schemantic series <specs>` checks the parts of a series against each other: `of` and numbering, one language,
  one meaning for arrows (a warning: a part may show other flows on purpose), and one colour per thing across parts.
  On the series the evals produced it finds exactly what the judge reported: channels drawn as people in part 1
  and as a platform component in part 2, and arrows meaning requests in one part and data in the other. Two
  examples had claimed to be parts of one series in two languages; the event bus is now its own series.
- The `before-after` archetype: two columns under a label each (Before / After, Nu / Straks, or `layout.labels`),
  panels facing each other row by row, the change shown as status on the after side. The after label is in the
  accent colour. Example: `examples/invoicing-before-after.yaml`.

### Changed (print, one layout document, one icon file)
- Paper: `a3-landscape` and `a4-landscape` lay the plate out at the sheet's width (96 px per inch, so type prints at
  its own size) and as tall as its content, then centre it on the sheet and scale it down when it is taller. The SVG
  is the sheet in mm (its drawing stays in CSS px), and the PNG is the exact sheet at `--dpi`. A new `print-size`
  error says when the smallest text would print under 6 pt. Before, paper was a fixed pixel canvas: a plate slightly
  too tall failed with a flood of overflow errors; now the toegang example prints on A3 at 97 %, and on A4 the
  findings say why it does not fit.
- The layout document's groups carry their boxes, so the structural snapshot is read entirely from it and
  `js/snapshot.js` is gone; every stored snapshot still matches.
- The 4,879 icon files are one `assets/icons/icons.json` (name to drawing): 19 MB and 4,883 files become 1.5 MB and
  4, which makes clones, skill installs and offline kits smaller and their checksums quicker. Rendered icons are
  unchanged.

### Changed (focus and rhythm, from a design review of the 0.2 work)
- A `topic` line above the title: what the plate is about, quiet and small, so the title is free to be the claim.
  The examples taught the opposite (three of five had a topic as title and the claim in the subtitle); every
  example now has a claim title. SKILL.md says where the subject goes.
- Open questions get one label in reading order (Q1, Q2; V1 in Dutch) on the card or chip and in the footer, in a
  small rounded rectangle, so they no longer look like the round step badges, and the footer list reads as a key
  rather than a repeat. Info flags are notes (N1). A warning flag listed in `extra` now gets its label too.
- Panels end with their content instead of stretching to the row: empty space inside a frame read as missing
  content (the judge's most common defect), outside it reads as rhythm. Panels spanning rows, and rows that pin
  chips to the bottom, still fill.
- Lint: `footer-share` warns when the footer takes more than 15% of the plate (review question 6); `widow` warns
  when the topic, title or subtitle leaves one word on its last line; `canvas-fit` names only the outermost element
  that runs off (one cause was 18 findings), and repeated findings for one element are merged with a count. An
  arrow between two panels with no route gets a hint about placement, not "connect the panels instead".
- SKILL.md: when the message names a route through particular parts, connect those cards so it can be traced (the
  judge failed four plates on paths drawn panel to panel).
- Python 3.10 or later (3.9 was never tested and is end of life). The doctor reports an older `python3` and builds
  its venv with the newest `python3.x` it finds.
- Goldens change for every example and fixture: the topic line, the question labels, and shorter panels in rows.
  The toegang example no longer fits an A3 sheet with its topic line (22 px over); the A3 test uses the event bus
  until print sizes scale to paper.

### Added (Phase C)
- C5: role `actor` for people and teams; `storage` is now `data` (the old name lints as `deprecated` for one release);
  legend labels say what each role means. A `role` check catches unknown roles and theme roles without a label.
- C1: `canvas.height: fit` (default) sizes the canvas to its content; `fixed` keeps the preset size and spreads spare
  height over the gaps between rows, capped per gap, never into a panel. Chips sit under their panel's content
  (`layout.chips_at: bottom` lines them up in rows where every panel has chips). A panel spanning several rows
  spreads its cards. A `void` check (warning over 96 px, error over 160 px) replaces the density warning; density stays
  in the report. `row_heights` is deprecated.
- C2: a quieter, lower footer: labels over a hairline instead of header bars, context as a plain list, the legend as
  one strip across the full width, and short open questions or notes stacked when there are many columns. Every
  example's footer is at most 13% of the canvas.
- C6: `flows_mean` (data, request, dependency, control) sets what arrows mean in the legend (lint warns without it);
  `style: async | optional` draws dashed or dotted connectors; `step: n` adds a numbered badge.
- C7: `status: new | changed | planned | deprecated | removed` on cards and panels: a tag, a dashed outline for
  planned, muted for deprecated, struck through for removed; listed in the legend.
- C8: card `flag: {kind, text}`: a numbered marker on the card, its text in open questions (warning) or notes (info).
- C14: `focus: true` on one panel or card gives it an accent outline; lint allows one.
- C3: side columns (rails, side spokes) are at least 260 px wide (at a 1600 px canvas) and at most 30% of the body;
  `layout.rail_width: narrow | normal | wide` for rails.
- C4: a matrix is as wide as its content, left-aligned, with columns of at least 72 px; `key` overrides its labels.
- C11: `a3-landscape` and `a4-landscape` canvases (the sheet at 96 px per inch, height fixed), and `--dpi` (default
  192): A3 at 300 dpi is exactly 4961 × 3508 px, with the dpi recorded in the PNG.
- C9: the router goes around: U-routes (out of one side, along a channel beyond both boxes, back in on the same side),
  channels along the body's outer edges as a last resort, and one-lane offsets for flows between the same boxes.
  Straight flows and their labels are placed first; a bent route blocked only by labels moves them along their arrow.
  The title block is an obstacle. A fixture (`tests/fixtures/skip-connection.yaml`) covers a skip connection.
- C10: the SVG is editable: a named group per panel, card, pattern, chip and flow (with Inkscape labels), nested as
  on the page, and a `<desc>` with the subtitle and an outline of the plate. `--outline-text` writes text as glyph
  paths, shaped with HarfBuzz from the bundled fonts (optional `uharfbuzz`); parity still checks the text version.
- C13: the full Tabler outline set (4,879 icons, 3.19) with a tag index and curated synonyms for architecture words;
  `schemantic icons <words>` searches them, and an unknown icon's hint names the three closest.
- C12: themes. `canvas.theme` (relative to the spec) or `--theme` appends a CSS file after `tokens.css`; a theme can
  recolour and add roles with their own legend labels. `examples/themes/warm.css` shows both.

### Added (Phase D: the skill)
- D1: `references/analysis.md`: how to build an inventory from notes, a repository or a process description, the
  editorial passes (grouping, message, cut), and three worked examples with complete, linted specs.
- D2: a `brief` (message, reader, why, left out, assumptions) and `sources` in the spec, and `refs` on cards
  (exported as `data-refs`); a `traceability` warning for cards without a source. SKILL.md has the agent write and
  audit the brief before any panel.
- D3: SKILL.md routes on the reader's question, names each archetype's misfit, defaults to column-flow, and states
  the series rule (more than 6 panels or 30 cards).
- D4: `references/review.md` asks yes/no defect questions, including holes and the footer; visual review stops after
  three rounds.
- D5: a third-person description with English and Dutch triggers (under 1,024 characters, tested).
- D6: setup through the doctor; every command uses the interpreter it prints and `scripts/plate.py`.
- D7: `build` writes `<name>.md`, an outline of the plate (title, claim, panels and cards, flows, open questions,
  principles), also used as the SVG's `<desc>`.
- D8: `evals/`: eight cases (prompt, fictional inputs, rubric), an automated grader, a judge prompt and a runner.
  First results (Sonnet 5.5 and Haiku 5.5): without the skill 0/8 pass the automated grade on either model; with it
  8/8 build lint-clean with claim titles and nothing invented, and Haiku's judged defects halve (3.8 to 2.0 per
  plate). The grader matches word stems and card refs, and skips the invented-name check when the plate translates
  its inputs. Remaining defects and the full table are in `evals/README.md`.

### Added (Phase E)
- E1: the `swimlane` archetype: one lane per actor with its name on the left, steps as cards in phase columns
  (`layout.columns`, card `col`) that line up across lanes, numbered handoffs. Step badges now only avoid what their
  arrow avoids, so they can sit where an arrow enters a lane. Example: `examples/incident-swimlane.yaml`.
- E2: the `nested-zones` archetype: labelled dashed frames (account, cluster, namespace) nested up to three deep,
  side by side, holding panels; `outside` panels in a column on the right. Gaps between zones are router channels.
  Example: `examples/kliniek-zones.yaml`.
- The `process-strip` panel pattern: 3–7 numbered steps in a row (fixture `tests/fixtures/process-strip.yaml`).
- The router tries more straight positions along a shared span before bending.

### Added (Phase F: docs and hygiene)
- F2: a user-facing README: what it is, install as a skill, one build command, a gallery per archetype, the linted
  spec sample, status, how it works, licences. Design rationale and findings moved to `docs/design-notes.md`.
- F3: `docs/architecture.md`: the pipeline, the module map, the JS/Python boundary, how the router chooses, parity and
  snapshots, and how to add an archetype.
- F4: `CONTRIBUTING.md` (setup, tests, the golden, snapshot and gallery policy, rules) and this changelog.
- F5: `schemantic gallery` builds every example and writes WebP images to `assets/gallery/` with a manifest; a test
  fails when the gallery no longer matches the examples. The old 1.6 MB PNG copies are gone.
- F6: `references/lint-fixes.md` is generated from `schemantic/findings.py` (`schemantic docs`, tested).
- F7: a test checks that the README, SKILL.md and the archetypes reference list exactly the built archetypes and
  patterns.
- F1: the code is MIT (`LICENSE`), so it can be used, forked and taught from; the bundled Tabler icons (MIT) and
  Inter and DejaVu fonts (OFL) keep their own notices in `assets/`. A test checks that the licence, the notices and
  the README agree.

### Changed
- B1: the code is a package, `schemantic/`, with a CLI: `python -m schemantic build | lint | render | doctor | icons |
  docs` (`pip install -e .` adds a `schemantic` command). `scripts/render.py` and `scripts/lint.py` are deprecated
  shims; `scripts/plate.py` runs the CLI from a skill folder.
- B2: archetypes are a registry, one module each (`schemantic/archetypes/`), found automatically. Adding one needs no
  edits to shared code.
- B3: `build` checks, lays out, routes, lints, exports, checks parity and writes the PNG in one Chromium session, in
  about half the time of the old lint plus render.
- B4: the page scripts live in `schemantic/js/` (common, route, export, lint, snapshot, fonts-ready), checked by Biome;
  Python calls them by name. Router unit tests run on hand-made boxes.
- B5: gutters, connector geometry, label type and the header text colour are tokens in `tokens.css`; no colour is
  hard-coded elsewhere (tested).
- B6: the schema has an `$id`, descriptions on every field, `spec_version: 1`, and per-archetype `layout` rules, so a
  layout key from another archetype is a schema error. Examples declare the schema for editor completion.
- B7: `pyproject.toml` with tested dependency ranges; `requirements.txt` is checked against it. CI runs ruff and Biome,
  and the suite on Ubuntu and macOS with Python 3.10 and 3.14. Chromium runs with `--font-render-hinting=none`, which
  makes Linux layout identical to macOS, so the same goldens pass on both.
- B8: every finding carries a `hint`. `references/lint-fixes.md` is generated from the table in
  `schemantic/findings.py`, and every check has a test that triggers it.

### Fixed
- Findings from an outside assessment of the 0.1 code, where still open:
  - F02: image comparisons (goldens and SVG parity) compare colour (Cb and Cr) apart from lightness, at a finer
    threshold, so a role or status colour swapped for one of the same lightness fails; the report counts pixels that
    differ in colour only. Chromium now
    also runs with `--disable-lcd-text`, so Linux antialiases text in grey like macOS instead of with colour fringes.
  - F03: a missing golden or snapshot fails the test; only `--update-golden` writes one.
  - F04: the router charges two bends for every arrow a candidate crosses, so a slightly longer route that crosses
    nothing wins; a crossing it cannot avoid is an `arrow-crossing` warning. A bent flow with no clear route is
    repaired by taking up the bent routes that block it and routing them again, and a second pass reroutes bent
    routes that cross arrows. Over 400 random layouts this routed flows that had none in 23 and removed crossings in
    10, and made none worse. No example's routes change.
  - Change-one-thing tests (`tests/test_metamorphic.py`): reverse or remove a flow, lengthen a note, add a card, swap
    two columns, switch the language, add a principle, swap a role colour; each checks the one effect it must have.
  - F05: `build` writes the deliverables to `_work/` and publishes them only when there are no errors; with errors,
    `preview` in the report names the unpublished files. The deprecated `render` follows the same rule.
  - F06: pattern blocks and their tiers and rows reject unknown fields, so a misspelt field is a schema error.
  - F13: icon names must be lowercase words joined by hyphens, and the semantic check looks them up in the icon index
    rather than as a file path.
  - A layout document between measuring and writing: `js/layout.js` returns every group, box, border, text line,
    icon and drawn connector with its measured position (saved as `_work/<name>.layout.json`), and `export.py`
    writes the SVG from it as a pure function, tested without Chromium. The structural snapshot reads its text from
    the document instead of parsing the SVG. The SVGs are unchanged apart from five rounded-corner coordinates that
    move by 0.01 px.
  - The paint contract is enforced: CSS the SVG cannot draw (shadows, gradients, transforms, opacity,
    text-transform, letter-spacing, decoration, italics, outlines, non-solid borders, `::before`/`::after`) is a
    `paint` error naming the element and property, instead of an unexplained `svg-parity` difference.
  - A `font` error for text in a family that is not bundled, or with characters the bundled fonts lack (CJK, emoji,
    some symbols): Chromium borrowed a system font for those, so parity passed while other machines drew something
    else.
  - The README no longer calls the SVG print-grade, and says who decides what: the agent the content and the
    composition, Chromium the geometry.
  - Air-gapped use: `schemantic offline <folder>` writes a kit with the runtime, the wheels at the tested versions
    with their hashes (`requirements.lock`), Playwright's Chromium, a manifest and `SHA256SUMS`; its `install.sh`
    installs with no network (`pip --no-index --require-hashes`), checks every file, and runs a smoke test that must
    reproduce the builder's layout digest. `schemantic verify` and `schemantic smoke` run those checks alone. Every
    build refuses network requests; a theme with a remote font or image is a `network` error. CI installs a kit on
    Ubuntu and macOS with the network cut off. See `docs/offline.md`.
  - F16: a published plate comes with `<name>.build.json`: the Schemantic, spec, Chromium, Playwright and Python
    versions, and digests of the spec, theme and fonts (also `build` in the report).
- Wrapped rows inside a zone keep their content height; spare height stays in the zone frame instead of opening
  holes in its panels (found by the evals; the nested-zones golden changes: its panels are shorter).
- A1: duplicate panel ids, duplicate card ids, and card ids equal to a panel id or an automatic card id are
  `id` errors naming both places; card ids must match `^[a-z][a-z0-9_-]*$`.
- A2: the default footer widths follow the footer panels present, so a footer without a context panel spans
  the full width; `footer.columns` must match the panel count.
- A3: hub spoke rows are their own grids, so uneven top and bottom rows no longer squeeze the side spoke; the
  side spoke is as wide as one spoke of the fuller row, with gutters counted.
- A4: a missing file, broken YAML or an empty spec returns a `yaml` finding as JSON; any other failure returns
  an `internal` finding instead of a traceback.
- A5: a flow from an element to itself is a `flow` error; a label without room is `arrow-label`.
- A6: `canvas.part` and `canvas.of` come together, with `part ≤ of`.
- A7: the README spec sample lints clean; marked YAML samples in the docs are linted by the tests.
- A8: image comparison fails on any local region or tile over the limit, so a one-word change fails; a
  structural snapshot per example names changed boxes, text lines and connectors.

### Added
- A9: `scripts/doctor.py` finds a Python with the dependencies (or creates a venv in `~/.cache/schemantic`)
  and proves Chromium starts; it never writes into the skill folder. Playwright is no longer pinned
  (`>=1.60,<2`); `tests/golden/VERSION` records what rendered the goldens.

## [0.1.0] - 2026-10-26

Baseline (`a1a9d1e`): column-flow, hub-and-spokes and layer-cake archetypes; connector router with bends and
card endpoints; lint with SVG parity; bundled fonts; golden tests; the Claude skill.
