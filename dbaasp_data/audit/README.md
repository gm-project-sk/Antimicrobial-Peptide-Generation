# DBAASP preprocessing audit

This audit covers the local snapshot at commit `7b695d5f`. I rebuilt the four CSVs from [notebook 00](../../data_preprocessing/00_preprocess_dbaasp.ipynb) in a temporary directory. Every field matched the [saved tables](../processed/). Only the line endings differed. A separate check of the raw IDs, eligibility, sequences, activity rows and bond links found no unexpected omissions.

## Files for inspection

| File | Contents |
|---|---|
| [excluded_records.csv](excluded_records.csv) | All 5,668 excluded IDs, their first exclusion reason, names, source strings, component IDs where present, and original file paths relative to the repository root. An empty sequence means the parent JSON has no sequence string. |
| [mic_label_review.csv](mic_label_review.csv) | 98 rows from 82 retained IDs where exactly one of the exported and original measurement labels is MIC. A blank original label is included. |
| [bond_review.csv](bond_review.csv) | 211 rows from 118 retained IDs with zero positions or other endpoint questions. The file preserves the source notes. |
| [qmap_structure_differences.csv](qmap_structure_differences.csv) | 1,498 retained IDs outside QMAP's terminal or intrachain bond rules. Each column identifies an out-of-scope annotation. These records remain in the processed tables. |

Activity and bond indexes start at one within each record. Use the ID and index together to find a row. Review flags are not additional exclusions.

## What the numbers mean

Of 25,542 raw records, 19,874 were kept and 5,668 were excluded. The excluded records comprise 4,993 monomers with X or x and unusual-residue annotations, 439 multimers and 236 multi-peptide entries. Of the 675 complex entries, 671 have no parent sequence and three share a sequence with a retained record. The exclusion unit is the DBAASP ID.

The retained records have 18,145 distinct case-sensitive strings, 157,245 target activity rows and 6,117 intrachain bond rows. The 40,093 target activities and 2,594 bonds on excluded parents remain in the raw files. All 600 local structure files match the distinct PDB IDs referenced by the downloader across the raw records. Notebook 00 reads JSON metadata only.

## Interpretation

- The eligibility flag `linear_backbone_candidate` is true for every retained ID, including 3,487 IDs with an intrachain bond. The topology label `linear` occurs on 16,387 IDs, of which 64 also have coordination-bond annotations. Check the individual counts when bond types overlap.
- The 162 bond rows with one zero can include terminal attachments. The 45 disulfide rows with two zeros lack specific endpoints. Three mainchain links have two positive positions other than the first and last together. One disulfide has a non-C endpoint under one-based indexing. These observations came from the raw annotations.
- The export prefers the grouped activity label. For 69 rows exported as MIC, the original label differs or is empty. Another 29 original MIC labels appear under different groups. Keep the reported concentration with its unit and qualifiers. For example, [record 10000](../records/10000.json), activity 1, has concentration 12.7 µM and a separate activity field of 16.048862. The export preserves both numbers.
- The separate raw hemolysis and cytotoxicity array contains 19,205 entries for 11,272 retained IDs. It is outside the three exported data tables. Likewise 388 retained IDs have no target activity row. Neither fact indicates that an eligible peptide was lost.

## QMAP comparison

The [QMAP dataset builder](https://github.com/anthol42/QMAP/blob/76f251a1227bd38cedff518f429bc71c44f460e9/data/dbaasp/build_dataset.py#L27-L92) allows no N-terminal modification or ACT, no C-terminal modification or AMD, and only DSB or AMD intrachain bonds. Within our retained IDs, 1,231 fall outside the first condition, 215 outside the second and 251 outside the third. They overlap. The remaining 18,376 pass these three checks only. This is not the size of QMAP's published benchmark.

QMAP also permits some noncanonical inputs and computes species-level bacterial MIC and red-cell HC50 consensus labels. Its [target parser](https://github.com/anthol42/QMAP/blob/76f251a1227bd38cedff518f429bc71c44f460e9/data/dbaasp/dbaasp/target.py#L19-L26) reads the original measurement value. Its [benchmark protocol](https://github.com/anthol42/QMAP/blob/76f251a1227bd38cedff518f429bc71c44f460e9/QMAP/src/qmap/benchmark/benchmark.py#L15-L23) allows external training data, with training and validation filtered separately against each held-out test split. No official split membership was tested here.
