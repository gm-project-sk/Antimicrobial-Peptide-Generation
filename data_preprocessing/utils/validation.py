"""Read the staged CSVs back and check each original record before publishing."""

import csv
import hashlib
import json
from collections import Counter
from contextlib import ExitStack

from .tables import PEPTIDE, STRUCTURE, STRUCTURE_TYPES, TABLES, headers, restore


def fingerprint(record):
    # Object key order is immaterial. Array order and JSON scalar types matter.
    data = json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).digest()


def check_tables(folder, expected):
    """Reassemble parents and children in order using one buffered row per table."""
    schema = headers()
    blanks = {name: Counter() for name in schema}
    counts, parents = Counter(), Counter()
    sources = {table.name: key for key, table in TABLES.items()}
    structure_sources = {kind: key for key, kind in STRUCTURE_TYPES.items()}
    with ExitStack() as stack:
        old_limit = csv.field_size_limit(32 * 1024 * 1024)
        stack.callback(csv.field_size_limit, old_limit)
        readers = {}
        for name, columns in schema.items():
            f = stack.enter_context((folder / f"{name}.csv").open(encoding="utf-8", newline=""))
            reader = csv.DictReader(f, strict=True)
            if reader.fieldnames != columns:
                raise ValueError(f"Unexpected header in {name}.csv")
            readers[name] = reader

        def read(name):
            row = next(readers[name], None)
            if row is not None:
                if None in row or None in row.values():
                    raise ValueError(f"Malformed row in {name}.csv")
                counts[name] += 1
                blanks[name].update(key for key, value in row.items() if value == "")
            return row

        pending = {name: read(name) for name in sources}
        for pid, digest in expected.items():
            row = read("peptides")
            if row is None or row["dbaasp_id"] != pid:
                raise ValueError(f"Missing or disordered peptide {pid}")
            record = restore(row, PEPTIDE)
            record["dbaaspId"] = pid
            parents["peptides"] += 1
            for name, source in sources.items():
                child = pending[name]
                if child is not None and child["dbaasp_id"] == pid:
                    parents[name] += 1
                while child is not None and child["dbaasp_id"] == pid:
                    if name == STRUCTURE.name:
                        source = structure_sources[child["structure_type"]]
                    table = TABLES[source]
                    index = int(child[table.index])
                    item = restore(child, table.columns)
                    if source == "structureModel":
                        if index != 1 or source in record:
                            raise ValueError(f"Repeated structureModel for {pid}")
                        record[source] = item
                    else:
                        items = record.setdefault(source, [])
                        if index != len(items) + 1:
                            raise ValueError(f"Unexpected {source} index {index} for {pid}")
                        items.append(item)
                    child = read(name)
                pending[name] = child
            if fingerprint(record) != digest:
                raise ValueError(f"Reconstructed JSON differs from the source for {pid}")
        if read("peptides") is not None or any(pending.values()):
            raise ValueError("Extra or orphaned rows in staged CSVs")

    summary = [(name, counts[name], parents[name]) for name in schema]
    missing = [(name, field, blanks[name][field], counts[name])
               for name, fields in schema.items() for field in fields]
    return summary, missing
