"""Aggregate coverage for linear AMP studies, using audit_coverage.py filters.

Run python3 -B data_preprocessing/audit_linear_panel.py [--groups].
The optional edit-similarity pass can take several minutes.
"""
import argparse
from collections import Counter

from audit_coverage import collect
from audit_scaffolds import clusters

# Same nine species as the previous thesis, ordered by Gram group.
PANEL = (
    "Escherichia coli", "Pseudomonas aeruginosa", "Klebsiella pneumoniae",
    "Acinetobacter baumannii", "Salmonella enterica", "Staphylococcus aureus",
    "Bacillus subtilis", "Staphylococcus epidermidis", "Enterococcus faecalis",
)
FOURS = [tuple(PANEL[i] for i in indices) for indices in ((0, 1, 5, 6), (0, 1, 5, 7))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groups", action="store_true")
    args = parser.parse_args()
    n, data, _ = collect(PANEL, FOURS + [PANEL])
    linear = {k for k in data["all"] if k[0] == "path"}
    panel = linear & set().union(*(data[s] for s in PANEL))
    print(n, "raw records,", len(linear), "eligible linear identities")
    print("Number of species measured per identity:",
          sorted(Counter(sum(k in data[s] for s in PANEL) for k in panel).items()))
    print("Unique numeric peptide-species pairs:", sum(len(data[s] & linear) for s in PANEL))
    print("Identities and sequences for the panel:", len(panel), len({k[1] for k in panel}), flush=True)
    if not panel:
        raise ValueError("No matching numeric measurements")
    groups = clusters((k[1] for k in panel), (80,))[80] if args.groups else None

    def show(label, keys):
        keys = keys & linear
        sequences = {k[1] for k in keys}
        count = len({groups[s] for s in sequences}) if groups else "-"
        print(f"{label:43} {len(keys):6} {len(sequences):6} {str(count):>6}")

    def matched(i, j):
        a, b = PANEL[min(i, j)], PANEL[max(i, j)]
        return data[a, b] & linear

    def contrast(i, j):
        a, b = PANEL[min(i, j)], PANEL[max(i, j)]
        return (data[a, b, "4x", a] ^ data[a, b, "4x", b]) & linear

    print("Subset                                         IDs   seqs groups")
    show("All nine, union", panel)
    for i, s in enumerate(PANEL):
        show(str(i + 1) + " " + s, data[s])
    for i, j in ((0, 5), (0, 1), (5, 6), (5, 7)):
        label = str(i + 1) + "/" + str(j + 1)
        show(label + " matched", matched(i, j))
        show(label + " consistent fourfold direction", contrast(i, j))
        a, b = PANEL[i], PANEL[j]
        for s in (a, b):
            show("  lower for " + s, contrast(i, j) & data[a, b, "4x", s])
    for species in FOURS:
        label = "/".join(str(PANEL.index(s)+1) for s in species)
        print(label, "peptide-species pairs", sum(len(data[s] & linear) for s in species))
        show(label + " union", set().union(*(data[s] for s in species)))
        show(label + " all four matched", data[species])
    show("All nine matched", data[PANEL])
    for title, lookup in (("Shared context", matched), ("Consistent fourfold direction", contrast)):
        print(title, "in panel order, diagonal omitted")
        for i, a in enumerate(PANEL):
            print(a.ljust(26), " ".join(f"{len(lookup(i,j)):5}" if i != j else "    -"
                                       for j in range(len(PANEL))))


if __name__ == "__main__":
    main()
