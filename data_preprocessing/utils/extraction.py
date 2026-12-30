"""Export the local DBAASP snapshot. No network access or third-party packages."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

from .tables import FLAGS, PEPTIDE, STRUCTURE, TABLES, headers, project, structure_fields
from .validation import check_tables, fingerprint


DEFAULT_ROOT = Path(__file__).resolve().parents[2] / "dbaasp_data"


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON object key")
    return obj


def peptide_row(record, source_file):
    # Keep nulls and empty arrays in the parent. Nonempty child collections
    # are reproduced from their own tables during the independent read-back.
    parent = {k: v for k, v in record.items()
              if k != "dbaaspId" and (k not in TABLES or v is None or v == [])}
    row = project(parent, PEPTIDE)
    for end in ("n", "c"):
        # DBAASP uses both capitalizations. Both originals remain in metadata.
        if record.get(end + "Terminus") is None:
            row[end + "_terminus"] = (record.get(end.upper() + "Terminus") or {}).get("name")
    row.update({key: bool(record.get(field)) for key, field in FLAGS.items()})
    row["has_lowercase_residues"] = any(c.islower() for c in record.get("sequence") or "")
    row["dbaasp_id"] = record["dbaaspId"]
    row["source_file"] = source_file
    return row


def child_rows(record, available, issues):
    pid = record["dbaaspId"]
    for source, table in TABLES.items():
        items = record.get(source)
        if items is None:
            continue
        if source == "structureModel":
            items = [items]
        if not isinstance(items, list):
            raise ValueError(f"{pid} {source} must be an array")
        for index, item in enumerate(items, 1):
            if not isinstance(item, dict):
                raise ValueError(f"{pid} {source}[{index}] must be an object")

            def warn(reason):
                issues.append((pid, table.name, source, index, reason))

            row = project(item, table.columns)
            row.update({"dbaasp_id": pid, table.index: index})
            if table is STRUCTURE:
                row.update(structure_fields(source, item, available, warn))
            if item.get("peptideId") not in (None, record["id"]):
                warn("source_parent_id_mismatch")
            if source == "targetActivities":
                if not row["target_original"]:
                    warn("missing_target")
                if "MIC" in (row["measure_group"], row["measure_value"]) and (
                        row["measure_group"] and row["measure_group"] != row["measure_value"]):
                    warn("mic_label_disagreement")
            if source == "intrachainBonds" and 0 in (row["position_1"], row["position_2"]):
                warn("zero_bond_position")
            yield table.name, row


def write_table(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def stage_tables(root, paths, available, folder, reports):
    expected, issues = {}, []
    inventory = defaultdict(Counter)
    source_hash = hashlib.sha256()
    with ExitStack() as stack:
        writers = {}
        for name, columns in headers().items():
            f = stack.enter_context((folder / f"{name}.csv").open("w", newline="", encoding="utf-8"))
            writers[name] = csv.DictWriter(f, fieldnames=columns)
            writers[name].writeheader()

        for path in paths:
            data = path.read_bytes()
            source_file = path.relative_to(root).as_posix()
            source_hash.update(source_file.encode() + b"\0" + hashlib.sha256(data).digest())
            try:
                record = json.loads(data, object_pairs_hook=unique_keys)
            except ValueError as exc:
                raise ValueError(f"Invalid JSON in {source_file}: {exc}") from exc
            if not isinstance(record, dict) or str(record.get("id")) != path.stem:
                raise ValueError(f"Source ID does not match {source_file}")
            pid = record.get("dbaaspId")
            if not isinstance(pid, str) or not pid.strip() or pid in expected:
                raise ValueError(f"Missing or duplicate DBAASP ID in {source_file}: {pid!r}")
            expected[pid] = fingerprint(record)
            for key, value in record.items():
                stats = inventory[key]
                stats["present"] += 1
                stats["null"] += value is None
                stats["empty_string"] += value == ""
                stats["empty_array"] += value == []
                stats["array_items"] += len(value) if isinstance(value, list) else 0
            writers["peptides"].writerow(peptide_row(record, source_file))
            for table, row in child_rows(record, available, issues):
                writers[table].writerow(row)

    summary, missing = check_tables(folder, expected)
    fields = [(key, TABLES[key].name if key in TABLES else "peptides", stats["present"],
               len(expected) - stats["present"], stats["null"], stats["empty_string"],
               stats["empty_array"], stats["array_items"])
              for key, stats in sorted(inventory.items())]
    write_table(reports / "field_inventory.csv",
                ["source_key", "table", "present", "absent", "null", "empty_string",
                 "empty_array", "array_items"], fields)
    write_table(reports / "summary.csv", ["table", "rows", "distinct_parents"], summary)
    write_table(reports / "missing_values.csv", ["table", "column", "blank_cells", "rows"], missing)
    write_table(reports / "validation_issues.csv",
                ["dbaasp_id", "table", "source_field", "source_index", "review_reason"], issues)
    return {
        "schema_version": 1,
        "source_records_sha256": source_hash.hexdigest(),
        "raw_records": len(paths),
        "local_cif_files": len(available),
        "records_reconstructed": len(expected),
        "table_rows": {name: count for name, count, _ in summary},
        "review_counts": dict(Counter(row[-1] for row in issues)),
    }


def file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract(data_root=DEFAULT_ROOT):
    """Build and validate all outputs in temporary storage before replacing any CSV."""
    root = Path(data_root).resolve()
    raw = root / "raw"
    paths = sorted((raw / "records").glob("*.json"), key=lambda p: int(p.stem))
    if not paths:
        raise FileNotFoundError(f"No DBAASP JSON records in {raw / 'records'}")
    available = {p.stem.upper(): p.relative_to(root).as_posix()
                 for p in (raw / "pdb").glob("*.cif") if p.is_file()}
    with TemporaryDirectory(dir=root, prefix=".step00-") as temp:
        stage = Path(temp)
        folder = stage / "extracted"
        reports = stage / "reports" / "00_extraction"
        folder.mkdir()
        reports.mkdir(parents=True)
        manifest = stage_tables(root, paths, available, folder, reports)
        manifest["csv_sha256"] = {
            p.relative_to(stage).as_posix(): file_digest(p) for p in sorted(stage.rglob("*.csv"))
        }
        final = reports / "manifest.json"
        final.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        for directory in (folder, reports):
            (root / directory.relative_to(stage)).mkdir(parents=True, exist_ok=True)
        # Publish the manifest last. Unrelated files are left untouched.
        for path in [*sorted(stage.rglob("*.csv")), final]:
            path.replace(root / path.relative_to(stage))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_ROOT)
    result = extract(parser.parse_args().data_root)
    print(f"Verified {result['records_reconstructed']:,} source records")
    for table, count in result["table_rows"].items():
        print(f"{table:<35} {count:>10,}")
