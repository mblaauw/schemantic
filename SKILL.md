---
name: schemantic
description: Turns sources (a conversation, meeting notes, a design document, a repository, a process description) into a finished one-page architecture plate (SVG, PNG and a text outline) that marks what is assumed. Use it when someone asks for an architecture plate, overview diagram, system landscape, C4 context or container view, deployment view, process overview, data model or ERD, state machine, decision tree, comparison of options, roadmap or one-pager, or in Dutch an architectuurplaat, overzichtsplaat or plaat.
---

# Schemantic: from sources to a finished plate

You decide **what** goes on the plate, in words: panels, cards, arrows, principles, open questions. Chromium lays it
out, a router draws the arrows, and lint measures the result and names every problem with its line in your spec. You
never write coordinates and never edit the SVG or PNG: every fix is an edit to the spec, then a build.

Works in any harness that can run a shell command and read files. Reading images helps (step 6) but is not required.

## 0. Setup, once per session

The skill folder is the one that holds this `SKILL.md`. Treat it as read-only. Run its doctor with any Python 3.10+
(`python3`, or `py -3` on Windows):

```bash
python3 <skill folder>/scripts/doctor.py
```

It prints JSON. When `ok` is true, its `plate` value is the command every step below starts with; it is written
`plate` here. Copy it exactly (it is quoted for your shell).

The first run may need the network and a few minutes: it creates a venv in `~/.cache/schemantic` and downloads
Chromium (a few hundred MB). If the user is in the conversation, say so before you run it; `--no-install` only looks. If
`ok` is false, stop and tell the user in two lines: what could not be set up (its `problem`) and the one thing they can
do about it. Without network access, the user installs an offline kit first (`docs/offline.md`).

## 1. Inventory the sources

Read in `references/analysis.md` sections 1 to 4, and the one worked example for your kind of source (A: notes or a
conversation, B: a repository, C: a process, D: a series). List every actor, system, data store, decision and open
point the sources name, each with where it comes from. Add nothing the sources do not name.

## 2. Settle the claim and the layout

Write, in one sentence each, the one claim the plate makes and who reads it. The claim is the title: something the
panels support ("Orders reach the warehouse only through the event bus"), not a topic ("Architecture overview"); the
subject goes in `topic`. Pick the layout on the reader's question; when unsure, `column-flow`.

| The reader asks… | Archetype | Not this when… |
| --- | --- | --- |
| "How does a request or data get from A to Z?" | `column-flow` | everything hangs off one central part: hub-and-spokes |
| "What sits around the one central thing, and how does it connect?" | `hub-and-spokes` | there is an order to the parts: column-flow |
| "What builds on what, and what cuts across all of it?" | `layer-cake` | layers talk sideways more than up and down: column-flow |
| "Who does what, in which order, and where does work change hands?" | `swimlane` | it is about systems, not people: column-flow |
| "Where does everything run, and what is inside what?" | `nested-zones` | the question is how things talk, not where they live: column-flow |
| "What changes, and what does each part become?" | `before-after` | the change has more than about four parts: a series |
| "What comes when, and where are we now?" | `roadmap` | it is who hands work to whom: swimlane |
| "Who calls whom, in what order, for this one request?" | `sequence` | people hand work over: swimlane |
| "What can we do, and where are the gaps?" | `capability-map` | how the parts talk matters: column-flow |
| "Which option, and why?" | `comparison` | there is one design and no choice |
| "What is made of what, or who reports to whom?" | `hierarchy` | things have more than one parent: column-flow |
| "Where does each thing sit on two axes?" | `quadrant` | one axis is time: roadmap |
| "What data is there, and how does it relate?" | `data-model` | the question is how data moves: column-flow |
| "What states can it be in, and what moves it on?" | `state-machine` | it only ever goes forward: column-flow |
| "Which path applies to my case?" | `decision-tree` | there are no questions, only parts: hierarchy |

Then read only your layout's section of `references/archetypes.md` (`## <archetype>`, about 200 words): its keys,
limits and arrows. More than 6 panels or 30 cards is a series of plates, each with its own claim (worked example D).

When the user is in the conversation, check the plan in one line they can answer with a word: "Claim: <title>. For
<reader>, as a <archetype>. Go ahead?" Skip it when they already said to go ahead or gave the claim. The plate's
language follows the user (`nl` or `en`); in `nl`, technical terms stay English.

## 3. Start the spec

```bash
plate new <archetype> plates/<name>.yaml --lang en
```

Save it where the user keeps their work, never in the skill folder. Fill `brief` and `sources` first. Give a source
its `path` (relative to the spec) when it is on disk: lint then checks every quote against it.

```yaml
brief:
  message: "The one claim the plate makes"
  reader: "Who reads it, and what they must take away"
  why: "Why this archetype"
  left_out: ["What the sources hold that the plate leaves out, and why"]
  assumptions: ["What is assumed and cannot be marked on the plate"]
sources:
  - {id: notes, kind: notes, ref: "Design review, 12 May", path: ../inputs/notes.md}
```

Everything that says something about the world names its source, word for word in the source's language:
`refs: ["<source id>: <short quote, or line 12>"]` on cards, arrows and warnings, `status_ref` beside a `status`.

## 4. Fill the spec, then audit it

Replace every `TODO:` and rename, add or drop panels and cards as the plan says. `references/spec-guide.md` has every
field and the text budgets; look up a field there when you need it. The core:

- 3 to 6 panels, 2 to 6 cards each. A card is a thing with a name; its note says what the sources say it does. No
  note when they give only a name.
- Say once what arrows mean (`flows_mean`). Give cards ids and run each arrow from the card that acts to the card it
  acts on. End an arrow on a panel only when the sources speak of the whole panel.
- Write the main route as a `story` with `draw: true`: the plate numbers its steps. A second route the title names gets
  letters.
- A `warning` chip or card `flag` marks an open choice; it is listed again under open questions. Principles are
  decisions, as full sentences a team could check. Change is `status`; the one element that matters is `focus`.
- Icons: `plate icons <word>` searches 4,879 of them.

Before the first build, answer each line with yes; every no is an edit:

1. Every card, panel name, arrow and status is in the sources, or marked `assumed: <why>` (the plate draws it amber
   and dashed), or left out.
2. A panel you named yourself, that a reader would take for a real team or domain, is `assumed` or plainly named.
3. A `status` quotes the sources. Someone asking for a thing does not make it `planned`; "not decided" is a warning.
4. The title, subtitle and principles say nothing the sources do not: an inferred "only", "every" or "never" goes.
5. Every open point in the sources is a warning, a flag or an open question, unless the sources answer it elsewhere.
   A hedge ("roughly") is quoted in the note, not turned into a question.
6. Every route the title or subtitle names is a `story` through cards that exist.
7. No `TODO:` is left (search the file for it).

## 5. Build, fix, repeat

```bash
plate build plates/<name>.yaml --review
```

It checks the spec, lays the plate out, routes the arrows, lints, and writes `plates/out/<name>.svg`, `.png` and
`.md` (the outline). It prints a short JSON report:

- `ready` and `next`: whether the plate may go to the user, and what to do now. Do what `next` says.
- `summary`: one line per check with its count and `hint` (the first fix to try), errors first.
- `errors` and `warnings`: each with `check`, the spec `line` it is about, its `name` (a card, or an arrow's ends) and
  `detail`. A quote not found comes with the nearest line of the source.
- `review`: images to read in step 6. `report`: the full report on disk, rarely needed.

Fix every error in the spec and build again. Warnings `void`, `traceability`, `route-end`, `story`, `brief-only`,
`role-fit` and `arrow-crowding` are real too. Look up a check in `references/lint-fixes.md` by its name only when its
hint is not enough. After five builds without progress, restructure: move cards between panels, change the layout, or
split the plate.

## 6. Look at it

When the build is clean, read every image under `review`: the whole plate, then sheets that hold the title block,
the panels and the footer at a size where every note is legible. Answer the questions in `references/review.md`. Every
yes is a spec edit and another build. After the first round `review` lists only what changed. Stop after three review
rounds, and tell the user what is still imperfect.

Cannot read images in this harness? Read the outline (`.md`) and the report instead, answer the review questions that
need no eyes (2, 3, 7, 8, 9 and 10) from the spec, and tell the user that you did not look at the plate itself.

## 7. Deliver

Deliver when the last build said `ready: true` and you have read its `review` images. A real warning you cannot fix
in the spec may stay: your reply names each one and why. Lead with the plate, not the paths: show the PNG if the
conversation can show images, then the claim and the open questions, then the `assumptions` from the report, and last
the PNG, SVG, spec and outline paths.

To send or print, add `--pdf` (one vector page); for paper, `canvas.size: a3-landscape` and `--dpi 300`; for a meeting, `landscape-16x9` with `canvas.profile: slide`;
for a design tool, add `--outline-text`. A series: once every part builds, `plate series plates/*.yaml` checks that the
parts agree.

## 8. Corrections

A correction edits the spec you have, never a new plate. Follow `references/corrections.md`: keep a baseline first,
change only what the user's sentence is about, and check `since_baseline` before you reply.

## Rules

- Never write coordinates, sizes or colours into the spec; never edit the SVG, PNG or HTML.
- Never invent components, names or facts to fill a panel. Thin content means fewer panels or an open question.
- Never deliver a plate with lint errors. If one cannot be fixed in the spec, say which check and why.
- The examples in `<skill folder>/examples/` and the references are fictional: copy their shape, never their content.
