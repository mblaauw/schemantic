"""The plate as text: the claim, panels with their cards, flows, stories, open questions and principles. Used as the SVG's
<desc>, as the <name>.md written next to the images, and as review input. The focus element comes first."""
from __future__ import annotations

import re

from .spec import assumed_items, card_id, flags, load_locale, open_questions


def _focus_first(spec: dict) -> list[dict]:
    panels = list(spec["panels"])
    focus = [p for p in panels if p.get("focus") or any(c.get("focus") for c in p.get("cards", []))]
    return focus + [p for p in panels if p not in focus]


def _bands(spec: dict, loc: dict) -> list[str]:
    """The labels of the plate's columns, as the band over them reads: options (the pick marked), periods (now marked)
    or phases. Empty when cards are not placed in named columns."""
    lay = spec["layout"]
    names = lay.get("options") or lay.get("columns") or []
    mark, word = (lay.get("pick"), loc["pick"]) if lay.get("options") else (lay.get("now"), loc["now"])
    return [f"{n} ({word})" if k == mark else n for k, n in enumerate(names, 1)]


def _place(c: dict, bands: list[str]) -> str:
    """Where a card sits, as 'Option: ' or 'Q1 2027–Q2 2027: ', so a reader knows which column it answers for."""
    col = c.get("col")
    if not col or not bands or col > len(bands):
        return ""
    last = min(col + c.get("span", 1) - 1, len(bands))
    return (bands[col - 1] if last == col else f"{bands[col - 1]}–{bands[last - 1]}") + ": "


def _panel_place(spec: dict, p: dict) -> str:
    """A quadrant cell's two axis labels, as ' (High value, Low risk)'."""
    lay = spec["layout"]
    if spec["archetype"] != "quadrant" or p["id"] not in lay.get("cells", []):
        return ""
    k = lay["cells"].index(p["id"])
    return f" ({lay['y'][k // 2]}, {lay['x'][k % 2]})"


def _flows(spec: dict) -> list[dict]:
    """Flows in the order the plate tells them: by step when steps exist (numbers, then a branch's letters)."""
    flows = spec.get("flows", [])
    if not any("step" in f for f in flows):
        return flows
    order = lambda f: (0, f["step"], "") if isinstance(f.get("step"), int) else (1, 0, str(f.get("step", "~")))  # noqa: E731
    return sorted(flows, key=order)


def _flow(f: dict, names: dict, loc: dict, arrow: str, both: str, label_sep: str) -> str:
    step = f"{f['step']}. " if "step" in f else ""
    label = f"{label_sep}{f['label']}" if f.get("label") else ""
    style = f" [{f['style']}]" if f.get("style") and f["style"] != "sync" else ""
    mark = f" [{loc['status']['assumed']}]" if f.get("assumed") else ""
    focus = " (focus)" if f.get("focus") else ""
    return f"{step}{names.get(f['from'], f['from'])} {both if f.get('both') else arrow} {names.get(f['to'], f['to'])}" \
           f"{label}{style}{mark}{focus}"


def _card(c: dict, cid: str, flag_of: dict, loc: dict) -> str:
    bits = [c["name"] + (f" ({c['qualifier']})" if c.get("qualifier") else "")]
    if c.get("status"):
        bits.append(f"[{loc['status'][c['status']]}]")
    if c.get("assumed"):
        bits.append(f"[{loc['status']['assumed']}]")
    if c.get("rating"):
        bits.append(f"[{c['rating']}/5]")
    if c.get("note"):
        bits.append(f"— {c['note']}")
    if cid in flag_of:
        bits.append(f"[{flag_of[cid]['label']}]")
    if c.get("focus"):
        bits.append("(focus)")
    return " ".join(bits)


def _pattern_rows(pt: dict, loc: dict) -> list[str]:
    if pt["type"] == "table":
        return [" | ".join(r) for r in pt["rows"]]
    if pt["type"] == "fields":
        return [(f"{loc['fields'][f['key']]} " if f.get("key") else "") + f["name"] + (f": {f['type']}" if f.get("type") else "")
                + (f" — {f['note']}" if f.get("note") else "") for f in pt["fields"]]
    if pt["type"] == "matrix":
        said = {**loc["matrix"], **pt.get("key", {})}
        return [f"{r['name']} — " + ", ".join(f"{col}: {said[v]}" for col, v in zip(pt["columns"], r["cells"], strict=True))
                for r in pt["rows"]]
    if pt["type"] == "tree":
        return pt["lines"]
    if pt["type"] == "metric":
        return [f"{m['value']} {m['label']}" + (f" — {m['note']}" if m.get("note") else "") for m in pt["metrics"]]
    numbered = pt["type"] == "process-strip"
    return [(f"{n}. " if numbered else "") + t["name"] + (f" — {t['note']}" if t.get("note") else "")
            for n, t in enumerate(pt["steps"] if numbered else pt["tiers"], 1)]


def pattern_lines(p: dict, loc: dict) -> list[str]:
    """Each pattern as plain lines: a caption, then its rows, indented."""
    out = []
    for pt in p.get("patterns", []):
        mark = f" [{loc['status']['assumed']}]" if pt.get("assumed") else ""
        columns = ": " + " | ".join(pt["columns"]) if pt["type"] == "table" else ":"
        out.append((pt.get("caption") or loc["patterns"][pt["type"]]) + mark + columns)
        out += [f"  {row}" for row in _pattern_rows(pt, loc)]
    return out


def lines(spec: dict) -> list[str]:
    """Plain outline lines, indented two spaces per level: what markdown() says, without headings."""
    loc = load_locale(spec["canvas"]["lang"])
    names = {p["id"]: p["title"] for p in spec["panels"]}
    flag_of = {f["card"]: f for f in flags(spec)}
    bands = _bands(spec, loc)
    out = []
    for p in _focus_first(spec):
        head = p["title"] + _panel_place(spec, p) + (f" — {p['subtitle']}" if p.get("subtitle") else "")
        for mark in (p.get("mark"), p.get("status")):
            head += f" [{loc['status'][mark]}]" if mark else ""
        out.append(head + (" (focus)" if p.get("focus") else ""))
        for i, c in enumerate(p.get("cards", [])):
            cid = card_id(p, i, c)
            names[cid] = c["name"]
            out.append("  " + _place(c, bands) + _card(c, cid, flag_of, loc))
            out += [f"    {b}" for b in c.get("bullets", [])]
        out += [f"  {line}" for line in pattern_lines(p, loc)]
        for ch in p.get("chips", []):
            out.append(f"  ({ch['kind']}) {ch['text']}")
    zones = spec["layout"].get("zones")
    if zones:
        out.append(loc["footer"]["zones"] + ":")
        out += ["  " + line.replace("- ", "", 1) for line in _zone_lines(zones, {p["id"]: p["title"] for p in spec["panels"]})]
    context = (spec.get("footer") or {}).get("context")
    if context:
        out.append(context["title"])
        out += [f"  {_card(c, card_id({'id': 'footer.context'}, i, c), flag_of, loc)}" for i, c in enumerate(context["cards"])]
    out += [_flow(f, names, loc, "->", "<->", " — ") for f in _flows(spec)]
    out += [f"{s['name']}: {' -> '.join(names.get(step, step) for step in s['path'])}" for s in spec.get("stories", [])]
    out += [f"{q['label']} {q['text']}" for q in open_questions(spec)]
    principles = (spec.get("footer") or {}).get("principles") or []
    if principles:
        out += [loc["footer"]["principles"] + ":"] + [f"  {p}" for p in principles]
    return out


def desc(spec: dict) -> str:
    """Text for the SVG's <desc>: the subtitle, then the outline."""
    return "\n".join(([spec["subtitle"], ""] if spec.get("subtitle") else []) + lines(spec))


def _zone_lines(zones: list[dict], titles: dict, depth: int = 0) -> list[str]:
    """Where everything runs, as a nested list: each zone with its kind, the panels in it, and the zones inside it."""
    out = []
    for z in zones:
        kind = f"{z['kind']}: " if z.get("kind") else ""
        held = ", ".join(titles[pid] for pid in z.get("panels", []))
        out.append("  " * depth + f"- {kind}{z['title']}" + (f" ({held})" if held else ""))
        out += _zone_lines(z.get("zones", []), titles, depth + 1)
    return out


def markdown(spec: dict) -> str:
    """<name>.md: the title as heading, the claim, panels and cards, flows, stories, open questions, principles."""
    loc = load_locale(spec["canvas"]["lang"])
    flag_of = {f["card"]: f for f in flags(spec)}
    names = {p["id"]: p["title"] for p in spec["panels"]}
    bands = _bands(spec, loc)
    md = [f"# {spec['title']}", ""] + ([f"*{spec['topic']}*", ""] if spec.get("topic") else [])
    if spec.get("subtitle"):
        md += [spec["subtitle"], ""]
    for p in _focus_first(spec):
        status = "".join(f" [{loc['status'][mark]}]" for mark in (p.get("mark"), p.get("status")) if mark)
        md += [f"## {p['title']}{_panel_place(spec, p)}{status}" + (" (focus)" if p.get("focus") else ""), ""]
        if p.get("subtitle"):
            md += [p["subtitle"], ""]
        for i, c in enumerate(p.get("cards", [])):
            cid = card_id(p, i, c)
            names[cid] = c["name"]
            md.append(f"- {_place(c, bands)}{_card(c, cid, flag_of, loc)}")
            md += [f"  - {b}" for b in c.get("bullets", [])]
        md += [re.sub(r"^( *)", r"\1- ", line) for line in pattern_lines(p, loc)]
        md += [f"- *{ch['text']}*" for ch in p.get("chips", [])]
        md.append("")
    zones = spec["layout"].get("zones")
    if zones:
        md += [f"## {loc['footer']['zones']}", ""] + _zone_lines(zones, {p["id"]: p["title"] for p in spec["panels"]})
        outside = [p["title"] for p in spec["panels"] if p["id"] in spec["layout"].get("outside", [])]
        md += [f"- {loc['footer']['outside']}: {', '.join(outside)}"] if outside else []
        md.append("")
    context = (spec.get("footer") or {}).get("context")
    if context:
        md += [f"## {context['title']}", ""]
        md += [f"- {_card(c, card_id({'id': 'footer.context'}, i, c), flag_of, loc)}" for i, c in enumerate(context["cards"])]
        md.append("")
    if spec.get("flows"):
        md += [f"## {loc['footer']['flows']}", ""]
        md += [f"- {_flow(f, names, loc, '→', '↔', ' — ')}" for f in _flows(spec)]
        md.append("")
    if spec.get("stories"):
        md += [f"## {loc['footer']['stories']}", ""]
        md += [f"- {s['name']}: {' → '.join(names.get(step, step) for step in s['path'])}" for s in spec["stories"]]
        md.append("")
    questions = open_questions(spec)
    if questions:
        md += [f"## {loc['footer']['open_questions']}", ""]
        md += [f"- {q['label']} {q['text']}" for q in questions]
        md.append("")
    principles = (spec.get("footer") or {}).get("principles") or []
    if principles:
        md += [f"## {loc['footer']['principles']}", ""] + [f"- {p}" for p in principles] + [""]
    assumed = assumed_items(spec) + (spec.get("brief") or {}).get("assumptions", [])
    if assumed:
        md += [f"## {loc['footer']['assumptions']}", ""] + [f"- {a}" for a in assumed] + [""]
    notes = [f for f in flags(spec) if f["kind"] == "info"]
    if notes:
        md += [f"## {loc['footer']['notes']}", ""] + [f"- {n['label']} {n['text']}" for n in notes] + [""]
    return "\n".join(md)
