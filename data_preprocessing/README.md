# Step 00 · DBAASP extraction

Run [the notebook](00_extract_dbaasp.ipynb) from the project root or this folder. The equivalent command from the project root uses only the Python standard library.

```sh
python3 -m data_preprocessing.utils.extraction
```

The default data root is `dbaasp_data/`. To process another local snapshot, pass `--data-root PATH` where `PATH/raw/records/` contains the numbered JSON files. The extractor reads the file names in `raw/pdb/` to identify available CIFs. It performs no downloads.

## Reading the exports

The [table guide](table_guide.md) defines every column and compares two real rows from each CSV. Open the [HTML version](table_guide.html) locally to search by field or table.

All [18 CSV tables](../dbaasp_data/extracted/) use UTF-8. Every source file contributes one row to `peptides.csv`. Use `dbaasp_id` for joins. Different IDs can share a sequence string. Related rows use a one-based index within the source array. For structures, the key also includes `structure_type`.

| Tables | What a row represents |
|---|---|
| `peptides`, `peptide_components` | An original record or one of its nested monomer snapshots |
| `target_activities`, `hemolytic_cytotoxic_activities`, `antibiofilm_activities`, `synergies` | One observation with its original labels and reference |
| `intrachain_bonds`, `interchain_bonds`, `coordination_bonds`, `unusual_amino_acids` | One original bond or residue annotation |
| `physicochemical_properties`, `smiles`, `structures` | One property, chemical representation or structure reference |
| `articles`, `source_genes`, `target_groups`, `target_objects`, `uniprots` | One entry from the corresponding source array |

Keep `sequence_original` case-sensitive. Keep `measure_group` separate from `measure_value`. Read `concentration_raw` alongside `unit_raw`, including any inequalities. The numeric `activity_raw` field can have a different value. No measurements are combined or converted here.

The [column map](utils/tables.py) exposes common values directly. Each row also carries `metadata_json` for fields that would otherwise lose information. This includes original nested objects, numeric types, unknown fields, nulls and empty values. For example, article authors remain under `authors` in the article's metadata. The CSVs preserve the source JSON content even when an input key is absent. To read raw strings with pandas, use `dtype=str, keep_default_na=False`.

The structures table combines PDB and OPM references with DBAASP model metadata. A model file name alone does not imply a local file. Conflicting or unresolved PDB references keep their original fields and leave `local_path` blank.

## Validation and reports

The extractor stages the CSVs under the data root and [reconstructs every original record](utils/validation.py) before publishing. It checks identifiers, parent links, array ordering and the digest of the reconstructed JSON, ignoring whitespace and object key order. A failed read or validation leaves previous outputs untouched. These checks verify extraction fidelity. They cannot resolve inconsistent source annotations.

- [Summary](../dbaasp_data/reports/00_extraction/summary.csv) lists row counts and distinct parents.
- [Field inventory](../dbaasp_data/reports/00_extraction/field_inventory.csv) distinguishes absent, null, empty-string and empty-array source values.
- [Missing values](../dbaasp_data/reports/00_extraction/missing_values.csv) counts blank CSV cells per column.
- [Review log](../dbaasp_data/reports/00_extraction/validation_issues.csv) flags source ambiguities without removing rows.
- [Manifest](../dbaasp_data/reports/00_extraction/manifest.json) records the source snapshot fingerprint, row counts and CSV checksums.

Run the small fixture tests with `python3 -m unittest data_preprocessing.test_extraction`. They write only to temporary directories.
