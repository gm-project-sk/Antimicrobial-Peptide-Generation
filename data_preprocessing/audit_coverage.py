"""Aggregate feasibility counts from the local DBAASP snapshot (https://dbaasp.org).
Use the raw JSON to retain case, individual assay endpoints and bond annotations.
No sequences, assay values or activity predictions are exported.
"""
import json
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1] / "dbaasp_download" / "records"
SPECIES = ("Escherichia coli", "Staphylococcus aureus", "Pseudomonas aeruginosa")
TYPES = ("path", "one bridge", "multiple bridges", "ring")


def name(obj):
    return (obj or {}).get("name") or ""


def identity(r):
    s = r.get("sequence") or ""
    cap = name(r.get("CTerminus") or r.get("cTerminus"))
    if (name(r.get("complexity")) != "Monomer" or r.get("interchainBonds")
            or r.get("coordinationBonds") or r.get("unusualAminoAcids")
            or r.get("NTerminus") or r.get("nTerminus") or cap not in ("", "AMD")
            or not re.fullmatch("[ACDEFGHIKLMNPQRSTVWY]{5,50}", s)
            or len(s) != r.get("sequenceLength")):
        return
    bonds = r.get("intrachainBonds") or []
    if not bonds:
        return "path", s, cap, ()
    edges = []
    for b in bonds:
        if b.get("note"):
            return
        ends = (b.get("position1"), b.get("position2"))
        if not all(isinstance(i, int) and 1 <= i <= len(s) for i in ends):
            return
        i, j = sorted(ends)
        kind = tuple(name(b.get(k)) for k in ("type", "chainParticipating", "cycleType"))
        if kind == ("AMD", "MMB", "NCB") and len(bonds) == 1 and not cap and (i, j) == (1, len(s)):
            return "ring", min(s[k:] + s[:k] for k in range(len(s))), "", ()
        if kind != ("DSB", "SSB", "CST") or i == j or s[i-1] != "C" or s[j-1] != "C":
            return
        edges.append((i, j))
    if len({i for pair in edges for i in pair}) != 2 * len(edges):
        return
    return TYPES[1 if len(edges) == 1 else 2], s, cap, tuple(sorted(edges))


def collect(species=SPECIES, extra_panels=()):
    counts = defaultdict(set)
    sources = defaultdict(set)
    files = list(ROOT.glob("*.json"))
    if not files:
        raise FileNotFoundError(ROOT)
    for path in files:
        r = json.loads(path.read_bytes())
        key = identity(r)
        if not key:
            continue
        table = defaultdict(lambda: defaultdict(list))
        counts["all"].add(key)
        if any(p.get("name") for p in r.get("pdbs") or []):
            counts["PDB reference"].add(key)
        for a in r.get("targetActivities") or []:
            if name(a.get("activityMeasureGroup")) != "MIC" or a.get("activityMeasureValue") != "MIC":
                continue
            unit = name(a.get("unit"))
            value = str(a.get("concentration")).strip()
            if unit not in ("µM", "µg/ml") or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) or float(value) <= 0:
                continue
            counts["any MIC"].add(key)
            sp = " ".join(name(a.get("targetSpecies")).split()[:2])
            if sp not in species:
                continue
            counts[sp].add(key)
            ref, medium = a.get("reference"), name(a.get("medium"))
            if ref and medium and medium != "-":
                table[ref, medium, unit][sp].append(float(value))
        # Each comparison is within one record and one reported context.
        for group in table.values():
            for panel in extra_panels:
                if all(sp in group for sp in panel):
                    counts[panel].add(key)
            for x, y in combinations(species, 2):
                if x in group and y in group:
                    counts[x, y].add(key)
                    mx, my = median(group[x]), median(group[y])
                    if max(mx, my) >= 4 * min(mx, my):
                        counts[x, y, "4x"].add(key)
                        lower = x if mx < my else y
                        counts[x, y, "4x", lower].add(key)
                        articles = r.get("articles") or []
                        if len(articles) == 1 and articles[0].get("id"):
                            sources[x, y, lower].add((key, articles[0]["id"]))
    return len(files), counts, sources


def audit():
    size, counts, sources = collect()
    print(size, "DBAASP JSON records")
    def row(label, keys):
        print(f"{label:44}", *(f"{sum(k[0] == t for k in keys):>17}" for t in TYPES))
    print(" " * 44, *(f"{t:>17}" for t in TYPES))
    for label in ("all", "any MIC", *SPECIES):
        row(label, counts[label])
    for x, y in combinations(SPECIES, 2):
        row(x + " / " + y, counts[x] & counts[y])
        row("  same reference, medium and unit", counts[x, y])
        row("  multiple possible Cys matchings", {
            k for k in counts[x, y] if k[3] and k[1].count("C") > 2
        })
        row("  distinct (length, bond positions)", {
            (k[0], len(k[1]), k[3]) for k in counts[x, y]
        })
        row("  >=4x in at least one such context", counts[x, y, "4x"])
        for a, b in ((x, y), (y, x)):
            unique = counts[x, y, "4x", a] - counts[x, y, "4x", b]
            row("    lower for " + a + " only", unique)
            row("      papers (single-article records)", {
                (k[0], article) for k, article in sources[x, y, a] if k in unique
            })


if __name__ == "__main__":
    audit()
