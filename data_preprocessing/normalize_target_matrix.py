#!/usr/bin/env python3
"""Build a cautious target matrix, resolving unambiguous genus abbreviations.

Input files are produced by compare_target_names.py. No absence is inferred
from missing names or incomplete DRAMP fields.
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

from compare_target_names import aho_index, matches, norm

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'organism_comparison'


def read(name):
    with (DATA / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def key(name):
    result = norm(name)
    # An unspaced culture-collection identifier is a common DRAMP spelling.
    return re.sub(r'\batcc\s*(\d)', r'atcc \1', result)


def save(name, columns, rows):
    with (DATA / name).open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    db = read('dbaasp_targets_all.csv')
    raw = read('dramp_target_text_all.csv')
    candidates = read('dramp_extracted_candidates_review.csv')
    target_names = [r['dbaasp_target_name'] for r in db]
    genera = defaultdict(set)
    for name in target_names:
        parts = key(name).split()
        if len(parts) >= 2 and len(parts[0]) > 1 and parts[0].isalpha() and parts[1].isalpha():
            genera[(parts[0][0], parts[1])].add(parts[0])

    aliases = defaultdict(set)
    for name in target_names:
        original = key(name)
        aliases[original].add(name)
        parts = original.split()
        if (len(parts) >= 2 and len(parts[0]) > 1 and parts[0].isalpha()
                and parts[1].isalpha() and len(genera[(parts[0][0], parts[1])]) == 1):
            aliases[' '.join([parts[0][0]] + parts[1:])].add(name)

    # If an alias maps to multiple distinct original names, do not guess.
    unique_alias = {a: next(iter(names)) for a, names in aliases.items() if len(names) == 1}
    tree = aho_index(unique_alias)
    found = defaultdict(set)
    sample = {}
    for row in raw:
        for alias in set(matches(tree, key(row['target_organism_text']))):
            name = unique_alias[alias]
            ref = (row['dataset'], row['dramp_id'])
            found[name].add(ref)
            sample.setdefault(name, (alias, row))

    matrix = []
    evidence = []
    for row in db:
        name = row['dbaasp_target_name']
        matrix.append({'strain_or_organism': name, 'DBAASP': 'Yes',
                       'DRAMP': 'Name found - review' if found[name] else 'Unknown'})
        if found[name]:
            alias, ex = sample[name]
            evidence.append({'dbaasp_name': name, 'dramp_normalized_match': alias,
                             'dramp_rows_matched': str(len(found[name])),
                             'example_dataset': ex['dataset'], 'example_dramp_id': ex['dramp_id'],
                             'example_target_text': ex['target_organism_text']})

    existing = set(unique_alias)
    seen_candidates = set()
    for row in candidates:
        name = row['candidate_text']
        normalized = key(name)
        if normalized in existing or normalized in seen_candidates:
            continue
        seen_candidates.add(normalized)
        matrix.append({'strain_or_organism': name,
                       'DBAASP': 'Unknown', 'DRAMP': 'Candidate text - review'})

    save('strain_presence_matrix_normalized.csv', ['strain_or_organism','DBAASP','DRAMP'], matrix)
    save('normalized_match_evidence.csv', ['dbaasp_name','dramp_normalized_match','dramp_rows_matched',
         'example_dataset','example_dramp_id','example_target_text'], evidence)
    counts = Counter((x['DBAASP'], x['DRAMP']) for x in matrix)
    for statuses, count in counts.items():
        print(f'{statuses}: {count}')


if __name__ == '__main__':
    main()
