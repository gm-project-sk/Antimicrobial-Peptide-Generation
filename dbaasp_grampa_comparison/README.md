# DBAASP versus GRAMPA target-name matrix

`strains_only_matrix.csv` is the strain-focused three-column comparison. `strain_presence_matrix.csv` is the earlier broader target-name comparison and includes species-level entries and other target types. They compare the local DBAASP snapshot with the exact [GRAMPA CSV supplied by the user](https://raw.githubusercontent.com/zswitten/Antimicrobial-Peptides/refs/heads/master/data/grampa.csv), retrieved on 2026-12-24. GRAMPA is a previously assembled file, not a current complete copy of its contributing databases.

The strain-focused matrix applies a conservative formatting heuristic: a parsable organism name followed by a candidate strain identifier containing at least one digit. Obvious species-only entries, serotypes, mammalian cell targets, viruses and ambiguous labels are omitted from it. This is **not** registry validation: some retained labels may be incorrect, ambiguous or not genuine strains, and valid strains with nonnumeric names or unusual formatting may have been omitted. `strain_filter_review.csv` preserves every omitted row and its reason, including such potential strains. `strain_filter_summary.json` records the counts. Regenerate the strain-focused files with `python3 data_preprocessing/extract_strain_matrix.py` after the main comparison.

## Interpreting cells

- **Yes:** the target label is present in that source, or a name was matched using the rules below. A Yes/Yes row is a normalized-name match, not proof that the databases contain the same peptide or measurement.
- **No:** no matching normalized organism label was found in the other **provided snapshot**, after the checks described below. This is not proof that an organism is biologically absent or that no synonym, misspelling, different classification, or other strain representation exists. Treat Yes/No and No/Yes rows as candidates for further verification, not definitive biological exclusivity.
- **Unknown:** the names, strain, genus, or source data are insufficient to settle the comparison. For example, GRAMPA records `E. coli DH5` for entries attributed to DBAASP, whereas the local DBAASP snapshot has `Escherichia coli DH5alpha`. We do not automatically equate them.

`[strain unspecified]` denotes a species-level entry, not a specific strain. In the GRAMPA CSV, 22,234 of 51,345 rows have an empty strain field. The inputs also include fungi, human cells, viruses, and other targets, and some organism labels cannot be confidently parsed; they have not been silently removed. Presence means a target is recorded, not that a peptide is effective against it.

`match_evidence.csv` retains the original target labels, counts of DBAASP activity records and GRAMPA rows, GRAMPA source databases, and a note about matching. Counts are records, not necessarily unique peptides or independent experiments. `summary.json` reports status counts and input coverage. Input snapshots are `grampa_source.csv` and `dbaasp_targets_source.csv`; the latter was extracted from `dbaasp_download/records/*.json` by the earlier DBAASP target audit. The DBAASP download run reports 25,542 records processed, with the caveat that records may change while paging.

## Matching rules

- Compare GRAMPA's abbreviated genus and species (`E. coli`) with the initial and species of the DBAASP target (`Escherichia coli`), plus the **same strain**. No strain is not treated as a match for an explicitly named strain.
- Normalize case and spacing; normalize separators around culture-collection identifiers such as `ATCC25922` and `ATCC 25922`. Other strain punctuation and words are retained. Different identifiers, e.g. `ATCC 2592` and `ATCC 25922`, are not equated.
- If a matched abbreviation/strain refers to multiple DBAASP genera, the result is Unknown rather than a guess. The single documented exception is ATCC 25923: [ATCC identifies it as Staphylococcus aureus](https://www.atcc.org/products/25923). A conflicting `Streptomyces aureus ATCC 25923` DBAASP label is retained separately with GRAMPA Unknown.
- When exact matching fails but a same or similar species is present, or a GRAMPA record cites DBAASP, use Unknown. Similarity is only used to flag possible discrepancies; it does not produce a Yes/Yes match. `B. pyocyaneus` is also flagged Unknown: the historical name *Bacillus pyocyaneus* is a [synonym of Pseudomonas aeruginosa](https://www.gbif.org/dataset/fab88965-e69d-4491-a04d-e3198b626e52/taxon/287), but the GRAMPA abbreviation alone is not sufficient to confirm the full name.
- No cross-collection strain synonym matching or comprehensive taxonomic synonym resolution was done. Unparsed names get Unknown for the other source. See the note and original labels in `match_evidence.csv`.

GRAMPA's `database` field says 38,310 rows are from DBAASP. Thus the two inputs are not independent databases or independent experimental sets. Their different dates and data processing can affect the comparison. The GRAMPA repository documents the bacterium, strain and provenance fields: https://github.com/zswitten/Antimicrobial-Peptides.

To regenerate: `python3 data_preprocessing/compare_dbaasp_grampa.py` from the project root. Only the Python standard library is needed.
