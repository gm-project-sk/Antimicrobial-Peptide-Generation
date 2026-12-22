#!/usr/bin/env python3
"""Keep entries from the existing CSV that DBAASP reports have a 3D structure."""

import argparse
import csv
import os
import sys
import tempfile
import time

import requests


STRUCTURE_FILTERS = ("pdb", "md_model", "pdb_md_model")
URL = "https://dbaasp.org/peptides"


def fetch_matches(session, structure_filter):
    matches = {}
    offset = 0
    while True:
        response = session.get(
            URL,
            params={
                "intraChainBond.value": "all_bond",
                "threeDStructure.value": structure_filter,
                "limit": 1000,
                "offset": offset,
            },
            timeout=45,
        )
        response.raise_for_status()
        result = response.json()
        page = result["data"]
        if not page:
            if offset < result["totalCount"]:
                raise RuntimeError(f"Unexpected empty page for {structure_filter} at offset {offset}")
            break
        for entry in page:
            matches[str(entry["id"])] = entry
        offset += len(page)
        print(f"{structure_filter}: {offset}/{result['totalCount']}", file=sys.stderr)
        if offset >= result["totalCount"]:
            break
        time.sleep(0.25)
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="dbaasp_intrachain_bonds.csv")
    parser.add_argument("--output", default="dbaasp_intrachain_bonds_3d.csv")
    args = parser.parse_args()

    with open(args.input, newline="", encoding="utf-8") as input_file:
        reader = csv.DictReader(input_file)
        fields = reader.fieldnames
        if not fields or "id" not in fields:
            raise ValueError("Input must have an id column")
        original_rows = list(reader)

    matches = {}
    with requests.Session() as session:
        for label in STRUCTURE_FILTERS:
            for peptide_id, entry in fetch_matches(session, label).items():
                item = matches.setdefault(peptide_id, {"filters": [], "pdb": ""})
                item["filters"].append(label)
                if entry.get("pdb"):
                    item["pdb"] = entry["pdb"]

    output_fields = [f for f in fields if f not in ("dbaasp_3d_filters", "pdb")]
    output_fields.extend(("dbaasp_3d_filters", "pdb"))
    kept = [row for row in original_rows if row["id"] in matches]
    output_dir = os.path.dirname(os.path.abspath(args.output))
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=output_dir, delete=False) as output_file:
            temporary_name = output_file.name
            writer = csv.DictWriter(output_file, fieldnames=output_fields, extrasaction="ignore")
            writer.writeheader()
            for row in kept:
                row["dbaasp_3d_filters"] = ", ".join(matches[row["id"]]["filters"])
                row["pdb"] = matches[row["id"]]["pdb"]
                writer.writerow(row)
        os.replace(temporary_name, args.output)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)
    print(f"Kept {len(kept)} of {len(original_rows)} original entries; wrote {args.output}")


if __name__ == "__main__":
    main()
