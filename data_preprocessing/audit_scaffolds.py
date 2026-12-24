"""DBAASP bridge redundancy. Run python3 data_preprocessing/audit_scaffolds.py."""
from collections import Counter, defaultdict
from audit_coverage import SPECIES, TYPES, collect


def masks(s):
    bits = defaultdict(int)
    for i, ch in enumerate(s):
        bits[ch] |= 1 << i
    return dict(bits)


def distance(bits, n, other):
    """Unit-cost Levenshtein via Myers' bit-vector algorithm, n > 0."""
    pos, neg, score, last = -1, 0, n, 1 << (n - 1)
    for ch in other:
        eq = bits.get(ch, 0)
        vert = eq | neg
        horiz = (((eq & pos) + pos) ^ pos) | eq
        plus = neg | ~(horiz | pos)
        minus = pos & horiz
        score += bool(plus & last) - bool(minus & last)
        plus = (plus << 1) | 1
        neg = plus & vert
        pos = (minus << 1) | ~(vert | plus)
    return score


def clusters(sequences, thresholds=(70, 80, 90)):
    """Connected components under 1 - edit distance / longer length."""
    seqs = sorted(set(sequences), key=lambda s: (-len(s), s))
    parents = {t: {s: s for s in seqs} for t in thresholds}

    def root(p, s):
        while s != p[s]:
            p[s] = p[p[s]]
            s = p[s]
        return s

    for i, a in enumerate(seqs):
        bits = masks(a)
        for b in seqs[i+1:]:
            if 100 * len(b) < min(thresholds) * len(a):
                break
            score = 100 * (len(a) - distance(bits, len(a), b))
            for t, p in parents.items():
                if score >= t * len(a):
                    p[root(p, b)] = root(p, a)
    return {t: {s: root(p, s) for s in seqs} for t, p in parents.items()}


def scaffold(k):
    return len(k[1]), k[3]


def main():
    _, data, _ = collect()
    a, b = SPECIES[:2]
    bridges = {k for k in data["all"] if k[0] in TYPES[1:3]}
    paired = bridges & data[a, b]
    split = clusters(k[1] for k in bridges)

    def report(label, keys):
        counts = Counter(map(scaffold, keys))
        seqs = {k[1] for k in keys}
        groups = [len({p[s] for s in seqs}) for p in split.values()]
        print(f"{label:24}", len(keys), len(seqs), len(counts),
              sum(n == 1 for n in counts.values()), sum(sorted(counts.values())[-5:]),
              len(keys & data["PDB reference"]), *groups, sep="\t")

    print("subset                  \tIDs\tseqs\tgraphs\tsingle\ttop5\tPDB*\t70%\t80%\t90%")
    print("* PDB column counts identities carrying at least one PDB reference.")
    report("all bridges", bridges)
    report("either species", bridges & (data[a] | data[b]))
    report("both species", bridges & data[a] & data[b])
    report("matched", paired)
    for label in TYPES[1:3]:
        report("matched " + label, {k for k in paired if k[0] == label})
    for label, keys in (("all", bridges), ("matched", paired)):
        choices = defaultdict(set)
        for k in keys:
            endpoints = tuple(sorted(i for edge in k[3] for i in edge))
            choices[len(k[1]), endpoints].add(k[3])
        print(label, "length + bonded-site sets with >1 observed pairing:",
              sum(len(c) > 1 for c in choices.values()), "of", len(choices))
    # Could this graph remain available after holding out a sequence group?
    # This is an upper bound. A fold may withhold several groups at once.
    for label, keys in (("among matched", paired),
                        ("in either species", bridges & (data[a] | data[b]))):
        groups = defaultdict(set)
        for k in keys:
            groups[scaffold(k)].add(split[80][k[1]])
        reusable = {k for k in paired if len(groups[scaffold(k)]) > 1}
        print("Matched with same graph in a different 80% group", label,
              len(reusable), "identities on", len(set(map(scaffold, reusable))), "graphs")
    left = paired & (data[a,b,"4x",a] - data[a,b,"4x",b])
    right = paired & (data[a,b,"4x",b] - data[a,b,"4x",a])
    report("directional", left | right)
    for label, keys in (("lower E. coli", left), ("lower S. aureus", right)):
        report(label, keys)
        report("  multi only", {k for k in keys if len(k[3]) > 1})
    for label, key in (("graph", scaffold), ("80% component", lambda k: split[80][k[1]])):
        both = set(map(key, left)) & set(map(key, right))
        print(label, "with both directions:", len(both),
              "identities:", sum(key(k) in both for k in left | right))
    counts = Counter(split[80][k[1]] for k in paired)
    print("largest matched 80% component sizes:", sorted(counts.values(), reverse=True)[:5])


if __name__ == "__main__":
    main()
