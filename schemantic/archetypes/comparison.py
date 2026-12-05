"""comparison: which option, and why. Options as columns under a band, criteria as rows, a card in every cell with the
verdict; the option the plate recommends is marked and tinted down through every criterion. Built on the swimlane: the
same rows and columns, read as a table."""
from __future__ import annotations

from ..findings import finding
from . import GridSpec
from .swimlane import Swimlane

VERDICT_ICONS = ("circle-check", "alert-triangle", "circle-x")
MEANING = {"circle-check": "good", "alert-triangle": "mixed", "circle-x": "bad"}


class Comparison(Swimlane):
    name = "comparison"
    required = frozenset({"criteria", "options"})
    allowed = frozenset({"criteria", "options", "pick", "verdicts", "chips_at"})
    card_keys = frozenset({"col"})
    legend_roles = False
    cards_are_things = False

    def placed(self, spec: dict) -> list[str]:
        return spec["layout"]["criteria"]

    def validate(self, spec: dict) -> list[dict]:
        lay, out = spec["layout"], []
        n = len(lay["options"])
        if lay.get("pick") and not 1 <= lay["pick"] <= n:
            out.append(finding("layout", "layout.pick", f"pick is option {lay['pick']}; there are {n}"))
        for p in spec["panels"]:
            if p["id"] not in lay["criteria"]:
                continue
            cols = [c.get("col") for c in p.get("cards", [])]
            missing = [lay["options"][i] for i in range(n) if i + 1 not in cols]
            if missing:
                out.append(finding("layout", p["id"], f"no verdict for {', '.join(missing)}: a criterion has one card per "
                                   "option, its `col` naming the option"))
            if len([c for c in cols if c]) != len({c for c in cols if c}) or any(c and c > n for c in cols):
                out.append(finding("layout", p["id"], f"one card per option, with `col` from 1 to {n}"))
            for i, c in enumerate(p.get("cards", [])):
                if c.get("decides") and c.get("icon") not in VERDICT_ICONS:
                    out.append(finding("layout", c.get("id") or f"{p['id']}.card{i}", "a decisive card is drawn in its "
                                       f"verdict's colour; give it a verdict icon ({', '.join(VERDICT_ICONS)})"))
        return out

    def legend(self, spec: dict, labels: dict) -> list[dict]:
        """What each verdict icon used means, whether a verdict settles the choice, and then, once, whose verdicts they
        are: a verdict is a judgement, and a reader takes it for the sources' own unless the plate says whose it is."""
        cards = [c for p in spec["panels"] if p["id"] in spec["layout"]["criteria"] for c in p.get("cards", [])]
        shown = [i for i in VERDICT_ICONS if i in {c.get("icon") for c in cards}]
        if not shown:
            return []
        out = [{"kind": "verdict", "key": f"verdict_{MEANING[i]}", "icons": [i], "label": labels[f"verdict_{MEANING[i]}"]}
               for i in shown]
        if any(c.get("decides") for c in cards):
            out.append({"kind": "decides", "key": "decides", "label": labels["decides"]})
        return out + [{"kind": "note", "key": "verdict", "label": spec["layout"].get("verdicts") or labels["verdict"]}]

    def grid(self, spec: dict) -> GridSpec:
        lay = spec["layout"]
        # No arrow runs between criteria, so the rows sit closer than the cards of a row: one table, not four. A tall
        # canvas puts its spare height above the footer, not between the rows.
        return GridSpec(rows=[["_options"]] + [[c] for c in lay["criteria"]], columns=["minmax(0, 1fr)"],
                        bands={"_options": lay["options"]}, marks={"_options": lay["pick"]} if lay.get("pick") else {},
                        mark_label="pick", gutter_y="var(--table-gap)", rows_spread=False)

    def standalone(self, spec: dict) -> set[str]:
        return set(spec["layout"]["criteria"])

    def panel_defaults(self, spec: dict, panel: dict) -> dict:
        lay = spec["layout"]
        if panel["id"] not in lay["criteria"]:
            return {}
        return {"lane": True, "role": "frame", "verdicts": True, "card_columns": len(lay["options"]),
                **({"now": lay["pick"]} if lay.get("pick") else {})}


ARCHETYPE = Comparison()
