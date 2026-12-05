"""Load a spec and check it without a browser: the schema, then what the schema cannot express."""
from __future__ import annotations

import errno
import json
import re
from functools import cache
from itertools import pairwise
from pathlib import Path
from string import ascii_uppercase

import jsonschema
import yaml

from . import archetypes, icons, locate, roles
from .archetypes import card_id
from .config import LOCALES, SCHEMA
from .findings import finding

# Default footer widths per column, by its first section, relative to each other.
FOOTER_WEIGHTS = {"context": 1.5, "principles": 1.4, "open_questions": 1.1, "notes": 1.1, "legend": 0.9}
# With more footer columns than this (the legend strip not counted), open questions or notes of at most
# FOOTER_STACK_MAX items stack under another column instead of taking one of their own.
FOOTER_MAX_COLUMNS = 3
FOOTER_STACK_MAX = 2
# What a starter spec marks for the author to fill in: text that starts with "TODO:". The word anywhere else ("TODO
# app", docs/TODO.md) is the author's.
PLACEHOLDER = re.compile(r"^\s*TODO:")
# A source file past this size (bytes) is no text a ref can quote: a binary, a dump.
QUOTE_FILE_MAX = 2_000_000
# A source folder is read up to this many files and bytes: a quote check, not a crawl of the disk.
SOURCE_FILES_MAX, SOURCE_BYTES_MAX = 2_000, 50_000_000
MAX_DRAWN = 2  # stories drawn on one plate: one numbered, one lettered


class _SpecLoader(yaml.SafeLoader):
    """safe_load, but a key given twice in one mapping is an error: plain YAML keeps the last one without a word."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if key in seen:
                raise yaml.constructor.ConstructorError(None, None, f"key '{key}' is given twice in one mapping",
                                                        key_node.start_mark)
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def load_spec(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return yaml.load(fh, Loader=_SpecLoader)  # noqa: S506 - a SafeLoader subclass


def read_spec(path: str | Path) -> tuple[dict | None, list[dict]]:
    """Load a spec for the CLI: a missing file, broken YAML or a document that is not a mapping becomes a
    `yaml` finding instead of a traceback."""
    def err(detail):
        return None, [finding("yaml", "(file)", detail)]
    try:
        spec = load_spec(path)
    except FileNotFoundError:
        return err(f"no such file: {path}")
    except IsADirectoryError:
        return err(f"{path} is a folder; give the spec's .yaml file")
    except UnicodeDecodeError as e:
        return err(f"not UTF-8 text (byte {e.start}): save the spec as UTF-8")
    except OSError as e:
        return err(f"cannot read {path}: {e.strerror or e}")
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        where = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        return err(f"not valid YAML{where}: {getattr(e, 'problem', None) or e}")
    if not isinstance(spec, dict):
        held = type(spec).__name__ if spec is not None else "nothing"
        return err(f"the file holds {held}, not a spec (a mapping of canvas, title, …)")
    return spec, []


def internal_error(exc: Exception) -> dict:
    """An unexpected failure. One from the browser (a launch that fails, a page that times out) is the machine's,
    not Schemantic's: it gets the browser check, which says to retry and run the doctor."""
    if isinstance(exc, OSError) and exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS, errno.ENOSPC):
        return finding("output", "(plate)", f"cannot write {exc.filename or 'the output'}: {exc.strerror}")
    if type(exc).__module__.startswith("playwright"):
        first = str(exc).strip().splitlines()[0] if str(exc).strip() else ""
        return finding("browser", "(plate)", f"{type(exc).__name__}: {first[:300]}")
    return finding("internal", "(plate)",
                   f"{type(exc).__name__}: {exc}. This is a Schemantic bug, not a spec problem; report it with the spec.")


@cache
def load_locale(lang: str) -> dict:
    with open(LOCALES / f"{lang}.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@cache
def schema() -> dict:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def schema_errors(spec: dict) -> list[dict]:
    validator = jsonschema.Draft202012Validator(schema())
    out = []
    for err in sorted(validator.iter_errors(spec), key=lambda e: [str(p) for p in e.path]):
        where = "/".join(str(p) for p in err.path) or "(root)"
        # YAML 1.1 reads a bare yes, no, on or off as a boolean: `id: no` is natural for a decision's outcome.
        quote = isinstance(err.instance, bool) or any(isinstance(k, bool) for k in (err.instance if isinstance(err.instance, dict) else ()))
        out.append(finding("schema", where, schema_message(err), **({"hint": "Quote the value or key ('no', 'yes', 'on', 'off'): "
                                                                            "YAML reads it as true or false."} if quote else {})))
    return out


def schema_message(err) -> str:
    """The schema's complaint as a fix: the limit and how far over, the keys allowed and the nearest one, never the
    whole value echoed back (a too-long list of cards was a kilobyte of report)."""
    v, inst = err.validator, err.instance
    if v in ("maxLength", "minLength") and isinstance(inst, str):
        start = inst[:40] + ("..." if len(inst) > 40 else "")
        return f"{len(inst)} characters; {'at most' if v == 'maxLength' else 'at least'} {err.validator_value}: '{start}'"
    if v in ("maxItems", "minItems") and isinstance(inst, list):
        return f"{len(inst)} items; {'at most' if v == 'maxItems' else 'at least'} {err.validator_value}"
    if v == "additionalProperties" and isinstance(inst, dict):
        allowed = sorted((err.schema.get("properties") or {}).keys())
        extra = [k for k in inst if k not in allowed]
        return "; ".join(f"unknown key '{k}'{locate.closest(k, allowed)}" for k in extra) + \
            (f" Allowed here: {', '.join(allowed)}." if allowed else "")
    if v == "enum" and "propertyNames" in err.schema_path:
        keys = ", ".join(map(str, err.validator_value))
        return f"key '{inst}' does not belong here{locate.closest(inst, err.validator_value)} Allowed keys: {keys}."
    if v == "enum":
        return f"'{inst}' is not one of {', '.join(map(str, err.validator_value))}{locate.closest(inst, err.validator_value)}"
    if v == "required":
        return err.message.replace("is a required property", "is required here")
    if isinstance(inst, (dict, list)) and len(repr(inst)) > 120:
        return re.sub(r"^.*? (is|was) ", r"this \1 ", err.message, count=1)[:200]
    return err.message


def id_errors(spec: dict) -> list[dict]:
    """Panel ids are unique; an explicit card id is unique across the plate and never equals a panel id or a
    card's automatic id (<panel>.card<n>). Each collision is reported once, naming both places."""
    out = []
    panels: dict[str, int] = {}
    for i, p in enumerate(spec["panels"]):
        if p["id"] in panels:
            out.append(finding("id", p["id"], f"panels/{panels[p['id']]} and panels/{i} both use id '{p['id']}'"))
        else:
            panels[p["id"]] = i
    auto = {card_id({"id": p["id"]}, i, {}) for p in spec["panels"] for i in range(len(p.get("cards", [])))}
    context = ((spec.get("footer") or {}).get("context") or {}).get("cards", [])
    places = [(f"panels/{pi}/cards/{ci}", c) for pi, p in enumerate(spec["panels"]) for ci, c in enumerate(p.get("cards", []))]
    places += [(f"footer/context/cards/{ci}", c) for ci, c in enumerate(context)]
    seen: dict[str, str] = {}
    for where, c in places:
        cid = c.get("id")
        if not cid:
            continue
        if cid in panels:
            out.append(finding("id", cid, f"{where} uses '{cid}', which is already the id of panels/{panels[cid]}"))
        elif cid in auto:
            out.append(finding("id", cid, f"{where} uses '{cid}', which is the automatic id of another card"))
        elif cid in seen:
            out.append(finding("id", cid, f"{seen[cid]} and {where} both use id '{cid}'"))
        else:
            seen[cid] = where
    sources: dict[str, int] = {}
    for n, src in enumerate(spec.get("sources", [])):
        if src["id"] in sources:
            out.append(finding("id", f"sources/{n}", f"sources/{sources[src['id']]} and sources/{n} both use id '{src['id']}'"))
        sources.setdefault(src["id"], n)
    return out


def layout_errors(spec: dict, arche: archetypes.Archetype) -> list[dict]:
    """Shared placement checks on the archetype's grid: every panel placed once, areas are rectangles."""
    out = []
    ids = arche.placed(spec)
    for n in sorted({n for n in ids if ids.count(n) > 1}):
        out.append(finding("layout", n, "panel is placed more than once in layout"))
    for p in card_panels(spec):  # a placement key this layout does not read would still move the card
        refused = arche.card_keys if p["id"] != "footer.context" else frozenset()
        verdicts = p["id"] != "footer.context" and arche.panel_defaults(spec, p).get("verdicts")
        for i, c in enumerate(p.get("cards", [])):
            stray = sorted({"col", "row", "span"} & set(c) - refused)
            if stray:
                keys = ", ".join(f"`{k}`" for k in stray)
                where = "in the footer" if p["id"] == "footer.context" else f"on a {spec['archetype']}"
                out.append(finding("layout", card_id(p, i, c), f"{keys} does not place a card {where}, which places its "
                                   "cards itself: drop it"))
            if c.get("decides") and not verdicts:
                out.append(finding("layout", card_id(p, i, c), "`decides` marks a verdict that settles the choice; only a "
                                   "comparison's criteria have verdicts"))
    out += arche.validate(spec)
    if out:
        return out
    grid = arche.grid(spec)
    names = {n for r in grid.rows for n in r if n != "."} - set(grid.bands)
    placed = (names - set(grid.groups)) | {n for members in grid.groups.values() for n in members}
    panel_ids = {p["id"] for p in spec["panels"]}
    for n in sorted(placed - panel_ids):
        out.append(finding("layout", "layout", f"'{n}' is placed in the layout but has no panel"))
    for n in sorted(panel_ids - placed):
        out.append(finding("layout", n, "panel is not placed in the layout"))
    for n in sorted(names):
        cells = [(r, c) for r, row in enumerate(grid.rows) for c, v in enumerate(row) if v == n]
        r0, r1 = min(r for r, _ in cells), max(r for r, _ in cells)
        c0, c1 = min(c for _, c in cells), max(c for _, c in cells)
        if len(cells) != (r1 - r0 + 1) * (c1 - c0 + 1):
            out.append(finding("layout", n, "area is not a rectangle"))
    return out


def semantic_errors(spec: dict, theme_css: str = "") -> list[dict]:
    """Checks the schema cannot express: ids, placement, roles, flows, footer, chips, icons, language."""
    arche = archetypes.REGISTRY[spec["archetype"]]  # the schema names only built archetypes
    # Ids first: a colliding id makes every later check (and the router) look in the wrong place.
    out = id_errors(spec) or layout_errors(spec, arche)
    if any(f["level"] == "error" for f in out):
        return out
    out += roles.role_findings(spec, theme_css) + roles.role_fit_findings(spec) + slide_findings(spec)

    for i, p in enumerate(spec["panels"]):
        if len(p.get("cards", [])) > arche.max_cards:
            out.append(finding("schema", f"panels/{i}/cards", f"{len(p['cards'])} cards; a panel holds {arche.max_cards}: "
                               "split it, or the plate"))
        if p.get("weights"):
            blocks = len(p.get("patterns", [])) + (1 if p.get("cards") else 0)
            if p.get("arrange") != "row":
                out.append(finding("layout", p["id"], "weights only apply when arrange is row"))
            elif len(p["weights"]) != blocks:
                out.append(finding("layout", p["id"], f"{len(p['weights'])} weights for {blocks} blocks (patterns first, then cards)"))

    known = {p["id"] for p in spec["panels"]}
    for p in spec["panels"]:
        known |= {card_id(p, i, c) for i, c in enumerate(p.get("cards", []))}
        for pt in p.get("patterns", []):
            if pt["type"] == "matrix":
                for r in pt["rows"]:
                    if len(r["cells"]) != len(pt["columns"]):
                        out.append(finding("pattern", p["id"],
                                           f"matrix row '{r['name']}' has {len(r['cells'])} cells for {len(pt['columns'])} columns"))
            if pt["type"] == "table":
                for n, r in enumerate(pt["rows"], 1):
                    if len(r) != len(pt["columns"]):
                        out.append(finding("pattern", p["id"], f"table row {n} has {len(r)} cells for {len(pt['columns'])} columns"))
            if pt["type"] == "metric" and not pt.get("refs") and not pt.get("assumed"):
                out.append(finding("pattern", p["id"], "a metric states numbers; give its refs, or say why it is assumed"))
    rated = [(p, i, c) for p in card_panels(spec) for i, c in enumerate(p.get("cards", [])) if c.get("rating")]
    for p, i, c in rated:
        if not c.get("rating_ref") and not c.get("assumed"):
            out.append(finding("rating", card_id(p, i, c), f"rating on card '{c['name']}'; give its rating_ref, or say why it is assumed"))
    if rated and not spec.get("rating_means"):
        out.append(finding("rating", "rating_means", "the plate has ratings but does not say what 1 and 5 mean"))
    owner = {card_id(p, i, c): p["id"] for p in spec["panels"] for i, c in enumerate(p.get("cards", []))}
    for i, f in enumerate(spec.get("flows", [])):
        for end in ("from", "to"):
            if f[end] not in known:
                out.append(finding("flow", f"flows/{i}", f"{end} '{f[end]}' is no card or panel id{locate.closest(f[end], known)}"))
        if owner.get(f["from"]) == f["to"] or owner.get(f["to"]) == f["from"]:
            out.append(finding("flow", f"flows/{i}", "connects a card to its own panel; connect it to another box"))
        if f["from"] == f["to"] and not arche.self_loops:
            out.append(finding("flow", f"flows/{i}", f"from and to are the same element ('{f['from']}')"))
        if f.get("cardinality") and not arche.relations:
            out.append(finding("flow", f"flows/{i}", f"cardinality belongs on a data-model, not on a {spec['archetype']}; say it in a label"))

    # A story may run along the arrows the layout draws itself (a hierarchy's tree), so it is checked on those too.
    own = {(f["from"], f["to"]) for f in spec.get("flows", [])}
    drawn = spec.get("flows", []) + [f for f in arche.expand(spec).get("flows", []) if (f["from"], f["to"]) not in own]
    out += orphans(spec, arche) + story_findings({**spec, "flows": drawn}, known) + arche.advice(spec)
    out += [] if arche.ends_on_panels else route_ends(spec)

    canvas = spec["canvas"]
    if ("part" in canvas) != ("of" in canvas):
        missing = "canvas.part" if "part" not in canvas else "canvas.of"
        out.append(finding("canvas", missing, "give both part and of, or neither; the badge needs both"))
    elif "part" in canvas and canvas["part"] > canvas["of"]:
        out.append(finding("canvas", "canvas.part", f"part {canvas['part']} of {canvas['of']}; part cannot be larger than of"))
    fcols = (spec.get("footer") or {}).get("columns")
    layout = [col for col in footer_layout(spec) if col != ["legend"]]  # the legend is a strip under the columns
    if fcols and len(fcols) != len(layout):
        shown = "; ".join(" + ".join(col) for col in layout)
        out.append(finding("layout", "footer.columns", f"{len(fcols)} widths for {len(layout)} footer columns ({shown})"))
    oq = (spec.get("footer") or {}).get("open_questions") or {}
    warnings = [ch["text"] for p in spec["panels"] for ch in p.get("chips", []) if ch["kind"] == "warning"]
    warnings += [f["text"] for f in flags(spec) if f["kind"] == "warning"]
    if warnings and not oq.get("from_chips"):
        for c in (c for c in warnings if c not in oq.get("extra", [])):
            out.append(finding("chip-mirror", "footer.open_questions", f"warning not repeated in open questions: '{c}'"))

    if (spec.get("footer") or {}).get("legend") == "none" and assumed_items(spec):
        out.append(finding("legend-off", "footer.legend", "legend: none on a plate that marks assumptions; without the "
                           "legend a reader cannot tell an assumed element from a sourced one"))

    out += traceability(spec) + brief_only(spec)

    focused = [p["id"] for p in spec["panels"] if p.get("focus")]
    focused += [card_id(p, i, c) for p in spec["panels"] for i, c in enumerate(p.get("cards", [])) if c.get("focus")]
    focused += [f"flows/{i}" for i, f in enumerate(spec.get("flows", [])) if f.get("focus")]
    if len(focused) > 1:
        out.append(finding("focus", focused[1], f"{len(focused)} elements have focus ({', '.join(focused)}); a plate has one point"))
    if spec.get("flows") and not spec.get("flows_mean"):
        out.append(finding("flows-mean", "flows_mean", "the plate has flows but does not say what an arrow means", level="warning"))

    known = icons.index()  # the allowlist: a name never becomes a path unless the index has it
    for icon in iter_icons(spec):
        if icon not in known:
            close = icons.suggest(icon)
            out.append(finding("icon", icon, f"no icon named '{icon}'",
                               hint=f"Closest: {', '.join(close)}. Search with: schemantic icons <word>." if close else
                                    "Search with: schemantic icons <word>."))

    loc = load_locale(spec["canvas"]["lang"])
    text = "\n".join(iter_strings(spec)).lower()
    for term, bad in (loc.get("never_translate") or {}).items():
        for b in bad:
            # Substring, not whole word: Dutch compounds hide the term ("productcatalogus").
            if re.search(re.escape(b.lower()), text):
                out.append(finding("language", term, f"'{b}' found; keep the technical term '{term}' in English"))
    return out


def orphans(spec: dict, arche: archetypes.Archetype) -> list[dict]:
    """On a plate with flows, a panel that no flow touches (neither it nor one of its cards) reads as left over."""
    ends = {f[end] for f in spec.get("flows", []) for end in ("from", "to")}
    if not ends:
        return []
    free = arche.standalone(spec)
    return [finding("orphan", p["id"], f"no flow reaches panel '{p['id']}' or its cards, while the rest of the plate is connected",
                    level="warning")
            for p in spec["panels"]
            if p["id"] not in free and not ends & ({p["id"]} | {card_id(p, i, c) for i, c in enumerate(p.get("cards", []))})]


def story_findings(spec: dict, known: set[str]) -> list[dict]:
    """Each story is a route a finger can follow: every step exists and a flow runs from it to the next (or joins
    them both ways). A break names the step, and says so when only the panels around the two cards are joined."""
    joined = {(f["from"], f["to"]) for f in spec.get("flows", [])}
    joined |= {(f["to"], f["from"]) for f in spec.get("flows", []) if f.get("both")}
    home = {card_id(p, i, c): p["id"] for p in spec["panels"] for i, c in enumerate(p.get("cards", []))}
    out = []
    for n, s in enumerate(spec.get("stories", [])):
        where = f"stories/{n}"
        missing = [step for step in s["path"] if step not in known]
        if missing:
            out += [finding("story", where, f"story '{s['name']}' names '{step}', which is no panel or card id") for step in missing]
            continue
        for a, b in pairwise(s["path"]):
            if (a, b) in joined:
                continue
            detail = f"story '{s['name']}' breaks between '{a}' and '{b}': no flow from '{a}' to '{b}'"
            if (home.get(a, a), home.get(b, b)) in joined:
                detail += f" (a flow joins their panels, '{home.get(a, a)}' to '{home.get(b, b)}'; the route goes through the cards)"
            out.append(finding("story", where, detail))
    drawn = [n for n, s in enumerate(spec.get("stories", [])) if s.get("draw")]
    out += [finding("story", f"stories/{n}", "two stories are drawn at most: a plate numbers one route and letters a second")
            for n in drawn[MAX_DRAWN:]]
    stepped = [(n, f) for n, f in enumerate(spec.get("flows", [])) if f.get("step")]
    if drawn:
        out += [finding("story", f"flows/{n}", f"a drawn story marks its own flows; drop this flow's step {f['step']}")
                for n, f in stepped]
    # A story that is only checked is invisible: the reader sees the routes that are drawn. Flows numbered by hand, or by
    # the layout, already show their order.
    if not stepped and len(drawn) < MAX_DRAWN and not archetypes.REGISTRY[spec["archetype"]].numbers_itself:
        out += [finding("story", f"stories/{n}", f"story '{s['name']}' is checked but not drawn, so a reader does not see it",
                        level="warning", hint="Add `draw: true` to the story: its flows are marked and the legend names the route. "
                                              "A plate draws two.")
                for n, s in enumerate(spec.get("stories", [])) if not s.get("draw")]
    return out


def route_ends(spec: dict) -> list[dict]:
    """Routes that stop short of what they are about: a story through a panel that holds cards, an arrow labelled with a
    card's name that ends on the panel around it, and a card the title or subtitle names that no arrow reaches."""
    if not spec.get("flows"):
        return []
    cards_of = {p["id"]: [(card_id(p, i, c), c["name"]) for i, c in enumerate(p.get("cards", []))] for p in spec["panels"]}
    out = []
    for n, s in enumerate(spec.get("stories", [])):
        for step in s["path"]:
            if cards_of.get(step):
                out.append(finding("route-end", f"stories/{n}", f"story '{s['name']}' goes through panel '{step}', which holds cards; "
                                   "a finger stops at its edge", level="warning"))
    for n, f in enumerate(spec.get("flows", [])):
        words = set(re.findall(r"\w{4,}", f.get("label", "").casefold()))
        for end in ("from", "to"):
            hit = next((name for _, name in cards_of.get(f[end], []) if words & set(re.findall(r"\w{4,}", name.casefold()))), None)
            if hit:
                out.append(finding("route-end", f"flows/{n}", f"arrow '{f['label']}' is about card '{hit}' but ends on panel '{f[end]}'",
                                   level="warning"))
    ends = {f[end] for f in spec["flows"] for end in ("from", "to")}
    drawn = drawn_stories(spec)
    on_route = {step for s in drawn for step in s["path"]}
    claim = f"{spec.get('title', '')} {spec.get('subtitle', '')}"
    for cards in cards_of.values():
        for cid, name in cards:
            if len(name) < 4 or not re.search(rf"\b{re.escape(name)}\b", claim, re.I):
                continue
            if cid not in ends:
                out.append(finding("route-end", cid, f"the title or subtitle names '{name}', but no arrow reaches the card", level="warning"))
            elif drawn and cid not in on_route and not archetypes.REGISTRY[spec["archetype"]].numbers_itself:
                more = "draw a second story through it" if len(drawn) < MAX_DRAWN else "take the drawn routes through it"
                out.append(finding("route-end", cid, f"the title or subtitle names '{name}', but no drawn route passes the card",
                                   level="warning", hint=f"A reader looks for what the title names on the numbered route: {more} "
                                                         "(`draw: true`), or take it out of the title."))
    return out


def drawn_stories(spec: dict) -> list[dict]:
    return [s for s in spec.get("stories", []) if s.get("draw")][:MAX_DRAWN]


def number_story(spec: dict) -> dict:
    """A drawn story marks the flows along its route, so the reader sees the route the title names: the first 1 to n, a
    second A, B, C on the flows that are its own, so it reads up to where it joins the first. Runs on a spec that checked
    clean: every step of a story has its flow, and no flow has a step of its own."""
    drawn = drawn_stories(spec)
    if not drawn:
        return spec
    flows = [dict(f) for f in spec["flows"]]
    for k, story in enumerate(drawn):
        own = 0
        for n, (a, b) in enumerate(pairwise(story["path"]), 1):
            f = next(f for f in flows if (f["from"], f["to"]) == (a, b) or f.get("both") and (f["from"], f["to"]) == (b, a))
            if "step" in f:
                continue  # a route that passes one flow twice, or joins the first route, keeps the mark that is there
            own += 1
            f["step"] = n if k == 0 else ascii_uppercase[own - 1]
    return {**spec, "flows": flows}


def claims(spec: dict):
    """What a plate says about the world, with what backs it: (id, what it is, refs, assumed)."""
    for p in spec["panels"]:
        if p.get("status"):
            yield p["id"], f"status '{p['status']}' on panel '{p['title']}'", [p["status_ref"]] if p.get("status_ref") else [], p.get("assumed")
        for n, ch in enumerate(p.get("chips", [])):
            if ch["kind"] == "warning":
                yield f"{p['id']}/chips/{n}", f"warning '{ch['text']}'", ch.get("refs", []), None
        for n, pt in enumerate(p.get("patterns", [])):
            yield f"{p['id']}.{pt['type']}{n}", f"{pt['type']} in panel '{p['title']}'", pt.get("refs", []), pt.get("assumed")
    for p in card_panels(spec):  # the footer's context cards say as much as the body's
        for i, c in enumerate(p.get("cards", [])):
            cid = card_id(p, i, c)
            yield cid, f"card '{c['name']}'", c.get("refs", []), c.get("assumed")
            if c.get("status"):
                yield cid, f"status '{c['status']}' on card '{c['name']}'", [c["status_ref"]] if c.get("status_ref") else [], c.get("assumed")
            if c.get("rating"):
                yield cid, f"rating {c['rating']} on card '{c['name']}'", [c["rating_ref"]] if c.get("rating_ref") else [], c.get("assumed")
            if c.get("flag", {}).get("kind") == "warning":
                yield cid, f"warning '{c['flag']['text']}'", c["flag"].get("refs", []), None
    for n, f in enumerate(spec.get("flows", [])):
        yield f"flows/{n}", f"arrow {f['from']} to {f['to']}", f.get("refs", []), f.get("assumed")


def assumed_items(spec: dict) -> list[str]:
    """Everything the plate itself marks as assumed, and why."""
    panels = [(p["title"], p["assumed"]) for p in spec["panels"] if p.get("assumed")]
    cards = [(c["name"], c["assumed"]) for p in card_panels(spec) for c in p.get("cards", []) if c.get("assumed")]
    cards += [(f"{pt['type']} in {p['title']}", pt["assumed"]) for p in spec["panels"] for pt in p.get("patterns", []) if pt.get("assumed")]
    names = {p["id"]: p["title"] for p in spec["panels"]}
    names |= {card_id(p, i, c): c["name"] for p in card_panels(spec) for i, c in enumerate(p.get("cards", []))}
    flows = [(f"{names.get(f['from'], f['from'])} -> {names.get(f['to'], f['to'])}", f["assumed"])
             for f in spec.get("flows", []) if f.get("assumed")]
    return [f"{what}: {why}" for what, why in panels + cards + flows]


def traceability(spec: dict) -> list[dict]:
    """With `sources` declared, each claim says where it comes from or that it is assumed, every ref names a declared
    source, and assumption does not outweigh what was found."""
    ids = {s["id"] for s in spec.get("sources", [])}
    if not ids:
        return []
    out = []
    for where, what, refs, assumed in claims(spec):
        if not refs and not assumed:
            out.append(finding("traceability", where, f"{what} has no source; say which one, or that it is assumed", level="warning"))
        for ref in refs:
            if ref.split(":", 1)[0].strip() not in ids:
                out.append(finding("traceability", where, f"ref '{ref}' does not start with a declared source id ({', '.join(sorted(ids))})",
                                   level="warning"))
    things = [c for p in card_panels(spec) for c in p.get("cards", [])] + spec.get("flows", [])
    guessed = sum(bool(t.get("assumed")) for t in things)
    if guessed >= 3 and guessed * 3 > len(things):
        out.append(finding("traceability", "(plate)", f"{guessed} of {len(things)} cards and arrows are assumed: this plate says more "
                           "about the author than the sources", level="warning",
                           hint="Drop what has no basis, or make it an open question; ask for the source that settles the rest."))
    return out


# How a brief speaks of who runs a thing, which on the plate is a panel's colour.
ROLE_TALK = re.compile(r"\bextern\w*|\bplatform (part|lane|component)s?\b|\b(colou?r\w*|kleur\w*)\b|\bwho (runs|owns)\b|\brun by\b"
                       r"|\bbeheert\b|\boutside (\w+ ){0,4}(control|team)\b|\bbuiten (\w+ ){0,4}(controle|team)\b", re.I)


def brief_only(spec: dict) -> list[dict]:
    """An assumption about who runs a thing is an assumption about its panel's colour, which a reader takes as fact. The
    brief is not on the plate, so one that admits it there alone leaves the plate claiming more than the sources say."""
    if not archetypes.REGISTRY[spec["archetype"]].legend_roles:
        return []
    out = []
    for n, text in enumerate((spec.get("brief") or {}).get("assumptions") or []):
        if not ROLE_TALK.search(text):
            continue
        named = [p for p in spec["panels"]
                 if any(len(name) >= 4 and re.search(rf"\b{re.escape(name)}\b", text, re.I)
                        for name in [p["title"]] + [c["name"] for c in p.get("cards", [])])]
        if all(p.get("assumed") for p in named) if named else any(p.get("assumed") for p in spec["panels"]):
            continue
        which = ", ".join(f"'{p['title']}'" for p in named if not p.get("assumed")) or "a panel"
        out.append(finding("brief-only", f"brief/assumptions/{n}", f"the brief assumes who runs {which}, which the plate shows as "
                           "a colour and a reader takes as fact", level="warning"))
    return out


def plain(text: str) -> str:
    """Text as it is compared with a source: lower case, words only, so punctuation and markup never decide."""
    return " ".join(re.findall(r"\w+", text.casefold()))


def source_text(path: Path) -> list[str]:
    """The source as text a quote is matched in, one entry per file (a quote never spans two files). Only regular
    files are read (a pipe would block), a folder up to SOURCE_FILES_MAX files and SOURCE_BYTES_MAX bytes. Raises
    OSError when the source cannot be read, ValueError when it is not a regular file or folder or is too large."""
    if path.is_dir():
        files = []
        for f in sorted(path.rglob("*")):
            if f.is_file() and not f.is_symlink():  # is_file is False for pipes, sockets and devices
                files.append(f)
            if len(files) > SOURCE_FILES_MAX:
                raise ValueError(f"more than {SOURCE_FILES_MAX} files; point the source at the folder the refs quote")
    elif path.is_file():
        files = [path]
    else:
        raise ValueError("not a regular file or folder")
    out, total = [], 0
    for f in files:
        size = f.stat().st_size
        if size >= QUOTE_FILE_MAX:
            continue
        total += size
        if total > SOURCE_BYTES_MAX:
            raise ValueError(f"more than {SOURCE_BYTES_MAX // 1_000_000} MB of text; point the source at what the refs quote")
        out.append(plain(f.read_text(encoding="utf-8", errors="replace")))
    return out


def quote_found(quote: str, source: Path, texts: list[str]) -> bool:
    """A ref holds a quote, or points somewhere: a line ('line 12', 'L12') or, in a folder, a file in it
    ('compose.yml:12'). A quote is whole words within one file, and may skip words with '...' or an ellipsis."""
    quote = quote.strip().strip("\"'“”‘’")
    if re.fullmatch(r"(lines?\s*|L)?\d+(\s*-\s*\d+)?", quote, re.I):
        return True
    if quote and source.is_dir():
        named = (source / quote.split()[0].split(":")[0]).resolve()
        if named.is_relative_to(source.resolve()) and named.exists():
            return True
    parts = [f" {plain(part)} " for part in re.split(r"\.\.\.|…", quote) if plain(part)]
    return any(all(part in f" {text} " for part in parts) for text in texts)


def nearest_line(quote: str, source: Path) -> str:
    """The line of the source closest to a quote that is not in it, to paste instead: most of the quote's words, in
    a line of about its length. '' when no line shares half of them. Read only for a quote that failed."""
    words = set(plain(quote).split())
    if len(words) < 2:
        return ""
    files = [source] if source.is_file() else sorted(f for f in source.rglob("*") if f.is_file() and not f.is_symlink())[:SOURCE_FILES_MAX]
    best, where = 0.0, ""
    for f in files:
        try:
            if f.stat().st_size >= QUOTE_FILE_MAX:
                continue
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            have = set(plain(line).split())
            if not have:
                continue
            score = len(words & have) / len(words) - 0.002 * abs(len(have) - len(words))
            if score > best:
                name = f.name if source.is_file() else f.relative_to(source).as_posix()
                best, where = score, f'"{line.strip()[:140]}" ({name}:{n})'
    return where if best >= 0.5 else ""


def source_quotes(spec: dict, base: Path) -> list[dict]:
    """A source with a `path` can be read, so a ref that quotes it can be checked: the words must be there."""
    sources = {s["id"]: base / s["path"] for s in spec.get("sources", []) if s.get("path")}
    out = [finding("traceability", f"sources/{sid}", f"no such file or folder: {path}", level="warning")
           for sid, path in sources.items() if not path.exists()]
    texts = {}
    for sid, path in sources.items():
        if not path.exists():
            continue
        try:
            texts[sid] = source_text(path)
        except (OSError, ValueError) as exc:
            out.append(finding("traceability", f"sources/{sid}", f"cannot read {path}: {exc}", level="warning",
                               hint="Point the source's path at the text file or folder the refs quote."))
    for where, what, refs, _ in claims(spec):
        for ref in refs:
            sid, _, quote = ref.partition(":")
            sid = sid.strip()
            if sid in texts and not quote_found(quote, sources[sid], texts[sid]):
                near = nearest_line(quote, sources[sid])
                out.append(finding("traceability", where, f"{what}: '{quote.strip()}' is not in source '{sid}'"
                                   + (f"; nearest line: {near}" if near else ""), level="warning",
                                   hint="Quote the source word for word; if it does not say this, mark it `assumed` with why, or drop it."))
    return out


# Schema complaints about a value that leave the spec's shape intact: the semantic checks can still run beside them.
LEAF = frozenset({"maxLength", "minLength", "maxItems", "minItems", "enum", "pattern", "additionalProperties", "propertyNames",
                  "maximum", "minimum", "const", "format"})


def check(spec: dict, theme_css: str = "") -> list[dict]:
    """Schema first. When every schema finding is about a value (too long, a typo, a key too many), the semantic checks
    run too, so one build names every mistake instead of one kind per round; a spec of the wrong shape stops at the
    schema."""
    found = schema_errors(spec)
    if not found:
        return placeholders(spec) + semantic_errors(spec, theme_css)
    validator = jsonschema.Draft202012Validator(schema())
    if any(e.validator not in LEAF for e in validator.iter_errors(spec)):
        return found
    try:
        more = semantic_errors(spec, theme_css)
    except Exception:  # noqa: BLE001 - a value the schema refused can still trip a check; the schema findings stand
        return found
    seen = {(f["check"], f["id"], f["detail"]) for f in found}
    return found + [f for f in more if (f["check"], f["id"], f["detail"]) not in seen]


# Characters outside XML 1.0's Char production: an SVG cannot carry them. Text pasted from PDFs and Word brings them.
NOT_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def placeholders(spec) -> list[dict]:
    """Text a starter (`schemantic new`) left for the author: every string that starts with TODO:, and a ref that is
    only `<source>: TODO`, by its path; a file path is never one. Also text an
    SVG cannot hold (control characters), by its path, so the build never fails on it later."""
    out = []

    def walk(v, where):
        if isinstance(v, str) and (bad := NOT_XML.findall(v)):
            codes = ", ".join(dict.fromkeys(f"U+{ord(c):04X}" for c in bad))
            out.append(finding("text-char", where or "(root)", f"contains {codes}, which an SVG cannot hold"))
            return
        # A ref may quote a TODO in its source; only the starter's bare "notes: TODO" is unfilled.
        ref = "/refs/" in where or where.endswith("/status_ref")
        left = isinstance(v, str) and not where.endswith("/path") and (
            re.fullmatch(r"[^:]*:\s*TODO", v) if ref else PLACEHOLDER.match(v))
        if left:
            out.append(finding("placeholder", where or "(root)", f"still a placeholder: '{v}'"))
        elif isinstance(v, dict):
            for k, x in v.items():
                if isinstance(k, bool):
                    out.append(finding("schema", f"{where}/{k}" if where else str(k), f"the key reads as {k}, not as a name",
                                       hint="Quote the key ('no', 'yes', 'on', 'off'): YAML reads it as true or false."))
                walk(x, f"{where}/{k}" if where else str(k))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{where}/{i}")
    walk(spec, "")
    return out


def slide_findings(spec: dict) -> list[dict]:
    """A slide holds less than a document plate: past SLIDE_BUDGET it is two slides."""
    if spec["canvas"].get("profile") != "slide":
        return []
    from .config import SLIDE_BUDGET
    n = {"panels": len(spec["panels"]), "cards": sum(len(p.get("cards", [])) for p in spec["panels"])}
    over = [f"{n[k]} {k} (a slide holds {v})" for k, v in SLIDE_BUDGET.items() if n[k] > v]
    return [finding("slide-budget", "canvas.profile", "; ".join(over), level="warning")] if over else []


def card_panels(spec: dict) -> list[dict]:
    """The panels whose cards can carry a flag, in reading order: the body's, then the footer's context cards."""
    context = (spec.get("footer") or {}).get("context")
    return spec["panels"] + ([{"id": "footer.context", "cards": context["cards"]}] if context else [])


def open_questions(spec: dict) -> list[dict]:
    """Open questions in reading order, labelled Q1, Q2, ... (V1 in Dutch): panel by panel, its warning flags and then
    its warning chips (with from_chips, or when listed in extra), then the other extra questions. `id` is the card
    or chip that shows the same label in the body, so a reader can go from the footer to the place and back."""
    oq = (spec.get("footer") or {}).get("open_questions") or {}
    extra = oq.get("extra", [])
    shown = lambda text: oq.get("from_chips") or text in extra  # noqa: E731
    items = []
    for p in card_panels(spec):
        for i, c in enumerate(p.get("cards", [])):
            if (c.get("flag") or {}).get("kind") == "warning" and shown(c["flag"]["text"]):
                items.append((c["flag"]["text"], card_id(p, i, c)))
        for k, ch in enumerate(p.get("chips", [])):
            if ch["kind"] == "warning" and shown(ch["text"]):
                items.append((ch["text"], f"{p['id']}.chip{k}"))
    items += [(q, None) for q in extra if q not in {text for text, _ in items}]
    prefix = load_locale(spec["canvas"]["lang"])["markers"]["question"]
    return [{"label": f"{prefix}{n}", "text": text, "id": at} for n, (text, at) in enumerate(items, 1)]


def flags(spec: dict) -> list[dict]:
    """Card flags in plate order: {card, kind, text, label}. A warning flag shows its open question's label (Q2); an
    info flag is a note, labelled N1, N2, ... and listed in the footer's notes."""
    asked = {q["id"]: q["label"] for q in open_questions(spec) if q["id"]}
    prefix = load_locale(spec["canvas"]["lang"])["markers"]["note"]
    out, n = [], 0
    for p in card_panels(spec):
        for i, c in enumerate(p.get("cards", [])):
            if c.get("flag"):
                cid = card_id(p, i, c)
                if c["flag"]["kind"] == "info":
                    n += 1
                out.append({"card": cid, **c["flag"],
                            "label": f"{prefix}{n}" if c["flag"]["kind"] == "info" else asked.get(cid, "?")})
    return out


def notes(spec: dict) -> list[dict]:
    """Info flags, for the footer's notes panel."""
    return [{"label": f["label"], "text": f["text"]} for f in flags(spec) if f["kind"] == "info"]


def footer_panels(spec: dict) -> list[str]:
    """The footer panels the template renders, in order. The legend is there unless `legend: none`; open questions keep
    their labels in the body with `list: false`, but are not listed again."""
    footer = spec.get("footer") or {}
    listed = (footer.get("open_questions") or {}).get("list", True)
    present = [("context", bool(footer.get("context"))), ("principles", bool(footer.get("principles"))),
               ("open_questions", bool(open_questions(spec)) and listed), ("notes", bool(notes(spec))),
               ("legend", footer.get("legend", "auto") != "none")]
    return [name for name, on in present if on]


def footer_layout(spec: dict) -> list[list[str]]:
    """Footer columns, each a list of sections. When there would be too many columns, short open questions and notes
    stack under the column with the least text (principles or open questions), so the footer stays low."""
    present = footer_panels(spec)
    footer = spec.get("footer") or {}
    size = {"open_questions": open_questions(spec), "notes": notes(spec)}
    text = {"principles": sum(len(p) for p in footer.get("principles", [])),
            "open_questions": sum(len(q["text"]) for q in size["open_questions"]),
            "notes": sum(len(q["text"]) for q in size["notes"])}
    cols: list[list[str]] = []
    many = len([n for n in present if n != "legend"]) > FOOTER_MAX_COLUMNS
    for name in present:
        hosts = [c for c in cols if c[0] in ("principles", "open_questions")]
        if many and name in size and hosts and len(size[name]) <= FOOTER_STACK_MAX:
            host = min(hosts, key=lambda c: sum(text[s] for s in c))
            host.append(name)
        else:
            cols.append([name])
    return cols


def iter_icons(spec: dict):
    for p in spec["panels"]:
        for c in p.get("cards", []):
            if c.get("icon"):
                yield c["icon"]
        for pt in p.get("patterns", []):
            for t in pt.get("tiers", []) + pt.get("steps", []):
                if t.get("icon"):
                    yield t["icon"]
    ctx = (spec.get("footer") or {}).get("context") or {}
    for c in ctx.get("cards", []):
        if c.get("icon"):
            yield c["icon"]


def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k not in ("id", "icon", "role", "kind", "type", "tier", "layout", "from", "to", "refs", "status_ref", "rating_ref", "assumed",
                         "sources",
                         "brief", "path"):
                yield from iter_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from iter_strings(v)
