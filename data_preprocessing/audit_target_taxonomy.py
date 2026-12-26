"""Count species and shared branches in the DBAASP snapshot, with no per-target exports.

Pass the directory containing names.dmp and nodes.dmp from NCBI's taxdump.tar.gz.
The local target strings contain no TaxIDs. These are name-based estimates.
"""
import argparse
import json
import re
from array import array
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from audit_coverage import ROOT, identity, name
from audit_linear_panel import PANEL, FOURS


GROUPS = {2: "Bacteria", 2157: "Archaea", 4751: "Fungi",
          10239: "Viruses", 2759: "Other eukaryotes"}
RANKS = (b"other", b"species", b"genus", b"family", b"order", b"class", b"phylum")
NAME_TYPES = {b"scientific name", b"synonym", b"equivalent name", b"genbank synonym"}
# Some older binomials appear only with a taxonomic author or a bracketed genus.
AUTHORED = re.compile(rb"\[?([A-Z][a-z]+)\]? ([a-z][-a-z]+)(?:$| \([A-Z]| [A-Z][a-z].*\b[12]\d{3}\b)")


def _collect_inventory():
    rows = Counter()
    counts = defaultdict(set)
    ids = {}
    contexts = []
    files = list(ROOT.glob("*.json"))
    if not files:
        raise FileNotFoundError(ROOT)
    for file in files:
        record = json.loads(file.read_bytes())
        key = identity(record)
        linear = key and key[0] == "path"
        assays = defaultdict(set)
        for a in record.get("targetActivities") or []:
            target = name(a.get("targetSpecies"))
            rows[target] += 1
            if not linear or not target:
                continue
            if name(a.get("activityMeasureGroup")) != "MIC" or a.get("activityMeasureValue") != "MIC":
                continue
            value = str(a.get("concentration")).strip()
            unit = name(a.get("unit"))
            if (unit in ("µM", "µg/ml")
                    and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) and float(value) > 0):
                counts[target].add(ids.setdefault(key, len(ids)))
                ref, medium = a.get("reference"), name(a.get("medium"))
                if ref and medium and medium != "-":
                    assays[ref, medium, unit].add(target)
        contexts.extend((ids[key], labels) for labels in assays.values() if len(labels) > 1)
    unnamed = rows.pop("", 0)
    print("Records, activity rows, unnamed rows:", len(files), sum(rows.values()) + unnamed, unnamed)
    # IDs were assigned in insertion order. Both cap states of a sequence
    # share an anonymous sequence ID for the optional size comparison.
    sequence_ids = {}
    sequence_index = [sequence_ids.setdefault(key[1], len(sequence_ids)) for key in ids]
    return rows, counts, contexts, sequence_index, tuple(sequence_ids)


def collect_targets():
    """Keep the public aggregate audit interface free of raw sequence strings."""
    return _collect_inventory()[:4]


def prefixes(label):
    words = label.lower().split()
    # A genus label with an unspecified species is not a named species.
    if len(words) > 1 and words[1].rstrip(".") in ("sp", "spp", "cf", "aff"):
        return
    for i in range(len(words), 0, -1):
        yield " ".join(words[:i]).encode()


def taxonomy(directory, labels, exact_only=False):
    wanted = {p for label in labels for p in prefixes(label)}
    names = defaultdict(set)
    historical = defaultdict(set)
    with (directory / "names.dmp").open("rb") as f:
        for line in f:
            tid, text, _, kind = line.rstrip(b"\t|\r\n").split(b"\t|\t")
            key = text.lower()
            if key in wanted and (kind in NAME_TYPES or kind in (b"acronym", b"genbank acronym")):
                names[key].add((int(tid), kind))
            elif not exact_only and kind in (b"synonym", b"authority", b"scientific name"):
                match = AUTHORED.match(text)
                if match:
                    binomial = b" ".join(match.groups()).lower()
                    if binomial in wanted:
                        historical[binomial].add(int(tid))
    # Compact parent and rank arrays keep the full taxonomy out of Python dicts.
    parents = array("I")
    ranks = bytearray()
    rank_codes = {v: k for k, v in enumerate(RANKS)}
    with (directory / "nodes.dmp").open("rb") as f:
        for line in f:
            tid, parent, rank, _ = line.split(b"\t|\t", 3)
            tid = int(tid)
            if tid >= len(parents):
                n = tid - len(parents) + 65536
                parents.extend(array("I", [0]) * n)
                ranks.extend(bytes(n))
            parents[tid] = int(parent)
            ranks[tid] = rank_codes.get(rank, 0)

    def lineage(tid):
        path = {}
        group = None
        while tid > 1:
            if ranks[tid]:
                path[RANKS[ranks[tid]]] = tid
            if group is None:
                group = GROUPS.get(tid)
            tid = parents[tid]
        return group, path

    result = {}
    for label in labels:
        for prefix in prefixes(label):
            candidates = {}
            entries = names.get(prefix, ())
            if not entries:
                entries = [(t, b"synonym") for t in historical.get(prefix, ())
                           if ranks[t] == rank_codes[b"species"]]
            for tid, kind in entries:
                group, path = lineage(tid)
                if not group or b"species" not in path:
                    continue
                if group != "Viruses" and (b" " not in prefix or kind not in NAME_TYPES):
                    continue
                candidates[path[b"species"]] = (group, path)
            if candidates:
                if len(candidates) == 1:
                    result[label] = next(iter(candidates.values()))
                break
    return result


def branches(lineages, rank):
    counts = Counter(p[rank] for p in lineages if rank in p)
    return (len(counts), sum(v >= 2 for v in counts.values()),
            sum(v for v in counts.values() if v >= 2), len(lineages) - sum(counts.values()))


def shared_identities(contexts, matches):
    pairs = defaultdict(set)
    for key, labels in contexts:
        bacteria = {matches[label][1][b"species"] for label in labels
                    if label in matches and matches[label][0] == "Bacteria"}
        for pair in combinations(sorted(bacteria), 2):
            pairs[pair].add(key)
    return {pair: len(ids) for pair, ids in pairs.items()}


def graph_sizes(by_species, species, matches, sequence_index):
    """Aggregate sizes only. Each observation link records presence of a measurement."""
    sequences = {s: {sequence_index[i] for i in ids} for s, ids in by_species.items() if ids}
    panels = {
        "Four": {matches[l][1][b"species"] for l in FOURS[0]},
        "Nine": {matches[l][1][b"species"] for l in PANEL},
        "Bacteria, >=50 identities": {s for s in sequences
                                      if species[s][0] == "Bacteria" and len(by_species[s]) >= 50},
        "All, >=50 identities": {s for s in sequences if len(by_species[s]) >= 50},
        "All, >=100 sequences": {s for s in sequences if len(sequences[s]) >= 100},
        "All bacteria": {s for s in sequences if species[s][0] == "Bacteria"},
        "All": set(sequences),
    }
    print("Sizes include a single root, connecting genera with missing family directly to the root.")
    for label, panel in panels.items():
        paths = [species[s][1] for s in panel if s in sequences]
        ranks = [len({p[r] for p in paths if r in p}) for r in (b"species", b"genus", b"family")]
        tree = 1 + sum(ranks)
        unique = len(set().union(*(sequences[p[b"species"]] for p in paths)))
        edges = sum(len(sequences[p[b"species"]]) for p in paths)
        print(label, "species, genera, families:", ranks, "tree nodes, edges:", tree, tree - 1,
              "sequences, observations:", unique, edges, "combined:", tree + unique, tree - 1 + edges)


def report(rows, counts, contexts, matches, sequence_index):
    species = {}
    by_species = defaultdict(set)
    for label, (group, path) in matches.items():
        if label not in rows:
            continue
        taxid = path[b"species"]
        species[taxid] = group, path
        by_species[taxid].update(counts.get(label, ()))
    print("Distinct raw labels, matched labels, matched rows:",
          len(rows), len(rows.keys() & matches.keys()), sum(rows[l] for l in matches))
    print("Filtered raw labels and matched filtered labels:", len(counts), len(counts.keys() & matches.keys()))
    print("All matched species:", len(species), Counter(g for g, p in species.values()))
    print("Number of eligible species by unique identity count:",
          Counter(len(keys) for keys in by_species.values() if 0 < len(keys) <= 5))
    print("Branch counts give all branches, branches with siblings, species on those branches, missing rank.")
    paired = shared_identities(contexts, matches)
    for threshold in (1, 10, 25, 50, 100, 250, 500):
        selected = [species[s] for s, keys in by_species.items() if len(keys) >= threshold]
        bacteria = [p for g, p in selected if g == "Bacteria"]
        print("At least", threshold, "identities:", len(selected), Counter(g for g, p in selected))
        print("  Bacterial genera:", branches(bacteria, b"genus"),
              "families:", branches(bacteria, b"family"))
        for rank in (b"genus", b"family"):
            overlaps = []
            for a, b in combinations(bacteria, 2):
                if rank not in a or a[rank] != b.get(rank):
                    continue
                if rank == b"family" and a.get(b"genus") == b.get(b"genus"):
                    continue
                pair = tuple(sorted((a[b"species"], b[b"species"])))
                overlaps.append(paired.get(pair, 0))
            print("  Closest shared rank", rank.decode(), "pairs with >=0,1,10,25 shared IDs:",
                  [sum(n >= limit for n in overlaps) for limit in (0, 1, 10, 25)])
    for panel in (FOURS[0], PANEL):
        paths = [matches[s][1] for s in panel]
        print("Panel size:", len(panel), "genera:", branches(paths, b"genus"),
              "families:", branches(paths, b"family"), "orders:", branches(paths, b"order"))
    graph_sizes(by_species, species, matches, sequence_index)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ncbi_dir", type=Path)
    parser.add_argument("--exact-only", action="store_true",
                        help="Skip the fallback for historical names with author suffixes or brackets.")
    args = parser.parse_args()
    rows, counts, contexts, sequence_index = collect_targets()
    matches = taxonomy(args.ncbi_dir, set(rows) | set(PANEL), args.exact_only)
    report(rows, counts, contexts, matches, sequence_index)
