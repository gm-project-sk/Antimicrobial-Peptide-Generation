"""Split the processed DBAASP tables by global sequence component.

Run from the repository root with .venv-amp/bin/python data_preprocessing/01_split_dbaasp.py
Requires numpy and rapidfuzz. No training or model-specific filtering is performed.
"""
import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from rapidfuzz import process
from rapidfuzz.distance import Levenshtein

ROOT = Path(__file__).resolve().parents[1] / "dbaasp_download"
SPECIES = (
    "Enterococcus faecium", "Staphylococcus aureus", "Klebsiella pneumoniae",
    "Acinetobacter baumannii", "Pseudomonas aeruginosa", "Enterobacter cloacae",
    "Escherichia coli",
)
PANEL = {name.casefold(): name for name in SPECIES}
COHORTS = ("eskapee", "non_eskapee")
SPLITS = ("train", "validation", "test")
RATIOS = (0.8, 0.1, 0.1)
LABELS = SPECIES + COHORTS
TABLES = ("peptides.csv", "target_activities.csv", "intrachain_bonds.csv")


def index_records(source):
    """Assign panel membership by sequence, taking the union across all IDs."""
    sequences, excluded = {}, {}
    targets = defaultdict(set)
    with (source / TABLES[0]).open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = row["dbaasp_id"]
            if not key or key in sequences:
                raise ValueError(f"Missing or duplicate peptide ID: {key!r}")
            seq = row["sequence"].strip()
            sequences[key] = seq
            if not seq:
                excluded[key] = "missing_sequence"
            elif not seq.isascii() or not seq.isalpha():
                excluded[key] = "non_letter_notation"
            else:
                targets[seq] = set()
    with (source / TABLES[1]).open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = row["dbaasp_id"]
            seq = sequences[key]
            # Match the binomial independently of whitespace, case and strain suffix.
            name = " ".join(row["target_species"].casefold().split()[:2])
            if key not in excluded and name in PANEL:
                targets[seq].add(PANEL[name])
    return sequences, targets, excluded


def components(sequences):
    """Exact single-linkage at 80% normalized Levenshtein similarity."""
    seqs = sorted(sequences, key=lambda s: (len(s), s))
    parent = list(range(len(seqs)))

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    # For longer length L, distance <= floor(L/5) is exactly the cutoff.
    # Length difference lower-bounds edit distance, so skip impossible pairs.
    # Block the matrix to bound memory even when many sequences share a length.
    start = end = 0
    edges = 0
    for length, count in sorted(Counter(map(len, seqs)).items()):
        limit = length // 5
        while len(seqs[start]) < length - limit:
            start += 1
        for lo in range(end, end + count, 256):
            hi = min(lo + 256, end + count)
            distances = process.cdist(
                seqs[lo:hi], seqs[start:hi], scorer=Levenshtein.distance,
                score_cutoff=limit, workers=2,
            )
            for offset, row in enumerate(distances):
                i = lo + offset
                for j in np.flatnonzero(row[:i-start] <= limit):
                    a, b = root(i), root(start + int(j))
                    parent[max(a, b)] = min(a, b)
                    edges += 1
        end += count
    groups = defaultdict(list)
    for i, seq in enumerate(seqs):
        groups[f"C{root(i)+1:06d}"].append(seq)
    return groups, edges


def allocate(groups, targets):
    """Balance unique sequences per species and cohort, moving whole clusters only."""
    weights = {}
    for group, seqs in groups.items():
        counts = Counter()
        for seq in seqs:
            counts.update(targets[seq])
            counts[COHORTS[0] if targets[seq] else COHORTS[1]] += 1
        weights[group] = tuple(counts[name] for name in LABELS)

    totals = tuple(map(sum, zip(*weights.values())))
    if not totals:
        raise ValueError("No usable sequences in peptides.csv")
    # Minimize squared deviations in proportions, giving rare species equal weight.
    scale = [1 / max(n, 1)**2 for n in totals]
    error = [[-p*n for n in totals] for p in RATIOS]
    order = list(groups)
    random.Random(42).shuffle(order)  # Stable tie breaking among equal-sized groups.
    order.sort(key=lambda g: -sum(w*w*s for w, s in zip(weights[g], scale)))
    assignment = {}

    def adjust(part, weight, sign):
        for i, value in enumerate(weight):
            error[part][i] += sign * value

    # With the group removed, the squared term for adding it is the same
    # for each destination. Only the dot product with the deficit changes.
    for _ in range(30):
        changed = False
        for group in order:
            weight = weights[group]
            old = assignment.get(group)
            if old is not None:
                adjust(old, weight, -1)
            costs = [sum(d*w*s for d, w, s in zip(row, weight, scale)) for row in error]
            best = min(range(3), key=costs.__getitem__)
            if old is not None and costs[old] <= costs[best] + 1e-15:
                best = old
            changed |= best != old
            assignment[group] = best
            adjust(best, weight, 1)
        if not changed:
            break

    result = {}
    for group, seqs in groups.items():
        for seq in seqs:
            cohort = COHORTS[0] if targets[seq] else COHORTS[1]
            result[seq] = (cohort, SPLITS[assignment[group]], group)
    return result


def export(source, out, sequences, targets, excluded, assignment):
    """Route every original row by ID, without discarding off-panel measurements."""
    destinations = [f"{c}/{s}" for c in COHORTS for s in SPLITS] + ["unassigned"]
    sizes = {dest: dict.fromkeys(TABLES, 0) for dest in destinations}
    routes = {}
    for dest in destinations:
        (out / dest).mkdir(parents=True)
    with (out / "assignments.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["dbaasp_id", "cohort", "split", "cluster_id",
                         "sequence_panel_species", "exclusion_reason"])
        for key, seq in sequences.items():
            if key in excluded:
                routes[key] = "unassigned"
                writer.writerow([key, "unassigned", "", "", "", excluded[key]])
            else:
                cohort, part, group = assignment[seq]
                routes[key] = f"{cohort}/{part}"
                writer.writerow([key, cohort, part, group, "|".join(sorted(targets[seq])), ""])
    for table in TABLES:
        with ExitStack() as stack:
            rows = csv.reader(stack.enter_context((source / table).open(
                newline="", encoding="utf-8-sig")))
            header = next(rows)
            column = header.index("dbaasp_id")
            writers = {}
            for dest in destinations:
                f = stack.enter_context((out / dest / table).open(
                    "w", newline="", encoding="utf-8"))
                writers[dest] = csv.writer(f)
                writers[dest].writerow(header)
            for row in rows:
                dest = routes[row[column]]
                writers[dest].writerow(row)
                sizes[dest][table] += 1
    return sizes


def report_split(out, sequences, targets, excluded, groups, edges, sizes):
    # Audit the exported peptide rows, including across the two cohorts.
    expected = {seq: group for group, seqs in groups.items() for seq in seqs}
    observed = {}
    sequence_parts, cluster_parts = defaultdict(set), defaultdict(set)
    counts = {name: dict.fromkeys(SPLITS, 0) for name in LABELS}
    for dest in sizes:
        with (out / dest / TABLES[0]).open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                key, seq = row["dbaasp_id"], row["sequence"].strip()
                if key in observed or sequences[key] != seq:
                    raise ValueError(f"Duplicate or inconsistent record: {key}")
                observed[key] = dest
                if key in excluded:
                    if dest != "unassigned":
                        raise ValueError(f"Unclusterable sequence assigned: {key}")
                    continue
                cohort, part = dest.split("/")
                if (cohort == "eskapee") != bool(targets[seq]):
                    raise ValueError(f"Incorrect cohort for {key}")
                sequence_parts[seq].add(part)
                cluster_parts[expected[seq]].add(part)
    if observed.keys() != sequences.keys():
        raise ValueError("Peptide records missing after export")
    shared = {label: sum(len(parts) > 1 for parts in mapping.values())
              for label, mapping in [("sequences", sequence_parts), ("clusters", cluster_parts)]}
    if any(shared.values()):
        raise ValueError(f"Cross-split overlap: {shared}")
    for seq, parts in sequence_parts.items():
        part = next(iter(parts))
        counts["eskapee" if targets[seq] else "non_eskapee"][part] += 1
        for species in targets[seq]:
            counts[species][part] += 1
    summary = {}
    for label, values in counts.items():
        n = sum(values.values())
        pct = {k: round(100*v/n, 3) if n else None for k, v in values.items()}
        summary[label] = dict(total=n, counts=values, percentages=pct)
        print(label, n, values, pct)
    return {
        "target_proportions": dict(zip(SPLITS, RATIOS)),
        "count_unit": "Distinct processed sequence per species, union across all IDs and assays",
        "cohort_rule": "Any panel target by first two words, all endpoints. Other sequences include untested records.",
        "clustering": "Global connected components, 5 * Levenshtein <= longer length. X is literal.",
        "unique_sequences": len(sequence_parts),
        "clusters": len(groups), "largest_cluster": max(map(len, groups.values())),
        "similar_pairs": edges, "cross_split_overlap": shared,
        "unassigned_records": dict(Counter(excluded.values())),
        "unique_peptides_by_group": summary, "rows_by_directory": sizes,
        "total_rows": {t: sum(s[t] for s in sizes.values()) for t in TABLES},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "processed")
    parser.add_argument("--output", type=Path, default=ROOT / "splits")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output exists. Use a new --output directory to preserve existing splits.")
    sequences, targets, excluded = index_records(args.source)
    groups, edges = components(targets)
    assignment = allocate(groups, targets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp) / "splits"
        sizes = export(args.source, out, sequences, targets, excluded, assignment)
        report = report_split(out, sequences, targets, excluded, groups, edges, sizes)
        (out / "split_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        out.rename(args.output)
    print("Saved", args.output, report["total_rows"], report["cross_split_overlap"])


if __name__ == "__main__":
    main()
