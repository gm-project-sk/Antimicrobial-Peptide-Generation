"""Aggregate audit of taxonomy geometry and exact-identity overlap in this snapshot.

Use Python 3.9+ and NumPy. The inputs are the local DBAASP records and an NCBI
taxdump directory. No taxon vectors, row assignments, assay values, or model
weights are exported. The spectrum is computed without requesting singular vectors.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import median

import numpy as np

from audit_scaffolds import clusters
from audit_target_taxonomy import FOURS, PANEL, RANKS, _collect_inventory, taxonomy


def tree_summary(paths, ranks):
    """Use one root and the nearest retained ancestor at each rank."""
    ancestry = [tuple((r, p[r]) for r in ranks if r in p) for p in paths]
    nodes = {node for a in ancestry for node in a}
    parents = {}
    for a in ancestry:
        for node, parent in zip(a, a[1:] + (None,)):
            if parents.setdefault(node, parent) != parent:
                raise ValueError("Conflicting parents for the same taxon")
    assert len(parents) == len(nodes)
    pairs = Counter()
    distances = Counter()
    d = np.zeros((len(paths), len(paths)))
    for i, j in combinations(range(len(paths)), 2):
        left, right = ancestry[i], ancestry[j]
        common = set(left).intersection(right)
        rank = next((r for r, taxon in left if (r, taxon) in common), b"root")
        pairs[rank.decode()] += 1
        length = len(left) + len(right) - 2 * len(common)
        distances[length] += 1
        d[i, j] = d[j, i] = length
    assert sum(pairs.values()) == comb(len(paths), 2)
    assert np.all(d[np.triu_indices(len(paths), 1)] > 0)
    print("  Nodes, edges, distinct ancestor-only profiles:",
          len(nodes) + 1, len(nodes), len({a[1:] for a in ancestry}))
    print("  Closest shared rank:", dict(sorted(pairs.items())))
    print("  Pairs by distance:", dict(sorted(distances.items())))
    return d


def spectrum(d, groups):
    """Fraction of distance-profile variance retained by rank-k PCA, no basis saved."""
    centered = d.copy()
    for ixs in groups:
        centered[ixs] -= d[ixs].mean(axis=0)
    energy = np.linalg.svd(centered, compute_uv=False) ** 2
    if energy.sum() < 1e-10:
        return "no remaining variation"
    cumulative = np.cumsum(energy) / energy.sum()
    return {k: round(100 * cumulative[k - 1], 2) for k in (2, 4, 8, 16, 32)
            if k < len(energy)}


def random_pair_overlap(species_sets, held_out=0.2):
    """Conditional probability for a uniformly chosen pair given it is held out."""
    degrees = Counter(key for keys in species_sets for key in keys)
    total = sum(degrees.values())
    repeated = sum(k * (1 - held_out ** (k - 1)) for k in degrees.values())
    return len(degrees), total, repeated / total


def coverage_stress_test(sequences, strings, panels, identities, seq_ids, paths):
    """Aggregate coverage only. A group has one random bucket across all species."""
    used = set().union(*sequences.values())
    component = clusters((strings[i] for i in used), (80,))[80]
    sizes = Counter(component.values())
    sizes = sorted(sizes.values(), reverse=True)
    print("80% components, largest size and largest share:",
          len(sizes), sizes[0], round(100 * sizes[0] / len(used), 2))
    ids = {k: i for i, k in enumerate(sorted(set(component.values())))}
    group_by_index = {i: ids[component[strings[i]]] for i in used}
    groups = {s: np.array(sorted({group_by_index[i] for i in observed}))
              for s, observed in sequences.items()}
    rng = np.random.default_rng(20261226)
    draws = rng.integers(0, 5, size=(100, len(ids)))
    # Every species sees the same bucket assignments for shared components.
    minimum, support_by_fold, training_counts = {}, {}, {}
    for s, indices in groups.items():
        counts = np.stack([(draws[:, indices] == f).sum(axis=1) for f in range(5)])
        assert (counts.sum(axis=0) == len(indices)).all()
        support_by_fold[s] = counts.ravel()
        minimum[s] = counts.min(axis=0)
        # One string may have multiple terminal states, all in the same component.
        membership = [group_by_index[seq_ids[i]] for i in identities[s]]
        held = np.stack([(draws[:, membership] == f).sum(axis=1) for f in range(5)])
        assert (held.sum(axis=0) == len(membership)).all()
        training_counts[s] = (len(membership) - held).ravel()
    for label, panel in panels.items():
        if not panel.issubset(groups):
            continue
        support = [len(groups[s]) for s in panel]
        score = np.stack([minimum[s] for s in panel])
        print(label, "distinct groups per species, min and median", min(support), median(support))
        for k in (1, 5, 10):
            counts = (score >= k).sum(axis=0)
            print("  Species with >=", k, "groups in every bucket (min/median/max):",
                  counts.min(), np.median(counts), counts.max())
    # Select on training support only, first. Test support is a diagnostic.
    taxa = sorted(training_counts)
    train = np.stack([training_counts[s] for s in taxa])
    test = np.stack([support_by_fold[s] for s in taxa])
    for cutoff in (50, 100):
        qualified = train >= cutoff
        print("Training-only identity threshold", cutoff, "over", train.shape[1], "folds")
        for label, values in [("Qualified", qualified.sum(axis=0)),
                              ("Qualified with >=5 test groups", (qualified & (test >= 5)).sum(axis=0)),
                              ("Qualified without test data", (qualified & (test == 0)).sum(axis=0))]:
            print(" ", label, "min/median/max", min(values), median(values.tolist()), max(values))
        siblings = []
        for col in qualified.T:
            genera = Counter(paths[s][b"genus"] for s, keep in zip(taxa, col) if keep)
            siblings.append(sum(n >= 2 for n in genera.values()))
        print("  Multi-species genera, min/median/max", min(siblings), median(siblings), max(siblings))


def describe(panel, paths, sequences):
    selected = [paths[s] for s in sorted(panel)]
    rank_counts = {}
    for r in RANKS[2:]:
        totals = Counter(p[r] for p in selected if r in p)
        rank_counts[r.decode()] = (len(totals), sum(n > 1 for n in totals.values()),
                                   len(selected) - sum(totals.values()))
    print("Ranks (distinct, represented by multiple species, missing):", rank_counts)
    print("Short tree")
    tree_summary(selected, RANKS[1:4])
    print("Extended tree")
    d = tree_summary(selected, RANKS[1:])
    phyla = defaultdict(list)
    for i, p in enumerate(selected):
        phyla[p.get(b"phylum")].append(i)
    print("  PCA variance retained (%):", spectrum(d, [list(range(len(d)))]))
    if None not in phyla:
        print("  After removing phylum means (%):", spectrum(d, phyla.values()))
    if all(s in sequences for s in panel):
        n, pairs, p = random_pair_overlap([sequences[s] for s in panel])
        print("  Unique strings, distinct measured pairs, random split overlap (%):",
              n, pairs, round(100 * p, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ncbi_dir", type=Path)
    parser.add_argument("--exact-only", action="store_true",
                        help="Omit the fallback for historical names.")
    parser.add_argument("--redundancy", action="store_true",
                        help="Run the slower aggregate 80%% similarity coverage check.")
    args = parser.parse_args()
    rows, eligible, _, seq_ids, strings = _collect_inventory()
    matches = taxonomy(args.ncbi_dir, set(rows) | set(PANEL), args.exact_only)
    paths, identities = {}, defaultdict(set)
    for label, (group, path) in matches.items():
        if group != "Bacteria" or label not in rows:
            continue
        taxon = path[b"species"]
        paths[taxon] = path
        if label in eligible:
            identities[taxon].update(eligible[label])
    sequences = {s: {seq_ids[i] for i in ids} for s, ids in identities.items()}
    targets = {label: matches[label][1][b"species"] for label in PANEL}
    panels = {
        "Four": {targets[label] for label in FOURS[0]},
        "Nine": set(targets.values()),
        "At least 100 identities": {s for s, v in identities.items() if len(v) >= 100},
        "At least 50 identities": {s for s, v in identities.items() if len(v) >= 50},
        "At least 25 identities": {s for s, v in identities.items() if len(v) >= 25},
        "All eligible": set(identities),
        "All named bacterial targets": set(paths),
    }
    for label, panel in panels.items():
        print("\n", label, len(panel))
        describe(panel, paths, sequences)
    if args.redundancy:
        coverage_stress_test(sequences, strings, panels, identities, seq_ids, paths)


if __name__ == "__main__":
    main()
