# DBAASP and DRAMP target-name comparison

This is a **preliminary name-based comparison**, not an exhaustive list of organisms or strains exclusive to either database. It compares the local DBAASP snapshot with the authors' DRAMP 5.0 spreadsheet release, accessed on 2026-12-24. A name that was not matched cannot be treated as absent. A name that matched must still be checked in its source context.

## Files

- `strain_presence_matrix.csv`: the three-column view combining DBAASP target names and mechanically extracted DRAMP candidates. `Yes` means a DBAASP target name was recorded. DRAMP text matches and DRAMP-only candidate fragments both require context review. `Unknown` does not mean absent. Some first-column values are species, non-bacterial targets, or extraction errors rather than strains. Generate it with `python3 data_preprocessing/make_target_matrix.py` after the main comparison.
- `dbaasp_targets_all.csv`: every distinct target name in the local DBAASP `targetActivities` fields, with activity-record and peptide counts. This includes unqualified species, strains, fungi, viruses, human cells, and other targets; names are not necessarily bacteria or strains. It excludes targets that appear only in other fields such as antibiofilm and synergy records.
- `shared_name_matches.csv`: DBAASP target names found as normalized text in a DRAMP target-organism field. These are candidate matches, not all shared targets. Species-only names also match text that specifies a strain; they do not imply that a particular strain matches. A match could appear in a note or in a negated statement, so review the evidence.
- `dbaasp_targets_not_matched.csv`: DBAASP names without a normalized literal match. These are **not** proven DBAASP-only names: alternate spellings, abbreviations, different strain syntax, missing export columns, and absent activity fields can prevent a match.
- `dramp_extracted_candidates_review.csv`: candidate fragments extracted mechanically from DRAMP target text. This list is incomplete and noisy: it includes abbreviated names, non-bacterial targets and false extractions such as `Not available`. The unmatching fragments are **not** proven DRAMP-only names.
- `dramp_target_text_all.csv`: original nonempty target-organism text from the DRAMP sheets, with dataset and DRAMP ID. Some cells contain notes or unavailable-data markers. Original source text lets a reviewer check evidence and extract missed targets.
- `dramp_matching_evidence.csv`: DRAMP IDs and source text for the matched DBAASP names. A single DRAMP ID may appear in multiple category sheets.
- `dramp_datasets_audit.csv` and `summary.json`: row counts and coverage audit.
- `source_data/`: author-provided DRAMP 5.0 spreadsheets downloaded from https://github.com/Zheng-lab-cpu/DRAMP5.0. Patent and public sheets did not contain a `Target_Organism` column; their absence from this comparison does not establish that their peptides have no target data elsewhere.

## Method

The DBAASP snapshot reports 25,542 of 25,542 records processed with no download failures; the comparison reads 25,542 JSON files. For each `targetActivities` record, it counts its `targetSpecies.name`. Counts are records, not independent experiments or necessarily MIC measurements. Peptide counts are distinct local peptide IDs, not necessarily distinct chemical structures. See `dbaasp_download/run_summary.json` for the original download caveat about records changing during pagination.

DRAMP source sheets were read from their first worksheet using the `Target_Organism` column where present. Target fields are mostly free text; category sheets may overlap and the same DRAMP ID can occur in more than one. `dramp_matching_entries` counts distinct `(dataset, DRAMP ID)` pairs, not globally distinct peptides, records, strains, or MIC measurements. DRAMP category rows and the two database snapshots are not from identical dates.

Matching uses Unicode normalization, case-folding, punctuation-to-space conversion, and whole-token substring matching of each full DBAASP target name against DRAMP target text. It does not resolve abbreviated genera, taxonomy synonyms, missing spaces inside strain identifiers, typos, source-context ambiguity, or free-text lists. The DRAMP fragment extraction is only a heuristic. Both can produce errors. Do not interpret the resulting file counts as the true overlap or unique organism counts.

Re-run with `python3 data_preprocessing/compare_target_names.py` from the project root. The script uses only Python's standard library and the preserved DRAMP input files and local DBAASP records.
