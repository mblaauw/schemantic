"""B8: every lint check has a hint, a generated doc row, and a test here that triggers it."""
import copy
import json
import re
import sys
from pathlib import Path

import pytest
from conftest import ROOT, sp
from test_render import write

from schemantic import cli, findings, pipeline
from schemantic.lint import FOOTER_FLOOR_PX

BASE = sp.load_spec(ROOT / "examples" / "orderplatform-toegang.yaml")
LAYERS = sp.load_spec(ROOT / "examples" / "ontwikkelplatform-lagen.yaml")
SKIP = sp.load_spec(ROOT / "tests" / "fixtures" / "skip-connection.yaml")  # its skip arrow must cross a down arrow
CROWDED = sp.load_spec(ROOT / "tests" / "fixtures" / "lint" / "crowded-gutter.yaml")  # a judged-fail eval plate
CHAINED = sp.load_spec(ROOT / "tests" / "fixtures" / "lint" / "chained-gutter.yaml")  # another, crowded as a chain
EVENED = sp.load_spec(ROOT / "tests" / "fixtures" / "lint" / "evened-cards.yaml")  # an eval plate: cards half blank
ROADMAP = sp.load_spec(ROOT / "examples" / "portal-roadmap.yaml")
BEFORE_AFTER = sp.load_spec(ROOT / "examples" / "invoicing-before-after.yaml")


def panel(spec, pid):
    return next(p for p in spec["panels"] if p["id"] == pid)


def mutate(fn, base=BASE):
    spec = copy.deepcopy(base)
    fn(spec)
    return spec


# check -> the change to BASE that must produce it, or (change, other base). Spec-stage checks need no browser.
SPEC_TRIGGERS = {
    "timeline": (lambda s: s.update(flows=[{"from": f["to"], "to": f["from"]} for f in s["flows"]], stories=[]), ROADMAP),
    "schema": lambda s: s.update(title="x" * 81),
    "id": lambda s: (s["panels"][0]["cards"][0].update(id="x"), s["panels"][1]["cards"][0].update(id="x")),
    "layout": lambda s: s["footer"].update(columns=[1, 1]),
    "budget": lambda s: s["layout"].update(areas=["clients identity gateway services data data"]),
    "pattern": lambda s: panel(s, "identity")["patterns"][0]["rows"][0]["cells"].append("full"),
    "flow": lambda s: s["flows"].append({"from": "gateway", "to": "billing"}),
    "canvas": lambda s: s["canvas"].update(part=4),
    "legend-off": lambda s: (s["footer"].update(legend="none"), panel(s, "data").update(assumed="the notes do not name it")),
    "chip-mirror": lambda s: s["footer"].update(open_questions={"extra": ["Event bus nu of pas in fase 3?"]}),
    "brief-only": lambda s: s.update(brief={"assumptions": ["De klanten staan als extern getekend; de notulen zeggen niet wie ze beheert"]}),
    "icon": lambda s: s["panels"][0]["cards"][0].update(icon="unicorn"),
    "role": lambda s: s["panels"][0].update(role="security"),
    "focus": lambda s: (panel(s, "gateway").update(focus=True), panel(s, "identity").update(focus=True)),
    "rating": lambda s: panel(s, "gateway")["cards"][0].update(rating=3),
    "traceability": lambda s: s.update(sources=[{"id": "notes", "kind": "notes", "ref": "review notes"}]),
    "flows-mean": lambda s: s.pop("flows_mean"),
    "slide-budget": lambda s: s["canvas"].update(profile="slide"),
    "role-fit": lambda s: panel(s, "services").update(role="actor"),
    "placeholder": lambda s: s.update(subtitle="TODO: how the plate makes the claim true"),
    "text-char": lambda s: s["panels"][0]["cards"][0].update(name="Klant\x0bportaal"),
    "story": lambda s: s.update(stories=[{"name": "Straight to the services", "path": ["clients", "gateway"]}]),
    "route-end": lambda s: s.update(stories=[{"name": "Through the gateway", "path": ["clients", "gateway"]}]),
    "orphan": lambda s: s.update(flows=[f for f in s["flows"] if "services" not in (f["from"], f["to"])]),
    "language": lambda s: s["panels"][0]["cards"][0].update(note="leest de productcatalogus"),
}


LONG_CHIP = "Uitzonderingen op een policy lopen altijd via een pull request met review door security"


def skip_two_layers(s):
    """A card in the top layer straight to one in the bottom layer: every way crosses the two layers between."""
    s["flows"].append({"from": "experience.card1", "to": "infra.card2"})


LAYOUT_TRIGGERS = {
    "arrow-crowding": (lambda s: None, "", CROWDED),
    "card-width": (lambda s: panel(s, "erp").update(card_columns=1), "", BEFORE_AFTER),
    "text-overflow": (lambda s: panel(s, "data")["patterns"][0]["tiers"][1].update(note="gestandaardiseerdeproductgegevens"), "", BASE),
    # Panels grow with their content, so only a theme that caps a panel's height can squeeze one.
    "containment": (lambda s: None, "#plate .panel { max-height: 160px; }", BASE),
    "canvas-fit": (lambda s: None, ".titleblock { margin-right: -160px; }", BASE),
    "overlap": (lambda s: None, ".card + .card { margin-top: -30px; }", BASE),
    "type-floor": (lambda s: None, ":root { --t-body: 9px; }", BASE),
    "contrast": (lambda s: None, ":root { --muted: #C8CDD2; }", BASE),
    "arrow-routing": (skip_two_layers, "", LAYERS),
    "arrow-label": (lambda s: s["flows"][0].update(label="OIDC"), "", BASE),
    "arrow-crossing": (lambda s: None, "", SKIP),
    "print-size": (lambda s: s["canvas"].update(size="a4-landscape"), "", BASE),
    # Pentests at the infrastructure layer would run past the rail's end: the rail keeps its spread, and says so
    "rail-layer": (lambda s: panel(s, "security")["cards"][3].update(layer="infra"), "", LAYERS),
    "footer-share": (lambda s: None, "#plate .footer .pb { padding-bottom: 80px; }", BASE),
    "widow": (lambda s: s.update(title="Domains publish each fact once; every consumer reads it from the bus"), "", BASE),
    "paint": (lambda s: None, ".ph-title { letter-spacing: 2px; }", BASE),
    "font": (lambda s: s["panels"][0]["cards"][0].update(note="kantoor in 東京"), "", BASE),
    "network": (lambda s: None, '@font-face { font-family: Remote; src: url("https://192.0.2.1/remote.woff2"); } '
                                '.ph-title { font-family: Remote, Inter; }', BASE),
    "chip-length": (lambda s: panel(s, "security")["chips"][0].update(text=LONG_CHIP),
                    "", LAYERS),
    # A short panel ends with its content; a hole is left only where a panel spans rows (a rail beside four layers).
    "void": (lambda s: panel(s, "security").update(cards=[c for c in panel(s, "security")["cards"] if c.get("id") == "policy"],
                                                   chips=[]), "", LAYERS),
}
# series: test_series.py; archetype: test_scaffold.py; output, browser: test_spec.py
OTHER = {"yaml", "svg-parity", "internal", "browser", "output", "series", "archetype"}


def test_every_check_is_triggered_and_documented():
    assert set(findings.CHECKS) == set(SPEC_TRIGGERS) | set(LAYOUT_TRIGGERS) | OTHER
    assert all(c.hint.endswith(".") for c in findings.CHECKS.values())


def test_lint_fixes_doc_is_generated_from_the_table():
    assert findings.LINT_FIXES.read_text(encoding="utf-8") == findings.lint_fixes_md(), "run: python -m schemantic docs"


@pytest.mark.parametrize("check", sorted(SPEC_TRIGGERS))
def test_spec_check_triggers(check):
    trigger = SPEC_TRIGGERS[check]
    found = sp.check(mutate(*trigger) if isinstance(trigger, tuple) else mutate(trigger))
    assert check in {f["check"] for f in found}


@pytest.mark.parametrize("check", sorted(LAYOUT_TRIGGERS))
def test_layout_check_triggers(check, tmp_path):
    fn, theme, base = LAYOUT_TRIGGERS[check]
    report = pipeline.build(write(tmp_path, mutate(fn, base), "t"), tmp_path, deliver=False, theme_css=theme)
    found = report["errors"] + report["warnings"]
    assert check in {f["check"] for f in found}, [f["check"] for f in found]
    assert all(line["hint"] for line in report["summary"])  # every check's hint, once


def test_routes_that_crowd_a_gutter_as_a_chain_are_found(tmp_path):
    """No stretch has all three side by side, yet the judge saw three lines in one gap: C beside 3, then 5 beside 3."""
    report = pipeline.build(write(tmp_path, CHAINED, "chain"), tmp_path, deliver=False)
    crowding = [w for w in report["warnings"] if w["check"] == "arrow-crowding"]
    assert len(crowding) == 1 and all(a in crowding[0]["detail"] for a in ("airflow -> bronze", "flink -> bronze", "dbt -> gold"))


def test_yaml_triggers(tmp_path):
    (tmp_path / "bad.yaml").write_text('title: "x\n', encoding="utf-8")
    assert [f["check"] for f in sp.read_spec(tmp_path / "bad.yaml")[1]] == ["yaml"]


def test_svg_parity_triggers(tmp_path, monkeypatch):
    real = pipeline.export_svg

    def drop_a_name(layout, spec):  # an exporter that loses one card name: the SVG no longer matches the page
        svg, fonts = real(layout, spec)
        return svg.replace(">Token validatie</text>", "></text>"), fonts
    monkeypatch.setattr(pipeline, "export_svg", drop_a_name)
    report = pipeline.build(write(tmp_path, BASE, "p"), tmp_path, deliver=False)
    assert "svg-parity" in {f["check"] for f in report["errors"]}


def test_internal_triggers(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(pipeline, "build", lambda *a, **k: 1 / 0)
    assert cli.main(["build", str(ROOT / "examples" / "orderplatform-toegang.yaml"), "--out", str(tmp_path)]) == 1
    report = json.loads(capsys.readouterr().out)
    assert [f["check"] for f in report["errors"]] == ["internal"]


# C12: themes
THEME = ROOT / "examples" / "themes" / "warm.css"


def test_theme_recolours_and_adds_a_role(tmp_path):
    spec = mutate(lambda s: panel(s, "identity").update(role="security"))
    assert "role" in {f["check"] for f in sp.check(spec)}  # without the theme the role does not exist
    report = pipeline.build(write(tmp_path, spec, "warm"), tmp_path, theme=THEME)
    assert report["errors"] == [], report["errors"]
    svg = (tmp_path / "warm.svg").read_text(encoding="utf-8").lower()
    assert "#8a1538" in svg and "#7a3412" in svg and "Beveiligingsmaatregelen" in (tmp_path / "warm.svg").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", ["drafting", "candid"])
def test_shipped_themes_build_clean(name, tmp_path):
    """Every theme in examples/themes passes lint (contrast, parity) on the gallery's densest plate; drafting's
    display face is bundled, so the SVG embeds it."""
    report = pipeline.build(write(tmp_path, copy.deepcopy(BASE), name), tmp_path, theme=ROOT / "examples" / "themes" / f"{name}.css")
    assert report["errors"] == [] and report["warnings"] == [], report["errors"] + report["warnings"]
    assert report["parity"]["pixels"] == 0
    if name == "drafting":
        assert any(f.startswith("IBM Plex Sans Condensed") for f in report["fonts"])


def test_theme_path_in_the_spec_is_relative_to_it(tmp_path):
    spec = mutate(lambda s: s["canvas"].update(theme="missing.css"))
    report = pipeline.build(write(tmp_path, spec, "t"), tmp_path, deliver=False)
    assert [(f["check"], f["id"]) for f in report["errors"]] == [("canvas", "canvas.theme")]


def test_an_evened_panel_does_not_stretch_its_cards_into_holes(tmp_path):
    """An eval plate a judge faulted for cards half blank: a panel evened out to its row grows its cards a little, and
    two rows joined only sideways keep the ordinary gap. Under each card's text, at most 40% of the card is empty."""
    def cards(items):
        for it in items:
            if it.get("type") == "card":
                yield it
            yield from cards(it.get("items") or [])

    report = pipeline.build(write(tmp_path, EVENED, "evened"), tmp_path, deliver=False)
    layout = json.loads((tmp_path / "_work" / "evened.layout.json").read_text(encoding="utf-8"))
    blank = {}
    for c in cards(layout["items"]):
        last = max(i["y"] for i in c["items"] if i["kind"] == "text") + 9  # the last line's descent
        blank[c["id"]] = round((c["box"][3] - last) / (c["box"][3] - c["box"][1]), 2)
    assert max(blank.values()) <= 0.4, blank
    # What the cards no longer hide is a real hole beside the panel, and lint says so
    assert ("void", "inladen") in [(w["check"], w["id"]) for w in report["warnings"]]


# C1 and C2: no holes, a low footer, in both canvas modes
@pytest.mark.parametrize("mode", ["fit", "fixed"])
@pytest.mark.parametrize("path", sorted((ROOT / "examples").glob("*.yaml")), ids=lambda p: p.stem)
def test_examples_have_no_voids_and_a_low_footer(path, mode, tmp_path):
    spec = mutate(lambda s: s["canvas"].update(height=mode), sp.load_spec(path))
    report = pipeline.build(write(tmp_path, spec, path.stem), tmp_path, deliver=False)
    limit = 96 if mode == "fit" else 160
    # A fixed canvas the rows cannot fill leaves a band under the footer, which is warned about on its own
    # (test_void_checks_empty_cells_spread_cards_and_a_blank_band); here the holes are those inside the plate.
    inside = {k: v for k, v in report["voids"].items() if k != "canvas"}
    assert max(inside.values()) <= limit, inside
    if mode == "fit":  # an example shows no hole a judge would see: agents copy what the examples do
        assert not [w["detail"] for w in report["warnings"] if w["check"] == "void"]
    boxes = json.loads(Path(report["snapshot"]).read_text(encoding="utf-8"))["boxes"]
    height = float(re.search(r'height="([\d.]+)"', (tmp_path / "_work" / f"{path.stem}.svg").read_text()[:400]).group(1))
    footer = boxes["footer"][3] - boxes["footer"][1]
    # As lint has it (footer-share): a footer of a line or two passes on any plate, since a short plate has nothing left to cut
    assert footer <= max(0.13 * height + 2, FOOTER_FLOOR_PX), f"footer {footer}px of {height}px"


def test_route_end_finds_an_arrow_about_a_card_and_a_card_the_title_names():
    label = mutate(lambda s: s["flows"].append({"from": "clients", "to": "gateway", "label": "routing"}))
    assert any("Routing" in f["detail"] for f in sp.check(label) if f["check"] == "route-end")
    named = mutate(lambda s: s.update(subtitle="Audit log bewaart alles"))
    assert any("Audit log" in f["detail"] for f in sp.check(named) if f["check"] == "route-end")


def test_role_fit_flags_one_thing_in_two_colours():
    spec = mutate(lambda s: panel(s, "clients")["cards"].append({"icon": "server", "name": "Routing"}))
    assert any("one thing" in f["detail"] for f in sp.check(spec) if f["check"] == "role-fit")
    panel(spec, "clients")["cards"][-1]["status"] = "removed"  # what is going away may sit where it was
    assert not any("one thing" in f["detail"] for f in sp.check(spec) if f["check"] == "role-fit")


def test_role_fit_flags_a_mixed_panel_but_not_one_person_beside_tools():
    icons = lambda *names: [{"icon": n, "name": f"Card {i}"} for i, n in enumerate(names)]  # noqa: E731
    mixed = mutate(lambda s: panel(s, "services").update(cards=icons("users", "headset", "server", "database")))
    assert [f["id"] for f in sp.check(mixed) if f["check"] == "role-fit"] == ["services"]
    one = mutate(lambda s: panel(s, "services").update(cards=icons("users", "server", "database", "cloud")))
    assert "role-fit" not in {f["check"] for f in sp.check(one)}


def traced(**extra):
    """The reference plate with one source, and refs on all but what a test leaves off."""
    spec = copy.deepcopy(BASE)
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "review notes", **extra}]
    for p in spec["panels"]:
        p.pop("status", None)
        for ch in p.get("chips", []):
            ch["refs"] = ["notes: line 1"]
        for c in p.get("cards", []):
            c["refs"] = ["notes: line 1"]
            c.pop("status", None)
            c.get("flag", {}).update(refs=["notes: line 1"])
        for pt in p.get("patterns", []):
            pt["refs"] = ["notes: line 1"]
    for c in spec["footer"]["context"]["cards"]:  # context cards are claims too
        c["refs"] = ["notes: line 1"]
    for f in spec["flows"]:
        f["refs"] = ["notes: line 1"]
    return spec


def test_every_arrow_status_and_warning_names_a_source_or_says_it_is_assumed():
    assert "traceability" not in {f["check"] for f in sp.check(traced())}
    spec = traced()
    del spec["flows"][0]["refs"]
    panel(spec, "gateway")["cards"][0]["status"] = "new"
    panel(spec, "services")["chips"][0]["refs"] = []
    ids = {f["id"] for f in sp.check(spec) if f["check"] == "traceability"}
    assert ids == {"flows/0", panel(spec, "gateway")["cards"][0].get("id", "gateway.card0"), "services/chips/0"}
    spec["flows"][0]["assumed"] = "the gateway must reach it"
    assert "flows/0" not in {f["id"] for f in sp.check(spec) if f["check"] == "traceability"}


def test_a_plate_of_assumptions_is_called_out():
    spec = traced()
    for f in spec["flows"]:
        f["assumed"] = "worked out"
        del f["refs"]
    for c in panel(spec, "gateway")["cards"] + panel(spec, "services")["cards"]:
        c["assumed"] = "worked out"
    assert "(plate)" in {f["id"] for f in sp.check(spec) if f["check"] == "traceability"}


def test_a_quote_must_be_in_the_source_it_names(tmp_path):
    (tmp_path / "notes.md").write_text("The **gateway**, as agreed,\nchecks every token.\n", encoding="utf-8")
    spec = traced(path="notes.md")
    found = lambda: [f["id"] for f in sp.source_quotes(spec, tmp_path)]  # noqa: E731
    spec["flows"][0]["refs"] = ["notes: the gateway, as agreed, checks every token"]  # markup and line ends do not count
    assert found() == []
    spec["flows"][0]["refs"] = ["notes: the gateway ... every token"]  # a quote may skip words
    assert found() == []
    spec["flows"][0]["refs"] = ["notes: the gateway retries every token"]
    assert found() == ["flows/0"]
    spec["sources"][0]["path"] = "missing.md"
    assert found() == ["sources/notes"]


def test_a_quote_not_in_the_source_comes_with_the_nearest_line(tmp_path):
    (tmp_path / "notulen.md").write_text("# Overleg\n\nEen ingest-job in Airflow haalt elke nacht de kassa-exports op.\nVerder niets.\n",
                                         encoding="utf-8")
    spec = traced(path="notulen.md")
    spec["flows"][0]["refs"] = ["notes: Airflow haalt de kassa-exports op"]  # a word left out: not a quote
    detail = sp.source_quotes(spec, tmp_path)[0]["detail"]
    assert 'nearest line: "Een ingest-job in Airflow haalt elke nacht de kassa-exports op." (notulen.md:3)' in detail
    spec["flows"][0]["refs"] = ["notes: something else entirely"]
    assert "nearest" not in sp.source_quotes(spec, tmp_path)[0]["detail"]


def test_a_ref_into_a_folder_may_name_a_file(tmp_path):
    (tmp_path / "repo").mkdir()
    (tmp_path / "repo" / "compose.yml").write_text("services: {api: {}}\n", encoding="utf-8")
    spec = traced(path="repo")
    spec["flows"][0]["refs"] = ["notes: compose.yml:1"]
    assert sp.source_quotes(spec, tmp_path) == []
    spec["flows"][0]["refs"] = ["notes: services api"]
    assert sp.source_quotes(spec, tmp_path) == []
    spec["flows"][0]["refs"] = ["notes: kubernetes"]
    assert [f["id"] for f in sp.source_quotes(spec, tmp_path)] == ["flows/0"]


def test_an_assumption_is_marked_on_the_plate_and_listed(tmp_path):
    spec = traced()
    spec["flows"][0].update(assumed="the gateway must reach it", refs=[])
    panel(spec, "services")["cards"][0]["assumed"] = "a name for what the notes describe"
    report = pipeline.build(write(tmp_path, spec, "marked"), tmp_path)
    assert report["errors"] == [], report["errors"]
    assert len(report["assumptions"]) == 2 and "the gateway must reach it" in report["assumptions"][1]
    svg = (tmp_path / "marked.svg").read_text(encoding="utf-8")
    assert "#a86a00" in svg.lower() and "aanname" in svg.lower()
    md = (tmp_path / "marked.md").read_text(encoding="utf-8")
    assert "## Aannames" in md and "[aanname]" in md


def test_a_correction_reports_only_what_it_changed(tmp_path):
    path = write(tmp_path, BASE, "plate")
    assert cli.main(["baseline", str(path), "--out", str(tmp_path)]) == 1  # nothing delivered yet
    assert pipeline.build(path, tmp_path)["since_baseline"] is None
    assert pipeline.set_baseline(path, tmp_path)["errors"] == []
    corrected = mutate(lambda s: panel(s, "services")["cards"][0].update(name="Producten"))
    since = pipeline.build(write(tmp_path, corrected, "plate"), tmp_path)["since_baseline"]
    assert [line[:11] for line in since["removed"]] == ["- Catalog —"] and [line[:13] for line in since["added"]] == ["- Producten —"]
    assert since["parts_changed"] == ["services"] and since["parts_moved"] == []


def test_a_correction_shows_an_arrow_that_now_points_elsewhere(tmp_path):
    """An automatic card id follows its position: dropping a card repoints the arrow to the next, and the names show it."""
    base = mutate(lambda s: s["flows"].append({"from": "clients", "to": "identity.card1"}))
    path = write(tmp_path, base, "plate")
    pipeline.build(path, tmp_path)
    pipeline.set_baseline(path, tmp_path)
    corrected = copy.deepcopy(base)
    panel(corrected, "identity")["cards"].pop(0)
    since = pipeline.build(write(tmp_path, corrected, "plate"), tmp_path)["since_baseline"]
    assert any("Service accounts" in line and "→" in line for line in since["removed"])
    assert any("Audit log" in line and "→" in line for line in since["added"])


def test_the_correction_eval_grades_stray_edits():
    sys.path.insert(0, str(ROOT / "evals"))
    import corrections

    before = sp.load_spec(ROOT / "examples" / f"{corrections.EVENTS}.yaml")
    assert corrections.stray(before, before, []) == []
    after = copy.deepcopy(before)
    panel(after, "search")["cards"][0]["name"] = "Product search index"
    panel(after, "ops")["cards"].reverse()  # order does not count
    assert corrections.CASES["rename"][3](after)
    assert corrections.stray(before, after, corrections.CASES["rename"][2]) == []
    after["title"] = "Something else"
    assert corrections.stray(before, after, corrections.CASES["rename"][2]) == ["title"]


def test_a_ref_may_quote_a_todo_but_a_starter_ref_is_a_placeholder():
    spec = mutate(lambda s: panel(s, "services")["cards"][0].update(refs=["tf: TODO in terraform/main.tf"]))
    assert "placeholder" not in {f["check"] for f in sp.check(spec)}
    panel(spec, "services")["cards"][0]["refs"] = ["notes: TODO"]
    assert "placeholder" in {f["check"] for f in sp.check(spec)}


def test_a_repeated_hint_is_given_once_and_summed_up():
    """A fresh starter has dozens of TODOs: the report gives their hint once, and a summary line per check, errors
    first, says how many there are and what to try."""
    issues = [findings.finding("placeholder", f"panels/{n}", "still a placeholder") for n in range(3)]
    issues += [findings.finding("void", "data", "empty", level="warning"), findings.finding("story", "stories/0", "breaks")]
    r = findings.grouped(issues)
    assert [f.get("hint") is not None for f in r["errors"]] == [True, False, False, True]
    assert [(line["check"], line["level"], line["count"]) for line in r["summary"]] == [
        ("placeholder", "error", 3), ("story", "error", 1), ("void", "warning", 1)]
    assert all(line["hint"] == findings.CHECKS[line["check"]].hint for line in r["summary"])


def test_a_table_row_has_one_cell_per_column():
    table = {"type": "table", "columns": ["Service", "Owner"], "rows": [["Desk", "Harbour"], ["Shop"]]}
    spec = mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append(table))
    assert any(f["check"] == "pattern" and "table row 2 has 1 cells for 2 columns" in f["detail"] for f in sp.check(spec))


def test_a_table_states_facts_so_it_names_a_source():
    table = {"type": "table", "columns": ["Service", "Owner"], "rows": [["Desk", "Harbour"]]}
    spec = mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append(table))
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "Review"}]
    assert any(f["detail"].startswith("table in panel") for f in sp.traceability(spec))
    table = {**table, "assumed": "from the rota"}
    panel(spec, "gateway")["patterns"][-1] = table
    assert not any(f["detail"].startswith("table in panel") for f in sp.traceability(spec))
    assert any("from the rota" in item for item in sp.assumed_items(spec))


EVERY_PATTERN = [
    ({"type": "tier-strip", "tiers": [{"tier": "bronze", "name": "Raw", "note": "as landed"}, {"tier": "gold", "name": "Served"}]},
     ["  Raw — as landed", "  Served"]),
    ({"type": "process-strip", "steps": [{"name": "Pack", "note": "by hand"}, {"name": "Scan"}, {"name": "Ship"}]},
     ["  1. Pack — by hand", "  2. Scan", "  3. Ship"]),
    ({"type": "tree", "lines": ["orders/", "  bronze/"]}, ["  orders/", "    bronze/"]),
    ({"type": "matrix", "columns": ["Read", "Write"], "rows": [{"name": "Desk", "cells": ["full", "none"]}], "key": {"none": "refused"}},
     ["  Desk — Read: full, Write: refused"]),
    ({"type": "table", "columns": ["Service", "Owner"], "rows": [["Desk", "Harbour"]]}, ["  Desk | Harbour"]),
    ({"type": "fields", "fields": [{"name": "order_id", "type": "uuid", "key": "primary"}]}, ["  PK order_id: uuid"]),
    ({"type": "metric", "metrics": [{"value": "99.9%", "label": "availability", "note": "a month"}]}, ["  99.9% availability — a month"]),
]


@pytest.mark.parametrize(("pattern", "rows"), EVERY_PATTERN, ids=lambda v: v["type"] if isinstance(v, dict) else "")
def test_every_pattern_reaches_the_outline_and_the_source_checks(pattern, rows):
    from schemantic.html import build_html
    from schemantic.outline import lines, markdown

    def with_pattern(**extra):
        spec = mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append({**pattern, "caption": "Held here", **extra}))
        spec["canvas"]["lang"] = "en"
        return spec

    def unsourced(spec):
        return [f for f in sp.traceability(spec) if f["id"].startswith(f"gateway.{pattern['type']}")]

    outline = lines(with_pattern())
    head = outline.index("  Held here:" if pattern["type"] != "table" else "  Held here: Service | Owner")
    assert outline[head + 1:head + 1 + len(rows)] == [f"  {row}" for row in rows]
    assert f"  - {rows[0].strip()}" in markdown(with_pattern())

    spec = with_pattern()
    assert not sp.schema_errors(spec)
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "Review"}]
    assert unsourced(spec)

    spec = with_pattern(assumed="from the rota")
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "Review"}]
    assert not sp.schema_errors(spec)
    assert not unsourced(spec)
    assert "tag-assumed" in build_html(spec)
    assert any("  Held here [assumed]" in line for line in lines(spec))


def test_a_metric_always_names_its_source():
    metric = {"type": "metric", "metrics": [{"value": "99.9%", "label": "availability"}]}
    assert any(f["check"] == "pattern" and "a metric states numbers" in f["detail"]
               for f in sp.check(mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append(metric))))
    for backed in ({**metric, "refs": ["review: table 1"]}, {**metric, "assumed": "from last year"}):
        spec = mutate(lambda s, pt=backed: panel(s, "gateway").setdefault("patterns", []).append(pt))
        assert not any("a metric states numbers" in f["detail"] for f in sp.check(spec))


def test_a_rating_names_its_source_and_the_plate_says_what_it_means():
    from schemantic.html import legend_entries
    from schemantic.outline import lines

    def rated(**extra):
        return mutate(lambda s: panel(s, "gateway")["cards"][0].update(rating=3, **extra))

    details = [f["detail"] for f in sp.check(rated()) if f["check"] == "rating"]
    assert len(details) == 2 and "rating_ref" in details[0] and "1 and 5" in details[1]
    spec = rated(rating_ref="review: level 3")
    spec["rating_means"] = "Maturity: 1 low, 5 high"
    assert not [f for f in sp.check(spec) if f["check"] == "rating"]
    assert any("[3/5]" in line for line in lines(spec))
    assert {"kind": "rating", "key": "rating", "label": "Maturity: 1 low, 5 high"} in legend_entries(spec, sp.load_locale("en"))
    spec["sources"] = [{"id": "review", "kind": "document", "ref": "Review"}]
    assert not any(f["detail"].startswith("rating") for f in sp.traceability(spec))
    panel(spec, "gateway")["cards"][0].pop("rating_ref")
    assert any(f["detail"].startswith("rating 3") for f in sp.traceability(spec))


def test_a_pattern_without_a_caption_is_named_in_the_plates_language():
    from schemantic.outline import lines

    spec = mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append({"type": "tree", "lines": ["orders/"]}))
    assert "  Boom:" in lines(spec)
    spec["canvas"]["lang"] = "en"
    assert "  Tree:" in lines(spec)


def test_fields_name_a_source_and_their_keys_reach_the_legend():
    fields = {"type": "fields", "fields": [{"name": "order_id", "type": "uuid", "key": "primary"}, {"name": "status"}]}
    spec = mutate(lambda s: panel(s, "gateway").setdefault("patterns", []).append(fields))
    assert not sp.schema_errors(spec)
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "Review"}]
    assert any(f["detail"].startswith("fields in panel") for f in sp.traceability(spec))
    from schemantic.html import legend_entries
    keys = [e["key"] for e in legend_entries(spec, sp.load_locale("en")) if e["kind"] == "field-key"]
    assert keys == ["primary"]


def test_replay_sorts_a_judges_defect_by_the_question_it_answers():
    sys.path.insert(0, str(ROOT / "evals"))
    import replay

    kinds = replay.judged_kinds({"defects": ["Q5 Holes (part 1): the cards float apart", "Path: the route stops short",
                                             "Truth / Open ends: Q1 is not a question the source raises", "The plate is fine"],
                                 "invented": ["Order feed, a card the plan does not name"]})
    assert {k: len(v) for k, v in kinds.items()} == {"holes": 1, "path": 1, "truth": 2, "other": 1}
    assert set(replay.ABOUT.values()) <= {k for k, _ in replay.KINDS}


def test_a_gap_a_judge_sees_below_a_short_zone_is_reported(tmp_path):
    """Lint warned from 96 px; on the judged plates every gap of 48 px or more below a panel or zone was faulted."""
    spec = sp.load_spec(ROOT / "examples" / "kliniek-zones.yaml")
    panel(spec, "proxy")["cards"].pop()  # the card that brings the datacentre level with the cloud account
    report = pipeline.build(write(tmp_path, spec, "short-zone"), tmp_path, deliver=False)
    found = [w for w in report["warnings"] if w["check"] == "void"]
    assert [w["id"] for w in found] == ["zone.dc"] and 48 < int(found[0]["detail"].split("px")[0]) < 96


def test_the_grader_takes_an_assumed_card_and_a_second_name_as_the_judges_do():
    sys.path.insert(0, str(ROOT / "evals"))
    import grade

    inputs = "Paper pick lists are removed. The WMS books shipments with the carrier."
    cards = [{"name": "Pick list printing", "assumed": "the plan says only that paper lists go"}, {"name": "Order feed"},
             {"name": "Carrier shipments"}, {"name": "Label printer", "refs": ["plan: books shipments with the carrier"]}]
    assert grade.invented_cards(cards, inputs) == ["Order feed"]
    assert grade.missing(["serverless", "virtual machines|VMs", "Kubernetes"], "Serverless beats VMs on cost") == ["Kubernetes"]


def lint_with(tmp_path, theme, base=BASE):
    tmp_path.mkdir(parents=True, exist_ok=True)
    report = pipeline.build(write(tmp_path, base, "t"), tmp_path, deliver=False, theme_css=theme)
    return report["errors"] + report["warnings"]


def test_a_theme_in_modern_colour_syntax_lints(tmp_path):
    """oklch() and color-mix() reach the page in their own syntax; the contrast lint converts them, never crashes."""
    found = lint_with(tmp_path, ":root { --ink: oklch(30% 0.05 250); --muted: color-mix(in srgb, #4F5D6E 90%, black); }")
    assert not {"internal", "contrast"} & {f["check"] for f in found}, found


def test_a_translucent_background_is_composited_over_what_is_behind_it(tmp_path):
    found = lint_with(tmp_path, ":root { --tag-new-bg: rgba(0, 0, 0, 0.04); }")
    assert "contrast" not in {f["check"] for f in found}, found


def test_text_the_router_draws_is_checked_for_contrast(tmp_path):
    labels = lint_with(tmp_path / "labels", ":root { --muted: #E0E0E0; }")
    assert any(f["check"] == "contrast" and f["id"].startswith("flows/") for f in labels), labels
    swimlane = sp.load_spec(ROOT / "examples" / "incident-swimlane.yaml")
    steps = lint_with(tmp_path / "steps", ":root { --step: #C8CDD2; }", swimlane)
    assert any(f["check"] == "contrast" and f["id"].startswith("flows/") for f in steps), steps


def test_a_context_card_is_held_to_the_same_rules_as_a_body_card():
    spec = traced()
    extra = {"name": "Unsourced claim", "status": "new", "rating": 3}
    spec["footer"]["context"]["cards"].append(dict(extra))
    found = {(f["check"], f["detail"].split(";")[0]) for f in sp.check(spec)}
    assert ("rating", "the plate has ratings but does not say what 1 and 5 mean") in found
    assert any(c == "traceability" and "Unsourced claim" in d for c, d in found), found
    spec["footer"]["context"]["cards"][-1] = dict(extra, assumed="a guess", rating_ref="notes: line 1")
    spec["rating_means"] = "1 weak, 5 strong"
    assert "Unsourced claim: a guess" in sp.assumed_items(spec)


def test_two_sources_cannot_share_an_id():
    spec = traced()
    spec["sources"].append({"id": "notes", "kind": "notes", "ref": "other notes"})
    assert [(f["check"], f["id"]) for f in sp.check(spec)] == [("id", "sources/1")]


def test_a_quote_is_whole_words_in_one_file(tmp_path):
    (tmp_path / "repo").mkdir()
    (tmp_path / "repo" / "a.md").write_text("The parser concatenates tokens.\n", encoding="utf-8")
    (tmp_path / "repo" / "b.md").write_text("The cache is warm.\n", encoding="utf-8")
    texts = sp.source_text(tmp_path / "repo")
    assert sp.quote_found("concatenates tokens", tmp_path / "repo", texts)
    assert not sp.quote_found("cat", tmp_path / "repo", texts)  # part of a word
    assert not sp.quote_found("tokens ... cache is warm", tmp_path / "repo", texts)  # across two files
    (tmp_path / "secret.md").write_text("x", encoding="utf-8")
    assert not sp.quote_found("../secret.md", tmp_path / "repo", texts)  # a path outside the folder is no ref


@pytest.mark.skipif(sys.platform == "win32", reason="no FIFOs")
def test_a_source_that_is_no_regular_file_is_reported_not_read(tmp_path):
    import os
    os.mkfifo(tmp_path / "pipe")
    spec = traced(path="pipe")
    spec["flows"][0]["refs"] = ["notes: anything"]
    found = sp.source_quotes(spec, tmp_path)  # reading a FIFO would block forever
    assert [(f["id"], f["level"]) for f in found] == [("sources/notes", "warning")]
    assert "not a regular file" in found[0]["detail"]


def test_a_swimlane_step_says_its_phase():
    spec = sp.load_spec(ROOT / "examples" / "incident-swimlane.yaml")
    card = next(c for p in spec["panels"] for c in p.get("cards", []) if c.get("id") == "ack")
    card.pop("col")
    assert [(f["check"], f["id"]) for f in sp.check(spec)] == [("layout", "ack")]


@pytest.mark.parametrize("example", ["platform-org-hierarchy", "orderplatform-toegang"])
def test_a_placement_key_is_refused_where_the_layout_does_not_read_it(example):
    spec = sp.load_spec(ROOT / "examples" / f"{example}.yaml")
    spec["panels"][0]["cards"][0].update(col=3, row=7, span=2)
    found = [f for f in sp.check(spec) if f["check"] == "layout"]
    assert found and "`col`, `row`, `span`" in found[0]["detail"], found


def test_the_report_opens_with_whether_the_plate_may_be_delivered():
    clean = {"errors": [], "warnings": [{"check": "flows-mean", "id": "(plate)"}], "review": None}
    assert findings.readiness(clean) == {"ready": True, "next": "Ready to deliver."}
    holes = dict(clean, warnings=[{"check": "void", "id": "bron"}, {"check": "void", "id": "ingest"}])
    verdict = findings.readiness(holes)
    assert not verdict["ready"] and "void on bron, ingest" in verdict["next"] and "why" in verdict["next"]
    assert not findings.readiness(dict(clean, errors=[{"check": "flow", "id": "flows/0"}]))["ready"]
    assert "review" in findings.readiness(dict(clean, review=[{"path": "x.png"}]))["next"]
    sheets = findings.readiness(dict(clean, review=[{"path": "o.png"}, {"path": "/w/s1.png"}, {"path": "/w/s2.png"}]))["next"]
    assert "these 2 images" in sheets and "/w/s1.png /w/s2.png" in sheets  # named, so none is skipped
    # A warning kept for a reason still leaves crops to read: in an eval round, every run that kept one skipped them
    assert "crop" in findings.readiness(dict(holes, review=[{"path": "x.png"}]))["next"]


def test_a_build_report_starts_with_ready_and_next(tmp_path):
    report = pipeline.build(write(tmp_path, BASE, "r"), tmp_path, deliver=False)
    assert list(report)[1:3] == ["ready", "next"] and report["ready"], report["next"]


@pytest.mark.parametrize("theme", ["</style><script>window.__x = 1</script><style>", "</STYLE >", ":root{} <!-- x"])
def test_a_theme_is_css_only(theme, tmp_path):
    report = pipeline.build(write(tmp_path, BASE, "t"), tmp_path, deliver=False, theme_css=theme)
    assert [(f["check"], f["id"]) for f in report["errors"]] == [("canvas", "canvas.theme")]
    assert report["svg"] is None and report["parity"] is None  # refused before a page is opened
