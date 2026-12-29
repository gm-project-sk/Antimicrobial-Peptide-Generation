"""Global peptide identity using BLOSUM45 and affine gap costs of 5 and 1.

Install with `python -m pip install parasail==1.3.4`. The Python DP uses
Parasail's substitution matrix. The QMAP variant also uses its native aligner.
"""

import re

import parasail

_OPEN = 5
_EXTEND = 1
_ALPHABET = "ARNDCQEGHILKMFPSTWYVBZX"
_VALID = re.compile(f"[{_ALPHABET}]+", re.ASCII | re.IGNORECASE)
_INDEX = {aa: int(parasail.blosum45.mapper[ord(aa)]) for aa in _ALPHABET}
_BLOSUM45 = parasail.blosum45.matrix.tolist()


def _normalize(peptide: str) -> str:
    if not isinstance(peptide, str):
        raise TypeError("Expected a peptide string")
    peptide = peptide.strip()
    if not _VALID.fullmatch(peptide):
        raise ValueError(f"Expected a nonempty, ungapped peptide using {_ALPHABET}")
    return peptide.upper()


def _gap(best, gap):
    """Append one gap column. Extend the existing gap on a score tie."""
    if best[0] - _OPEN > gap[0] - _EXTEND:
        return best[0] - _OPEN, best[1], best[2] + 1
    return gap[0] - _EXTEND, gap[1], gap[2] + 1


def sequence_identity(a: str, b: str) -> float:
    """Return exact matches / all columns of a global Gotoh alignment.

    Inputs are case-insensitive. B, Z and X use their BLOSUM45 scores and
    count as identical only to themselves. Leading and trailing gaps count.
    Time is O(m*n) and working memory is O(min(m, n)) for the DP.
    """
    a, b = _normalize(a), _normalize(b)
    if a == b:
        return 1.0

    # Keep the shorter sequence across the columns. Break equal-length ties
    # consistently so reversing the arguments gives the same alignment.
    if (len(a), a) < (len(b), b):
        a, b = b, a
    columns = [_INDEX[aa] for aa in b]

    # Every state stores (score, exact matches, alignment length).
    # Row zero aligns the empty prefix with one gap of length j.
    impossible = (float("-inf"), 0, 0)
    best = [(0, 0, 0)] + [
        (-_OPEN - (j - 1) * _EXTEND, 0, j) for j in range(1, len(b) + 1)
    ]
    vertical = [impossible] * (len(b) + 1)

    for i, aa in enumerate(a, 1):
        row = _INDEX[aa]
        scores = _BLOSUM45[row]
        diagonal = best[0]
        best[0] = (-_OPEN - (i - 1) * _EXTEND, 0, i)
        horizontal = impossible

        for j, col in enumerate(columns, 1):
            above = best[j]  # Save before overwriting this cell.
            vertical[j] = _gap(above, vertical[j])
            horizontal = _gap(best[j - 1], horizontal)

            score, matches, length = diagonal
            paired = (score + scores[col], matches + (row == col), length + 1)
            # Choose by alignment score alone. Prefer a diagonal move on ties.
            winner = paired
            if vertical[j][0] > winner[0]:
                winner = vertical[j]
            if horizontal[0] > winner[0]:
                winner = horizontal
            best[j] = winner
            diagonal = above

    _, matches, length = best[-1]
    return matches / length


def qmap_identity(a: str, b: str) -> float:
    """Use the QMAP paper's scoring parameters and released denominator.

    Parasail statistics can omit leading gaps. QMAP bounds the denominator
    below by both input lengths. Keep input order fixed when comparing to
    QMAP because tied optimal alignments can depend on argument order.
    https://github.com/anthol42/QMAP/blob/main/QMAP/pwiden_engine/src/utils/alignment.rs
    """
    a, b = _normalize(a), _normalize(b)
    result = parasail.nw_stats_scan_32(a, b, _OPEN, _EXTEND, parasail.blosum45)
    return result.matches / max(len(a), len(b), result.length)
