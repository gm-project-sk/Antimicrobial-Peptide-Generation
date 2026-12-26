#!/usr/bin/env python3
"""Create a three-column, uncertainty-aware view of the target comparison."""
import csv
from pathlib import Path

from compare_target_names import norm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'organism_comparison'


def read(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def main():
    dbaasp = read('dbaasp_targets_all.csv')
    dramp = read('dramp_extracted_candidates_review.csv')
    seen = set()
    matrix = []

    for row in dbaasp:
        name = row['dbaasp_target_name']
        seen.add(norm(name))
        matrix.append({
            'strain_or_organism': name,
            'DBAASP': 'Yes',
            'DRAMP': ('Text match - review' if int(row['dramp_matching_entries'])
                      else 'Unknown - no text match'),
        })

    # These are extracted from narrative, not a validated taxonomy. Do not turn
    # an unmatched extraction into a negative claim about DBAASP.
    for row in dramp:
        name = row['candidate_text']
        key = norm(name)
        if key in seen:
            continue
        seen.add(key)
        matrix.append({
            'strain_or_organism': name,
            'DBAASP': 'Unknown - no exact name match',
            'DRAMP': 'Candidate in text - review',
        })

    with (DATA / 'strain_presence_matrix.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['strain_or_organism', 'DBAASP', 'DRAMP'])
        writer.writeheader()
        writer.writerows(matrix)
    print(f'Wrote {len(matrix)} rows to {DATA / "strain_presence_matrix.csv"}')


if __name__ == '__main__':
    main()
