#!/usr/bin/env python3
"""Extract identifiable-strain candidates from the DBAASP/GRAMPA matrix.

Conservative formatting rules, not a taxonomic/strain registry. Excluded
ambiguous rows remain in a separate review file so they are not lost.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

from compare_dbaasp_grampa import parse_dbaasp, parse_grampa

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dbaasp_grampa_comparison'


def classify(row):
    name = row['strain_or_organism'].strip()
    if '[strain unspecified]' in name:
        return 'species-level: strain unspecified'
    # Entries describing mammalian cells or viruses are not bacterial/fungal
    # microbial strain identifiers and should not appear as strain matches.
    if re.search(r'\b(human|murine|mouse|rat|rabbit|monkey|mammalian|cell|cells|virus|viral|hiv|carcinoma|cancer|sarcoma|fibroblast|erythrocytes|leukemia)\b', name, re.I):
        return 'other target: not a microbial strain'
    if re.match(r'^H\.\s+(breast|lung|cervical|hepatocellular|prostate|colon|histiocytic)\b', name, re.I):
        return 'possible human cell target'
    parsed = parse_dbaasp(name)
    if parsed is not None:
        strain = parsed[0][2]
    else:
        m = re.match(r'^([A-Za-z]\.\s+[A-Za-z][A-Za-z-]*)\s+(.+)$', name)
        parsed_grampa = parse_grampa(m.group(1), m.group(2)) if m else None
        if parsed_grampa is None:
            return 'unparsed target: manual review'
        strain = parsed_grampa[2]
    if not strain:
        return 'species-level: strain unspecified'
    # A digit is only a heuristic for an explicit identifier; alphabetic strain
    # names still exist, so retain them separately for manual review.
    if not re.search(r'\d', strain):
        return 'strain designation lacks numeric identifier: manual review'
    if re.search(r'\b(clinical isolates?|isolates?|serotype|serogroup)\b', strain, re.I):
        return 'strain versus isolate group ambiguous: manual review'
    if re.fullmatch(r'o\d+(?:\s*:\s*h\d+)?', strain, re.I):
        return 'serotype rather than identified strain'
    if len(strain) > 80:
        return 'long or compound strain label: manual review'
    return 'strain identifier candidate'


def main():
    with (OUT / 'match_evidence.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    selected, review = [], []
    for row in rows:
        reason = classify(row)
        if reason == 'strain identifier candidate':
            selected.append({'organism_and_strain': row['strain_or_organism'],
                             'DBAASP': row['DBAASP'], 'GRAMPA': row['GRAMPA']})
        else:
            review.append({'strain_or_organism': row['strain_or_organism'],
                           'DBAASP': row['DBAASP'], 'GRAMPA': row['GRAMPA'],
                           'review_reason': reason})
    for name, columns, data in [
        ('strains_only_matrix.csv', ['organism_and_strain','DBAASP','GRAMPA'], selected),
        ('strain_filter_review.csv', ['strain_or_organism','DBAASP','GRAMPA','review_reason'], review),
    ]:
        with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(data)
    summary = {'input_rows': len(rows), 'selected_strain_candidates': len(selected),
               'selected_status_counts': {f'{a}/{b}': n for (a,b), n in
                   Counter((r['DBAASP'], r['GRAMPA']) for r in selected).items()},
               'review_rows': len(review),
               'review_reasons': dict(Counter(r['review_reason'] for r in review))}
    (OUT / 'strain_filter_summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
