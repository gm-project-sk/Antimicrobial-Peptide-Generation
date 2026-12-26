#!/usr/bin/env python3
"""Compare target labels in a DBAASP snapshot and the supplied GRAMPA CSV.

No means no matching normalized label in the supplied snapshots; it does not
prove biological absence or resolve taxonomy/strain synonyms. Ambiguous genus
abbreviations are retained as Unknown rather than guessed.
"""
import csv
import difflib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dbaasp_grampa_comparison'


def clean(s):
    return unicodedata.normalize('NFKC', s or '').strip()


def strain_key(value):
    s = clean(value).casefold()
    s = re.sub(r'\s+', ' ', s).strip(' .()[]')
    # Only normalize separators around recognized culture collection codes.
    s = re.sub(r'\b(atcc|kctc|nctc|dsm|jcm|cgmcc)[\s.:-]*(?=\d)', r'\1 ', s)
    return s


def parse_dbaasp(name):
    # Unparseable names remain in the matrix with uncertain cross-database status.
    match = re.match(r'^([A-Z][a-z]+|[A-Z]\.)\s+([a-z][a-z-]+)(?:\s+(.*))?$', clean(name))
    if not match:
        return None
    genus, species, strain = match.groups()
    return (genus[0].casefold(), species.casefold(), strain_key(strain)), genus.rstrip('.')


def parse_grampa(bacterium, strain):
    match = re.fullmatch(r'([A-Za-z])\.\s+([A-Za-z][A-Za-z-]*)', clean(bacterium))
    if not match or match.group(2).casefold() in {'sp', 'spp'}:
        return None
    return (match.group(1).casefold(), match.group(2).casefold(), strain_key(strain))


def read(name):
    with (OUT / name).open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def write(name, columns, rows):
    with (OUT / name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(rows)


def main():
    db_groups, gr_groups = defaultdict(list), defaultdict(list)
    db_unparsed, gr_unparsed = [], defaultdict(Counter)
    source_counts = Counter()
    total_grampa = missing_strain = 0

    for r in read('dbaasp_targets_source.csv'):
        parsed = parse_dbaasp(r['dbaasp_target_name'])
        if parsed is None:
            db_unparsed.append(r)
        else:
            label, genus = parsed
            db_groups[label].append((genus, r))

    for r in read('grampa_source.csv'):
        total_grampa += 1
        source_counts[r.get('database', '')] += 1
        bacterium, strain = r.get('bacterium', '').strip(), r.get('strain', '').strip()
        missing_strain += not bool(strain)
        label = parse_grampa(bacterium, strain)
        if label is None:
            gr_unparsed[(bacterium, strain)][r.get('database', '')] += 1
        else:
            gr_groups[label].append((bacterium, strain, r.get('database', '')))

    matrix, audit = [], []
    db_species = {(k[0], k[1]) for k in db_groups}
    gr_species = {(k[0], k[1]) for k in gr_groups}
    similarity_cache = {}

    def has_similar_species(label, possible_species):
        # Similar spellings are evidence for manual review, never a confirmed
        # match. Cross-genus synonyms generally need an external taxonomy.
        cache_key = (label[0], label[1], id(possible_species))
        if cache_key not in similarity_cache:
            similarity_cache[cache_key] = any(
                initial == label[0] and species != label[1] and
                difflib.SequenceMatcher(None, species, label[1]).ratio() >= 0.82
                for initial, species in possible_species)
        return similarity_cache[cache_key]

    def append(display, db_status, gr_status, db_items, gr_items, note):
        matrix.append({'strain_or_organism': display, 'DBAASP': db_status, 'GRAMPA': gr_status})
        db_names = sorted({r['dbaasp_target_name'] for _, r in db_items})
        gr_names = sorted({f'{b} {s}'.strip() for b, s, _ in gr_items})
        sources = Counter(source for _, _, source in gr_items)
        audit.append({'strain_or_organism': display, 'DBAASP': db_status, 'GRAMPA': gr_status,
                      'dbaasp_original_names': ' | '.join(db_names),
                      'dbaasp_activity_records': sum(int(r['dbaasp_activity_records']) for _, r in db_items),
                      'grampa_original_names': ' | '.join(gr_names), 'grampa_rows': len(gr_items),
                      'grampa_data_sources': '; '.join(f'{k}: {v}' for k, v in sorted(sources.items())),
                      'note': note})

    for label in sorted(set(db_groups) | set(gr_groups)):
        d, g = db_groups.get(label, []), gr_groups.get(label, [])
        genera = {genus.casefold() for genus, _ in d}
        if d and g and label == ('s', 'aureus', 'atcc 25923') and len(genera) > 1:
            # ATCC identifies 25923 as Staphylococcus aureus. Preserve the
            # conflicting Streptomyces-labelled DBAASP record separately.
            staph = [(n, r) for n, r in d if n.casefold() == 'staphylococcus']
            other = [(n, r) for n, r in d if n.casefold() != 'staphylococcus']
            if staph:
                append(staph[0][1]['dbaasp_target_name'], 'Yes', 'Yes', staph, g,
                       'ATCC catalogue identifies strain 25923 as Staphylococcus aureus')
                for genus, row in other:
                    append(row['dbaasp_target_name'], 'Yes', 'Unknown', [(genus, row)], [],
                           'Conflicts with the ATCC catalogue identification of 25923')
                continue
        if d and g and len(genera) > 1:
            for genus in sorted(genera):
                subset = [(n, r) for n, r in d if n.casefold() == genus]
                display = subset[0][1]['dbaasp_target_name']
                append(display, 'Yes', 'Unknown', subset, [], 'GRAMPA abbreviation matches multiple DBAASP genera')
            b, strain, _ = g[0]
            display = f'{b} {strain}'.strip() + (' [strain unspecified]' if not strain else '')
            append(display, 'Unknown', 'Yes', [], g, 'GRAMPA abbreviation matches multiple DBAASP genera')
            continue
        if d:
            display = d[0][1]['dbaasp_target_name']
            if not label[2]:
                display += ' [strain unspecified]'
        else:
            b, strain, _ = g[0]
            display = f'{b} {strain}'.strip() + (' [strain unspecified]' if not strain else '')
        if d and g:
            db_status, gr_status = 'Yes', 'Yes'
            note = ('Species label only: no specific strain recorded' if not label[2]
                    else 'Matched by abbreviated genus, species and normalized strain')
        elif d:
            db_status = 'Yes'
            gr_status = 'Unknown' if label[:2] in gr_species or has_similar_species(label, gr_species) else 'No'
            note = ('Same or similar organism label exists in GRAMPA; matching is unresolved'
                    if gr_status == 'Unknown' else
                    'No matching normalized organism label in this GRAMPA snapshot; synonyms may exist')
        else:
            gr_status = 'Yes'
            # GRAMPA sometimes truncates DBAASP's strain labels, so its own
            # source attribution is direct evidence against declaring absence.
            gr_from_dbaasp = any(source.upper() == 'DBAASP' for _, _, source in g)
            # B. pyocyaneus is a historical P. aeruginosa synonym; the GRAMPA
            # abbreviation is not itself enough to conclusively resolve genus.
            known_taxon_ambiguity = label[:2] == ('b', 'pyocyaneus')
            db_status = ('Unknown' if label[:2] in db_species or gr_from_dbaasp
                         or known_taxon_ambiguity or has_similar_species(label, db_species) else 'No')
            note = ('Same/similar label, known synonym, or DBAASP source; matching is unresolved'
                    if db_status == 'Unknown' else
                    'No matching normalized organism label in this DBAASP snapshot; synonyms may exist')
        append(display, db_status, gr_status, d, g, note)

    for r in db_unparsed:
        append(r['dbaasp_target_name'], 'Yes', 'Unknown', [('', r)], [], 'DBAASP target name could not be parsed')
    for (b, strain), counts in sorted(gr_unparsed.items()):
        display = f'{b} {strain}'.strip() + (' [strain unspecified]' if not strain else '')
        items = [(b, strain, source) for source, count in counts.items() for _ in range(count)]
        append(display, 'Unknown', 'Yes', [], items, 'GRAMPA target label could not be parsed')

    order = {'Yes': 0, 'No': 1, 'Unknown': 2}
    matrix.sort(key=lambda r: (order[r['DBAASP']], order[r['GRAMPA']], r['strain_or_organism'].casefold()))
    audit.sort(key=lambda r: (order[r['DBAASP']], order[r['GRAMPA']], r['strain_or_organism'].casefold()))
    write('strain_presence_matrix.csv', ['strain_or_organism','DBAASP','GRAMPA'], matrix)
    write('match_evidence.csv', ['strain_or_organism','DBAASP','GRAMPA','dbaasp_original_names',
          'dbaasp_activity_records','grampa_original_names','grampa_rows','grampa_data_sources','note'], audit)
    counts = Counter((r['DBAASP'], r['GRAMPA']) for r in matrix)
    summary = {'grampa_rows': total_grampa, 'grampa_missing_strain_rows': missing_strain,
               'grampa_sources': dict(source_counts), 'matrix_rows': len(matrix),
               'status_counts': {f'{a}/{b}': n for (a,b), n in counts.items()},
               'dbaasp_unparsed_target_names': len(db_unparsed),
               'grampa_unparsed_target_pairs': len(gr_unparsed),
               'note': 'No means no matching normalized label in these snapshots; not proof of biological absence.'}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False)+'\n')
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
