"""Where a finding is in the spec file: its line, and a name a reader knows. A finding names an element by id or path
(`services.card2`, `flows/3`, `panels/0/cards/1/note`); an agent fixing it should not have to count list items."""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import yaml


def lines(path: str | Path) -> dict[str, int]:
    """Every path in the spec (`panels/0/cards/1/note`) mapped to its 1-based line, plus the ids the checks use: a panel's
    id, a card's id or automatic id (`<panel>.card<n>`), `sources/<id>`. Empty when the file does not parse."""
    try:
        root = yaml.compose(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    out: dict[str, int] = {}

    def walk(node, where):
        if where:
            out.setdefault(where, node.start_mark.line + 1)
        if isinstance(node, yaml.MappingNode):
            for k, v in node.value:
                key = f"{where}/{k.value}" if where else str(k.value)
                out.setdefault(key, k.start_mark.line + 1)
                walk(v, key)
        elif isinstance(node, yaml.SequenceNode):
            for i, v in enumerate(node.value):
                walk(v, f"{where}/{i}")

    if root is not None:
        walk(root, "")
    return out


def ids(spec: dict) -> dict[str, str]:
    """The ids findings use, mapped to their path in the spec."""
    out: dict[str, str] = {}
    for pi, p in enumerate(spec.get("panels") or []):
        if not isinstance(p, dict):
            continue
        if p.get("id"):
            out.setdefault(str(p["id"]), f"panels/{pi}")
        for ci, c in enumerate(p.get("cards") or []):
            if isinstance(c, dict):
                out.setdefault(str(c.get("id") or f"{p.get('id')}.card{ci}"), f"panels/{pi}/cards/{ci}")
    for si, s in enumerate(spec.get("sources") or []):
        if isinstance(s, dict) and s.get("id"):
            out.setdefault(f"sources/{s['id']}", f"sources/{si}")
    return out


def name_of(spec: dict, path: str) -> str | None:
    """What a reader calls the element at a path: a flow's ends, a card's or panel's name or title."""
    m = re.match(r"flows/(\d+)", path)
    flows = spec.get("flows") or []
    if m and int(m.group(1)) < len(flows) and isinstance(flows[int(m.group(1))], dict):
        f = flows[int(m.group(1))]
        return f"{f.get('from')} -> {f.get('to')}"
    m = re.match(r"panels/(\d+)(?:/cards/(\d+))?", path)
    panels = spec.get("panels") or []
    if m and int(m.group(1)) < len(panels) and isinstance(panels[int(m.group(1))], dict):
        p = panels[int(m.group(1))]
        if m.group(2) is None:
            return p.get("title") or p.get("id")
        cards = p.get("cards") or []
        if int(m.group(2)) < len(cards) and isinstance(cards[int(m.group(2))], dict):
            return cards[int(m.group(2))].get("name")
    return None


def annotate(findings: list[dict], spec: dict | None, path: str | Path) -> list[dict]:
    """Add `line` (and `name`, where the id is not one already) to each finding the file can place."""
    at = lines(path)
    if not at:
        return findings
    known = ids(spec) if isinstance(spec, dict) else {}
    for f in findings:
        fid = str(f.get("id", ""))
        where = known.get(fid) or fid.replace(".", "/")
        while where and where not in at:  # a key the spec leaves out (footer.legend): its nearest parent
            where = where.rpartition("/")[0]
        if where:
            f.setdefault("line", at[where])
            name = name_of(spec, known.get(fid) or fid) if isinstance(spec, dict) else None
            if name and name != fid:
                f.setdefault("name", name)
    return findings


def closest(word: str, options) -> str:
    """'; did you mean X?' for a likely typo, else ''."""
    match = difflib.get_close_matches(str(word), [str(o) for o in options], n=1, cutoff=0.7)
    return f"; did you mean '{match[0]}'?" if match else ""
