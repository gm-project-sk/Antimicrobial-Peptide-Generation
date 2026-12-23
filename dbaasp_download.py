#!/usr/bin/env python3
"""Download DBAASP peptide detail records and referenced RCSB structures.

Records are kept as separate JSON files so interrupted runs can be resumed.
DBAASP MD model filenames are preserved in the JSON, but their download URLs
are not provided by the detail API and are not inferred here.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests


API = "https://dbaasp.org/peptides"


class Client:
    def __init__(self):
        self.session = requests.Session()
        self.last_request = 0.0

    def get(self, url, **kwargs):
        for attempt in range(4):
            time.sleep(max(0, 1.0 - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
            try:
                response = self.session.get(url, timeout=60, **kwargs)
                response.raise_for_status()
                return response
            except requests.RequestException as exc:
                if attempt == 3:
                    raise
                print(f"Request failed: {exc}; retrying", file=sys.stderr)
                time.sleep(2 ** attempt)


def save_json(path, obj):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(path)


def structure_ids(obj):
    """Find RCSB IDs in PDB references, including those nested in monomers."""
    found = set()
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key == 'pdbs' and isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        for field in ('pdbUrl', 'name'):
                            match = re.search(r'(?:structure/|^)([0-9][A-Za-z0-9]{3})(?:\b|_)', str(item.get(field, '')))
                            if match:
                                found.add(match.group(1).upper())
            found.update(structure_ids(value))
    elif isinstance(obj, list):
        for value in obj:
            found.update(structure_ids(value))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='dbaasp_download', help='output directory')
    parser.add_argument('--max-records', type=int, default=None, help='limit total records, useful for a test')
    parser.add_argument('--page-size', type=int, default=1000, help='search results per API request (default: 1000)')
    parser.add_argument('--no-pdb', action='store_true', help='only save JSON records')
    args = parser.parse_args()
    if args.max_records is not None and args.max_records < 1:
        parser.error('--max-records must be positive')
    if args.page_size < 1:
        parser.error('--page-size must be positive')

    root = Path(args.output)
    records, structures = root / 'records', root / 'pdb'
    records.mkdir(parents=True, exist_ok=True)
    if not args.no_pdb:
        structures.mkdir(exist_ok=True)
    client = Client()
    offset = 0
    failed = []
    while True:
        response = client.get(API, params={'limit': args.page_size, 'offset': offset}).json()
        page, total = response['data'], response['totalCount']
        if not page:
            if offset < total:
                raise RuntimeError(f'Unexpected empty page at {offset} of {total}')
            break
        for entry in page:
            if args.max_records is not None and offset >= args.max_records:
                break
            peptide_id = entry['id']
            target = records / f'{peptide_id}.json'
            if target.exists():
                try:
                    detail = json.loads(target.read_text(encoding='utf-8'))
                    if detail.get('id') != peptide_id:
                        raise ValueError('record ID mismatch')
                except (ValueError, OSError):
                    detail = None
            else:
                detail = None
            if detail is None:
                try:
                    detail = client.get(f'{API}/{peptide_id}').json()
                    if detail.get('id') != peptide_id:
                        raise ValueError(f'Unexpected record for {peptide_id}')
                    save_json(target, detail)
                except (requests.RequestException, ValueError) as exc:
                    failed.append(f'peptide {peptide_id}: {exc}')
                    print(f'Failed peptide {peptide_id}: {exc}', file=sys.stderr)
                    offset += 1
                    continue
            if not args.no_pdb:
                for pdb_id in sorted(structure_ids(detail)):
                    pdb_path = structures / f'{pdb_id}.cif'
                    if not pdb_path.exists():
                        try:
                            content = client.get(f'https://files.rcsb.org/download/{pdb_id}.cif').content
                            temp = pdb_path.with_suffix('.cif.tmp')
                            temp.write_bytes(content)
                            temp.replace(pdb_path)
                        except requests.RequestException as exc:
                            failed.append(f'PDB {pdb_id}: {exc}')
                            print(f'Failed PDB {pdb_id}: {exc}', file=sys.stderr)
            offset += 1
            print(f'Processed {offset}/{total}: {detail.get("dbaaspId", peptide_id)}', flush=True)
        if offset >= total or (args.max_records is not None and offset >= args.max_records):
            break
    save_json(root / 'run_summary.json', {'processed': offset, 'reported_total': total, 'failures': failed, 'note': 'DBAASP records can change while paging; structureModel filenames are metadata, not downloaded MD files.'})
    if failed:
        print(f'{len(failed)} downloads failed; rerun to retry. See run_summary.json.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
