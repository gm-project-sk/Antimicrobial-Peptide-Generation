#!/usr/bin/env python3
"""Compare DBAASP target names with DRAMP target text without inferring absence.

Input: the local DBAASP record snapshot and organism_comparison/source_data.
Requires only Python's standard library. See the output README for limitations.
"""
import csv
import json
import re
import unicodedata
import zipfile
from collections import Counter, defaultdict, deque
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'organism_comparison'
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def norm(text):
    text = unicodedata.normalize('NFKC', str(text)).casefold()
    return re.sub(r'\s+', ' ', re.sub(r'[\W_]+', ' ', text, flags=re.UNICODE)).strip()


def rows_xlsx(path):
    with zipfile.ZipFile(path) as z:
        try:
            shared = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        except KeyError:
            shared = []
        with z.open('xl/worksheets/sheet1.xml') as sheet:
            for _, row in ET.iterparse(sheet, events=('end',)):
                if row.tag != NS + 'row':
                    continue
                cells = {}
                for cell in row.findall(NS + 'c'):
                    key = re.match(r'[A-Z]+', cell.attrib['r']).group()
                    val = cell.find(NS + 'v')
                    if val is not None and val.text is not None:
                        cells[key] = shared[int(val.text)] if cell.get('t') == 's' else val.text
                    elif cell.get('t') == 'inlineStr':
                        cells[key] = ''.join(cell.itertext())
                yield cells
                row.clear()


def save(name, columns, records):
    with (OUT / name).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(records)


def aho_index(patterns):
    nodes = [{'next': {}, 'fail': 0, 'out': []}]
    for p in patterns:
        state = 0
        for char in p:
            nxt = nodes[state]['next']
            if char not in nxt:
                nxt[char] = len(nodes)
                nodes.append({'next': {}, 'fail': 0, 'out': []})
            state = nxt[char]
        nodes[state]['out'].append(p)
    q = deque(nodes[0]['next'].values())
    while q:
        state = q.popleft()
        for char, nxt in nodes[state]['next'].items():
            q.append(nxt)
            failure = nodes[state]['fail']
            while failure and char not in nodes[failure]['next']:
                failure = nodes[failure]['fail']
            nodes[nxt]['fail'] = nodes[failure]['next'].get(char, 0)
            nodes[nxt]['out'] += nodes[nodes[nxt]['fail']]['out']
    return nodes


def matches(nodes, text):
    state = 0
    for i, char in enumerate(text):
        while state and char not in nodes[state]['next']:
            state = nodes[state]['fail']
        state = nodes[state]['next'].get(char, 0)
        for p in nodes[state]['out']:
            start = i - len(p) + 1
            if (start == 0 or not text[start-1].isalnum()) and (i+1 == len(text) or not text[i+1].isalnum()):
                yield p


def main():
    OUT.mkdir(exist_ok=True)
    db_count, db_peptides = Counter(), defaultdict(set)
    bad, read = [], 0
    for path in sorted((ROOT / 'dbaasp_download' / 'records').glob('*.json')):
        try:
            obj = json.loads(path.read_text())
            read += 1
            for act in obj.get('targetActivities', []):
                name = (act.get('targetSpecies') or {}).get('name')
                if name:
                    db_count[name] += 1
                    db_peptides[name].add(str(obj.get('dbaaspId') or obj.get('id')))
        except (OSError, ValueError, TypeError) as exc:
            bad.append(f'{path.name}: {exc}')

    # Match normalised full DBAASP target names only. No unverified abbreviation
    # expansion and no approximate taxonomic/species-to-strain matching.
    names_by_key = defaultdict(list)
    for name in db_count:
        key = norm(name)
        if key:
            names_by_key[key].append(name)
    automaton = aho_index(names_by_key)
    observations = defaultdict(set)
    details = []
    raw = []
    schemas = []
    files = sorted((OUT / 'source_data').glob('dramp_*.xlsx'))
    for file in files:
        records = rows_xlsx(file)
        headers = next(records, {})
        col = next((c for c, h in headers.items() if norm(h) == 'target organism'), None)
        idcol = next((c for c, h in headers.items() if norm(h) == 'dramp id'), None)
        total = filled = 0
        for row in records:
            total += 1
            val = row.get(col, '') if col else ''
            if not val or norm(val) in {'not found', 'none', 'na', 'n a'}:
                continue
            filled += 1
            rid = row.get(idcol, '')
            raw.append({'dataset': Path(file).name, 'dramp_id': rid, 'target_organism_text': val})
            for key in set(matches(automaton, norm(val))):
                for name in names_by_key[key]:
                    observations[name].add((Path(file).name, rid))
                    details.append({'dbaasp_target_name': name, 'dataset': Path(file).name, 'dramp_id': rid, 'target_organism_text': val})
        schemas.append({'file': Path(file).name, 'rows': total, 'has_target_column': bool(col), 'nonempty_target_rows': filled})
    output = [{'dbaasp_target_name': n, 'dbaasp_activity_records': c, 'dbaasp_peptides': len(db_peptides[n]),
               'dramp_matching_entries': len(observations[n]),
               'result': 'matched text: review context' if observations[n] else 'not matched: unknown, not proof of absence'}
              for n, c in sorted(db_count.items(), key=lambda x: (-x[1], x[0]))]
    save('dbaasp_targets_all.csv', ['dbaasp_target_name','dbaasp_activity_records','dbaasp_peptides','dramp_matching_entries','result'], output)
    save('shared_name_matches.csv', ['dbaasp_target_name','dbaasp_activity_records','dbaasp_peptides','dramp_matching_entries','result'], (r for r in output if r['dramp_matching_entries']))
    save('dbaasp_targets_not_matched.csv', ['dbaasp_target_name','dbaasp_activity_records','dbaasp_peptides','dramp_matching_entries','result'], (r for r in output if not r['dramp_matching_entries']))
    save('dramp_matching_evidence.csv', ['dbaasp_target_name','dataset','dramp_id','target_organism_text'], details)
    save('dramp_target_text_all.csv', ['dataset','dramp_id','target_organism_text'], raw)
    save('dramp_datasets_audit.csv', ['file','rows','has_target_column','nonempty_target_rows'], schemas)
    # Extract conservative *candidates* from free text for manual review. This
    # is deliberately not presented as a complete or definitive strain list.
    candidates = defaultdict(set)
    sample = {}
    pattern = re.compile(r'(?<![A-Za-z])(?:[A-Z][a-z]{2,}|[A-Z]\.)\s+[a-z][a-z-]{2,}[^()\n,;#\[\]]{0,85}')
    for row in raw:
        for chunk in pattern.findall(row['target_organism_text']):
            name = re.sub(r'\s+', ' ', chunk).strip(' .:')
            if len(name) < 6 or name.lower().startswith(('gram positive', 'gram negative', 'human pathogen')):
                continue
            candidates[name].add((row['dataset'], row['dramp_id']))
            sample.setdefault(name, row)
    dramp_candidates = []
    for name, ids in sorted(candidates.items(), key=lambda x: (-len(x[1]), x[0])):
        exact = names_by_key.get(norm(name), [])
        dramp_candidates.append({'candidate_text': name, 'dramp_rows': len(ids),
             'exact_dbaasp_names': ' | '.join(exact),
             'review_status': 'name matches DBAASP; review' if exact else 'unmatched candidate; not proof of absence',
             'example_dataset': sample[name]['dataset'], 'example_dramp_id': sample[name]['dramp_id']})
    save('dramp_extracted_candidates_review.csv', ['candidate_text','dramp_rows','exact_dbaasp_names','review_status','example_dataset','example_dramp_id'], dramp_candidates)
    summary = {'dbaasp_records_read': read, 'dbaasp_read_errors': bad, 'dbaasp_unique_target_names':len(db_count),
               'dbaasp_target_activity_records':sum(db_count.values()), 'dbaasp_names_with_dramp_text_match':sum(bool(observations[n]) for n in db_count),
               'dbaasp_names_without_dramp_text_match':sum(not observations[n] for n in db_count), 'dramp_candidate_strings': len(candidates), 'dramp_sheets':schemas,
               'warning':'A text match requires context review; an unmatched name does not establish database absence.'}
    (OUT/'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(summary,indent=2,ensure_ascii=False))


if __name__ == '__main__':
    main()
