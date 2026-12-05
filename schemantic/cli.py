"""Command line: `schemantic new | build | lint | baseline | series | doctor | icons | gallery | docs | offline | verify | smoke`.
Every command prints JSON and exits 1 on errors; an unexpected failure is an `internal` finding, never a traceback,
because an agent reads the output."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _positive(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        value = 0
    if not value > 0 or value != value or value == float("inf"):
        raise argparse.ArgumentTypeError(f"{text!r} is not a positive number")
    return value


def _spec_command(sub, name: str, help_: str, scale: bool):
    p = sub.add_parser(name, help=help_)
    p.add_argument("spec")
    p.add_argument("--out", help="output folder (default: out/ beside the spec)")
    p.add_argument("--theme", help="a CSS file appended after tokens.css (overrides canvas.theme)")
    if scale:
        p.add_argument("--dpi", type=_positive, default=192, help="PNG resolution: 96 is 1 px per CSS px (default 192)")
        p.add_argument("--outline-text", action="store_true", help="write text as glyph outlines (needs uharfbuzz)")
        p.add_argument("--pdf", action="store_true", help="also write <name>.pdf: vector, one page of the plate's or sheet's size")
    p.add_argument("--review", nargs="?", const="changed", choices=["changed", "all"],
                   help="also write crops of the plate a model can read, to <out>/_work/review/<name>/: of the parts changed since "
                        "the last review (the first time, and with `--review all`, of every part)")
    return p


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="schemantic", description="From a YAML spec to a finished architecture plate.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="write a starter spec for an archetype, with TODO wherever the sources must speak")
    n.add_argument("archetype")
    n.add_argument("path", help="the spec to write, for example plates/<name>.yaml; never overwritten")
    n.add_argument("--lang", choices=("en", "nl"), default="en", help="the plate's language (default: en)")
    _spec_command(sub, "build", "check, lay out, lint and write <name>.svg and <name>.png", scale=True)
    _spec_command(sub, "lint", "build without writing deliverables; report only", scale=False)
    b = sub.add_parser("baseline", help="before a correction: keep the delivered plate; each later build says what differs from it")
    b.add_argument("spec")
    b.add_argument("--out", help="the folder the plate was built into (default: out/ beside the spec)")
    r = sub.add_parser("series", help="check the parts of a series against each other: numbering, language, arrows, colours")
    r.add_argument("specs", nargs="+")
    d = sub.add_parser("doctor", help="find a Python with the dependencies and prove Chromium starts")
    d.add_argument("--no-install", action="store_true")
    i = sub.add_parser("icons", help="search the icons by name, tag and category: icons [search] <words>")
    i.add_argument("words", nargs="*")
    sub.add_parser("gallery", help="build every example and write the README images to assets/gallery/")
    g = sub.add_parser("docs", help="regenerate references/lint-fixes.md from the findings table")
    g.add_argument("--check", action="store_true", help="exit 1 if the file is out of date instead of writing it")
    o = sub.add_parser("offline", help="write an offline kit (wheels, Chromium, checksums, install.sh) to a new folder")
    o.add_argument("dest")
    v = sub.add_parser("verify", help="check an offline kit's files against its SHA256SUMS")
    v.add_argument("kit")
    s = sub.add_parser("smoke", help="build the reference plate and print its layout digest")
    s.add_argument("--expect", help="the digest it must match (an offline kit's manifest has it)")
    return ap


def run(a) -> tuple[dict, int]:
    if a.cmd == "doctor":
        from . import doctor

        return doctor.diagnose(install=not a.no_install), 0
    if a.cmd == "icons":
        from . import icons

        words = a.words[1:] if a.words[:1] == ["search"] else a.words
        # All the words must match; if none does, any word is better than an empty answer for "identity provider".
        found = (icons.search(words, limit=40) or icons.search(words, limit=40, every=False)) if words else sorted(icons.index())
        return {"icons": found, "count": len(found)}, 0
    if a.cmd == "new":
        from .scaffold import new

        r = new(a.archetype, a.path, a.lang)
        return r, 1 if r["errors"] else 0
    if a.cmd == "baseline":
        from .pipeline import set_baseline

        r = set_baseline(a.spec, a.out)
        return r, 1 if r["errors"] else 0
    if a.cmd == "series":
        from .findings import grouped
        from .series import series_findings
        r = grouped(series_findings(a.specs))
        return r, 1 if r["errors"] else 0
    if a.cmd in ("offline", "verify", "smoke"):
        from . import offline
        r = offline.bundle(a.dest) if a.cmd == "offline" else offline.verify(a.kit) if a.cmd == "verify" else \
            offline.smoke(a.expect)
        return r, 0 if r["ok"] else 1
    if a.cmd == "gallery":
        from .gallery import build_gallery

        return build_gallery(), 0
    if a.cmd == "docs":
        from .findings import LINT_FIXES, lint_fixes_md

        fresh = lint_fixes_md()
        current = LINT_FIXES.read_text(encoding="utf-8") if LINT_FIXES.exists() else ""
        if a.check:
            return {"path": str(LINT_FIXES), "current": fresh == current}, 0 if fresh == current else 1
        LINT_FIXES.write_text(fresh, encoding="utf-8")
        return {"path": str(LINT_FIXES), "written": True}, 0

    from .pipeline import build

    if a.cmd == "lint":
        r = build(a.spec, a.out, deliver=False, theme=a.theme, review=a.review)
        keep = ("spec", "ready", "next", "summary", "errors", "warnings", "changed", "density", "voids", "parity", "review", "review_unchanged",
                "assumptions", "since_baseline")
        return {k: r[k] for k in keep}, 1 if r["errors"] else 0
    r = build(a.spec, a.out, scale=a.dpi / 96, theme=a.theme, outline_text=a.outline_text, review=a.review, pdf=a.pdf)
    return r, 1 if r["errors"] else 0


def main(argv: list[str] | None = None) -> int:
    a = parser().parse_args(argv)
    if hasattr(a, "out") and a.out is None and getattr(a, "spec", None):
        a.out = str(Path(a.spec).parent / "out")  # beside the spec, wherever the agent runs from
    try:
        report, code = run(a)
    except Exception as exc:  # the skill reads JSON; a traceback would leave it guessing
        from .spec import internal_error

        report, code = {"errors": [internal_error(exc)], "warnings": []}, 1
    if a.cmd == "doctor":
        code = 0 if report.get("ok") else 1
    if a.cmd in ("build", "lint") and report.get("spec"):
        report = compact(report, Path(a.out) / "_work" / f"{Path(a.spec).stem}.report.json")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return code


# Measurements an agent never acts on: they stay in the full report on disk, which the printed one names.
NOISE = ("build", "density", "voids", "fonts", "flow_problems", "snapshot", "parity")
FIRST = ("ready", "next", "summary", "errors", "warnings")


def compact(report: dict, full: Path) -> dict:
    """The report as printed: what to do first, then what was made. Empty fields and measurements are left out (a
    clean build printed 2.5 KB, half of it nothing to act on); the whole report is written to `full`."""
    try:
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    except OSError:
        return report
    findings = {k: [{x: v for x, v in f.items() if x != "level"} for f in report.get(k) or []] for k in ("errors", "warnings")}
    out = {k: findings.get(k, report.get(k)) for k in FIRST}
    out |= {k: v for k, v in report.items() if k not in FIRST and k not in NOISE}
    out["report"] = str(full)
    return {k: v for k, v in out.items() if k in ("ready", "next") or v not in (None, [], {}, "")}


if __name__ == "__main__":
    sys.exit(main())
