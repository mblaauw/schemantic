"""The series check: parts read as one story, so they must agree with each other (schemantic series)."""
import copy

import yaml
from conftest import ROOT, sp

from schemantic.series import series_findings

BASE = sp.load_spec(ROOT / "examples" / "orderplatform-toegang.yaml")  # part 2 of 3 of "orderplatform", in Dutch


def parts(tmp_path, *changes):
    paths = []
    for n, change in enumerate(changes, 1):
        spec = copy.deepcopy(BASE)
        spec["canvas"]["part"] = n
        change(spec)
        path = tmp_path / f"part{n}.yaml"
        path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
        paths.append(path)
    return paths


def where(found):
    return sorted((f["level"], f["id"]) for f in found)


def test_agreeing_parts_pass_and_a_missing_one_is_named(tmp_path):
    assert where(series_findings(parts(tmp_path, lambda s: None, lambda s: None))) == \
        [("warning", "part1.yaml: canvas.series")]  # part 3 of 3 is not among the files


def test_one_thing_keeps_one_colour(tmp_path):
    def as_people(s):
        next(p for p in s["panels"] if p["id"] == "services")["role"] = "actor"
    found = series_findings(parts(tmp_path, lambda s: None, as_people, lambda s: None))
    assert [(f["level"], f["detail"].split("'")[1]) for f in found if f["level"] == "error"][0] == ("error", "domeinservices")


def test_language_numbering_and_arrows_must_agree(tmp_path):
    def english(s):
        s["canvas"]["lang"] = "en"

    def again(s):
        s["canvas"]["part"] = 1
        s["flows_mean"] = "data"
    found = series_findings(parts(tmp_path, lambda s: None, english, again))
    assert ("error", "part2.yaml: canvas.lang") in where(found)
    assert ("error", "part3.yaml: canvas.part") in where(found)
    assert ("warning", "part3.yaml: flows_mean") in where(found)


def test_an_example_part_alone_names_only_its_missing_parts(tmp_path):
    found = series_findings([ROOT / "examples" / "orderplatform-toegang.yaml"])
    assert [f for f in found if f["level"] == "error"] == []


def test_a_part_is_checked_with_its_own_theme(tmp_path):
    """A role the theme defines is valid in each part, so the series check must load the theme too."""
    (tmp_path / "warm.css").write_text((ROOT / "examples" / "themes" / "warm.css").read_text(encoding="utf-8"), encoding="utf-8")

    def themed(s):
        s["canvas"]["theme"] = "warm.css"
        next(p for p in s["panels"] if p["id"] == "identity")["role"] = "security"
    found = series_findings(parts(tmp_path, themed, themed))
    assert [f for f in found if f["level"] == "error"] == []


def test_roles_are_compared_as_drawn(tmp_path):
    """A capability map draws every panel as a frame: the role written in its spec is no colour to keep."""
    cap = sp.load_spec(ROOT / "examples" / "retail-capability-map.yaml")
    cap["canvas"].update(series="mixed", part=1, of=2, lang="nl")
    cap["panels"][0]["role"] = "data"
    other = copy.deepcopy(BASE)
    other["canvas"].update(series="mixed", part=2, of=2)
    other["panels"][0]["cards"][0]["name"] = cap["panels"][0]["title"]
    paths = []
    for n, spec in enumerate((cap, other), 1):
        paths.append(tmp_path / f"m{n}.yaml")
        paths[-1].write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    found = series_findings(paths)
    assert [f for f in found if f["level"] == "error"] == [], found


def test_a_failing_part_says_why(tmp_path):
    missing = series_findings([tmp_path / "nonexist.yaml"])
    assert missing[0]["detail"].startswith("no such file") and "path" in missing[0]["hint"]

    def broken(s):
        s["flows"].append({"from": "gateway", "to": "nowhere"})
    failing = series_findings(parts(tmp_path, broken))
    assert "first flow" in failing[0]["detail"] and failing[0]["hint"] != missing[0]["hint"]
