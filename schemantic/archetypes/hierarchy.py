"""hierarchy: what is made of what, or who reports to whom. A tree drawn top down from `root` by the `children` of
each panel; a parent spans the columns of everything under it, so each child sits below its parent. The arrows follow
from the tree: flows on the spec are only for what cuts across it."""
from __future__ import annotations

from ..findings import finding
from . import Archetype, GridSpec

MAX_LEVELS, MAX_LEAVES = 4, 8


class Hierarchy(Archetype):
    name = "hierarchy"
    required = frozenset({"root", "children"})
    allowed = frozenset({"root", "children", "assumed", "chips_at"})
    legend_keys = {"mean_control": "mean_leads"}
    level_rows = True

    def children(self, spec: dict) -> dict[str, list[str]]:
        return spec["layout"]["children"]

    def placed(self, spec: dict) -> list[str]:
        return [spec["layout"]["root"]] + [c for kids in self.children(spec).values() for c in kids]

    def validate(self, spec: dict) -> list[dict]:
        lay, out = spec["layout"], []
        for parent in self.children(spec):
            if parent not in self.placed(spec):
                out.append(finding("layout", f"layout.children.{parent}", f"'{parent}' has children but is not in the tree"))
        kids = {c for cs in self.children(spec).values() for c in cs}
        out += [finding("layout", f"layout.assumed.{pid}", f"'{pid}' has no line to a parent to mark as assumed")
                for pid in lay.get("assumed") or {} if pid not in kids]
        if out or len(set(self.placed(spec))) != len(self.placed(spec)):
            return out  # a panel placed twice is reported with the shared placement checks
        levels = self.levels(spec)
        if len(levels) > MAX_LEVELS:
            out.append(finding("layout", "layout.children",
                               f"{len(levels)} levels; a plate holds {MAX_LEVELS}: draw the deepest branch on a plate of its own"))
        if (n := len(self.leaves(spec, lay["root"]))) > MAX_LEAVES:
            out.append(finding("layout", "layout.children",
                               f"{n} panels at the ends of the tree; a plate holds {MAX_LEAVES}: split it into a series"))
        return out

    def leaves(self, spec: dict, pid: str) -> list[str]:
        kids = self.children(spec).get(pid) or []
        return [leaf for k in kids for leaf in self.leaves(spec, k)] or [pid]

    def levels(self, spec: dict) -> list[list[str]]:
        tree = self.children(spec)
        out, level = [], [spec["layout"]["root"]]
        while level:
            out.append(level)
            level = [c for p in level for c in tree.get(p) or []]
        return out

    def grid(self, spec: dict) -> GridSpec:
        leaves = self.leaves(spec, spec["layout"]["root"])
        rows = []
        for level in self.levels(spec):
            row = ["."] * len(leaves)
            for pid in level:
                for leaf in self.leaves(spec, pid):
                    row[leaves.index(leaf)] = pid
            rows.append(row)
        return GridSpec(rows=rows, columns=["minmax(0, 1fr)"] * len(leaves))

    def standalone(self, spec: dict) -> set[str]:
        return set(self.placed(spec))

    def expand(self, spec: dict) -> dict:
        """The tree's arrows, parent to child, then the spec's own; an edge the spec draws itself is drawn once."""
        why = spec["layout"].get("assumed") or {}
        own = {(f["from"], f["to"]) for f in spec.get("flows", [])}
        tree = [{"from": parent, "to": kid, **({"assumed": why[kid]} if kid in why else {})}
                for parent, kids in spec["layout"]["children"].items() for kid in kids or [] if (parent, kid) not in own]
        return {**spec, "flows": tree + spec.get("flows", [])}


ARCHETYPE = Hierarchy()
