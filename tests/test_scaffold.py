"""The skill's own tools: starters (`schemantic new`) and review crops (`build --review`)."""
import copy
import json
import re
from pathlib import Path

import pytest
import yaml
from conftest import ROOT, archetypes, sp
from PIL import Image
from test_render import run, write

from schemantic import review, scaffold


def filled(v):
    """A starter as an author fills it in: every TODO replaced by the guidance that follows it, nothing else."""
    if isinstance(v, str):
        return re.sub(r"\bTODO:?\s*", "", v).strip() or "Filled"
    if isinstance(v, dict):
        return {k: filled(x) for k, x in v.items()}
    if isinstance(v, list):
        return [filled(x) for x in v]
    return v


@pytest.mark.parametrize("name", archetypes.BUILT)
def test_a_starter_fails_only_on_its_todos(name):
    """Every part a finished plate needs is in the starter, valid for its archetype; only the TODOs keep it from building."""
    spec = yaml.safe_load(scaffold.starter(name))
    found = [f for f in sp.check(spec) if f["level"] == "error"]
    assert found and {f["check"] for f in found} == {"placeholder"}
    assert {"brief", "sources", "footer"} <= set(spec)
    arche = archetypes.get(name)
    if not arche.standalone(spec) or name == "sequence":  # a layout where position says it all, or the tree draws it, needs no flows
        assert {"flows", "flows_mean"} <= set(spec)


@pytest.mark.parametrize("name", archetypes.BUILT)
def test_a_filled_starter_builds_clean(name, tmp_path):
    code, report = run("lint", write(tmp_path, filled(yaml.safe_load(scaffold.starter(name))), name), "--out", tmp_path)
    assert (code, report["errors"], report["warnings"]) == (0, [], [])


def test_new_writes_a_starter_and_never_overwrites(tmp_path):
    target = tmp_path / "plates" / "mine.yaml"
    code, report = run("new", "swimlane", target, "--lang", "nl")
    assert code == 0 and report["todo"] > 0 and target.exists()
    spec = sp.load_spec(target)
    assert (spec["archetype"], spec["canvas"]["lang"]) == ("swimlane", "nl")
    target.write_text("mine", encoding="utf-8")
    code, report = run("new", "swimlane", target)
    assert code == 1 and [e["check"] for e in report["errors"]] == ["yaml"] and target.read_text(encoding="utf-8") == "mine"
    code, report = run("new", "banded-matrix", tmp_path / "other.yaml")
    assert code == 1 and [e["check"] for e in report["errors"]] == ["archetype"]


def test_the_parts_of_a_series_keep_their_own_crops(tmp_path):
    spec = sp.load_spec(ROOT / "examples" / "kliniek-zones.yaml")
    _, first = run("build", write(tmp_path, spec, "one"), "--out", tmp_path / "out", "--review")
    _, second = run("build", write(tmp_path, spec, "two"), "--out", tmp_path / "out", "--review")
    assert all(Path(c["path"]).exists() for c in first["review"] + second["review"])
    assert Path(first["review"][0]["path"]) != Path(second["review"][0]["path"])
    assert len(second["review"]) == len(first["review"])  # a part built second is not compared with the part before it


def test_a_placeholder_is_named_by_its_path():
    spec = sp.load_spec(ROOT / "examples" / "kliniek-zones.yaml")
    spec["panels"][1]["cards"][0]["note"] = "TODO: what it does"
    assert [(f["check"], f["id"]) for f in sp.check(spec) if f["check"] == "placeholder"] == [
        ("placeholder", "panels/1/cards/0/note")]


def test_a_long_part_is_cut_into_overlapping_pieces_and_the_title_block_is_not():
    wide = [40, 600, 1560, 900]  # a panel spanning the plate
    cut = review.pieces(wide, 1600, 1200)
    assert len(cut) == 2 and cut[0][0] == wide[0] - review.MARGIN and cut[-1][2] == wide[2] + review.MARGIN
    assert cut[0][2] - cut[1][0] == pytest.approx(review.OVERLAP)
    assert all((x1 - x0) * review.MIN_SCALE <= review.LONG_EDGE for x0, _, x1, _ in cut)
    assert len(review.pieces(wide, 1600, 1200, whole=True)) == 1


def test_review_writes_a_readable_crop_of_every_part(tmp_path):
    path = ROOT / "examples" / "kliniek-zones.yaml"
    code, report = run("lint", path, "--out", tmp_path, "--review")
    assert code == 0
    crops = report["review"]
    parts = [q.split(",")[0] for c in crops for q in c.get("parts", [c["part"]])]
    panels = [p["id"] for p in sp.load_spec(path)["panels"]]
    assert parts[:2] == ["the whole plate", "titleblock"] and parts[-1] == "footer" and set(panels) <= set(parts)
    for c in crops:
        size = Image.open(c["path"]).size
        assert max(size) <= (review.SHEET if "parts" in c else review.LONG_EDGE)
        assert c["part"] in ("the whole plate", "titleblock") or "parts" in c or c["scale"] >= review.MIN_SCALE
    # Packed on sheets, the parts take fewer reads than there are crops on disk
    on_disk = list(Path(crops[0]["path"]).parent.glob("[0-9]*.png"))
    assert len(crops) < len(on_disk) / 2


def test_a_part_that_only_moved_is_unchanged():
    """Parts are compared from their own corner: a row that grows pushes the rows below down without changing them,
    while new text in a card changes its panel, and only that one."""
    spec = sp.load_spec(ROOT / "examples" / "orderplatform-toegang.yaml")
    old = json.loads((ROOT / "tests" / "snapshots" / "orderplatform-toegang.json").read_text(encoding="utf-8"))
    assert review.changed_parts(None, old, spec) is None and review.changed_parts(old, old, spec) == []
    down = copy.deepcopy(old)
    down["boxes"] = {k: [x0, y0 + 40, x1, y1 + 40] for k, (x0, y0, x1, y1) in old["boxes"].items()}
    down["text"] = [[x, y + 40, t] for x, y, t in old["text"]]
    down["flows"] = [dict(f, points=[[x, y + 40] for x, y in f["points"]]) for f in old["flows"]]
    assert review.changed_parts(old, down, spec) == []
    x0, y0, x1, y1 = old["boxes"]["gateway.card0"]
    edited = copy.deepcopy(old)
    edited["text"] = [[x, y, t + "!" if x0 <= x <= x1 and y0 <= y <= y1 else t] for x, y, t in old["text"]]
    assert review.changed_parts(old, edited, spec) == ["gateway"]


def test_a_second_review_crops_only_what_changed(tmp_path):
    spec = sp.load_spec(ROOT / "examples" / "orderplatform-toegang.yaml")
    path = write(tmp_path, spec, "plate")
    run("lint", path, "--out", tmp_path, "--review")
    spec["panels"][1]["cards"][0]["note"] = spec["panels"][1]["cards"][0]["note"].replace("medewerkers", "werknemers")
    write(tmp_path, spec, "plate")
    _, report = run("lint", path, "--out", tmp_path, "--review")
    assert report["changed"] == [spec["panels"][1]["id"]]
    assert [c["part"] for c in report["review"]] == ["the whole plate", spec["panels"][1]["id"]]
    # The crops of the rest are still there and still listed, so a model that rebuilt before reading them loses nothing
    others = {c["part"].split(",")[0]: c["path"] for c in report["review_unchanged"]}
    assert spec["panels"][0]["id"] in others and Path(others[spec["panels"][0]["id"]]).exists()
    _, report = run("lint", path, "--out", tmp_path, "--review", "all")
    assert len(report["review"]) > 2 and report["review_unchanged"] == []


def test_todo_inside_the_authors_own_text_is_not_a_placeholder():
    spec = sp.load_spec(ROOT / "examples" / "kliniek-zones.yaml")
    spec["panels"][1]["cards"][0]["name"] = "TODO app"
    spec["sources"] = [{"id": "notes", "kind": "notes", "ref": "the backlog", "path": "docs/TODO.md"}]
    assert [f for f in sp.check(spec) if f["check"] == "placeholder"] == []


def test_a_new_spec_carries_no_absolute_path():
    # Not tmp_path: CI puts it inside the checkout (--basetemp), where a spec does get a relative pointer.
    elsewhere = Path(ROOT.anchor) / "elsewhere" / "plates" / "mine.yaml"
    assert "$schema" not in scaffold.starter("column-flow", path=elsewhere)
    inside = scaffold.starter("column-flow", path=ROOT / "docs" / "plates" / "mine.yaml")
    assert "$schema=../../schemantic/schema/plate.schema.json" in inside.splitlines()[0]
    assert str(ROOT) not in inside


@pytest.mark.parametrize("name", archetypes.BUILT)
def test_an_untouched_starter_gives_no_role_fit_warning(name):
    assert [f for f in sp.check(yaml.safe_load(scaffold.starter(name))) if f["check"] == "role-fit"] == []
