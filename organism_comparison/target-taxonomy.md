# Target species and shared branches in the DBAASP snapshot

For the [graph feasibility plan and grouped coverage checks](graph-feasibility.md), see the follow-up audit. It adds order, class and phylum to the shorter family–genus–species tree counted here.

The [local snapshot](../dbaasp_download/run_summary.json) has 25,542 records. I counted tested targets in `targetActivities`, excluding organisms reported only as peptide sources or in separate activity tables. [DBAASP](https://dbaasp.org/help) also uses its target field for cells, strain names and other labels. The counts below are estimates from name matching, dated 26 December 2026.

## What the names resolve to

Of 197,338 activity rows, one lacked a target name. The remaining rows contained 8,293 distinct target strings. I matched 7,709 strings covering 185,496 rows to a single [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/datasets/taxonomy/) species identifier each. The other 584 strings remain unresolved or outside the species-level scope. They include genus-only reports and cell lines.

| Group | Species across all target activities | Species with eligible linear peptide and MIC data |
|---|---:|---:|
| Bacteria | 601 | 332 |
| Fungi | 271 | 100 |
| Other eukaryotes | 78 | 12 |
| Viruses | 62 | 0 |
| Archaea | 10 | 0 |
| **Total** | **1,022** | **444** |

The project filter uses the existing [linear peptide definition](../data_preprocessing/audit_coverage.py) and exact positive numeric MIC reports in µM or µg/ml. The count records presence in either unit. It never combines concentration values. Inequalities, ranges and different endpoints do not qualify. Each identity is counted once per species, with terminal state included. A reported measurement alone says nothing about the strength or selectivity of activity. Similar peptides can contribute separate identities.

## How much of the tree is represented?

These are cumulative counts before any train/test split. The cutoffs illustrate sensitivity to sample size. They are not minimum requirements. Of 444 represented species, 218 have just one to five eligible peptide identities.

| Minimum identities per species | All species | Bacterial species | Bacterial genera | Genera with ≥2 species | Bacterial families with ≥2 species |
|---:|---:|---:|---:|---:|---:|
| 1 | 444 | 332 | 149 | 48 | 45 |
| 10 | 178 | 145 | 73 | 22 | 22 |
| 25 | 101 | 84 | 43 | 17 | 18 |
| 50 | 59 | 47 | 28 | 9 | 10 |
| 100 | 32 | 25 | 17 | 6 | 6 |
| 250 | 15 | 14 | 11 | 3 | 4 |
| 500 | 12 | 11 | 9 | 2 | 3 |

For example, among the 47 bacterial species with at least 50 identities, 28 have a second species in their genus. Across all 37 possible same-genus pairs, 32 share at least one identity, 16 share at least 10, and 10 share at least 25. Among the 42 same-family pairs from different genera, 22 share at least 10. A shared observation requires the same DBAASP record, reference field, reported medium and unit for both species. Remaining assay conditions may differ. Pairs that share species or peptides are statistically dependent.

The [primary four-species panel](../docs/linear-amp-study.md#6-what-the-local-data-support) spans four genera and four families. Neither rank groups any of its members together. The nine-species panel spans eight genera and six families, with just one pair in a shared genus.

## Size comparison with KPPepGen

These are aggregate counts before splitting. In each row the tree contains one common root, distinct families, genera and species. Genera missing a family connect directly to the root. The combined graph adds one node per distinct amino-acid string and one link per distinct sequence–species pair with an eligible measurement. Each edge is counted once. Separate terminal states count toward the earlier identity thresholds but merge here for the sequence counts.

| DBAASP subset | Tree nodes | Tree edges | Sequences | Measured pairs | Combined nodes | Combined edges |
|---|---:|---:|---:|---:|---:|---:|
| Primary four | 13 | 12 | 7,668 | 17,545 | 7,681 | 17,557 |
| Nine | 24 | 23 | 7,854 | 24,959 | 7,878 | 24,982 |
| 47 bacteria with ≥50 identities | 95 | 94 | 8,186 | 30,250 | 8,281 | 30,344 |
| 59 species with ≥50 identities | 123 | 122 | 8,382 | 33,369 | 8,505 | 33,491 |
| 31 species with ≥100 distinct sequences | 70 | 69 | 8,231 | 31,318 | 8,301 | 31,387 |
| All 332 eligible bacteria | 551 | 550 | 8,288 | 32,994 | 8,839 | 33,544 |
| All 444 eligible species | 776 | 775 | 8,514 | 36,773 | 9,290 | 37,548 |

The four- and nine-species counts use reconciled NCBI names. Earlier tables using the first two words of the target strings can differ. At the 100 threshold there are 32 species by chemical identity and 31 by sequence. None of these thresholds establishes sufficient statistical power.

### What the authors released

I counted the annotation tables in the [authors’ Zenodo v2 release](https://zenodo.org/records/15660801) and compared them with [Figure 1](../papers/conditional/01-KPPepGen.pdf#page=3) and the [supplement, sections S1.1 and S2.1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12591163.1/ADVS-12-e07457-s001.pdf).

- The pathogen table contains 14,110 peptide identifiers, 56 labels, 64,602 rows and 64,487 distinct pairs. The extra 115 rows explain the difference between the figure and the Methods. The annotation graph alone has 14,166 nodes. The simplified hierarchy shown in the figure adds three groups and one root, plus 59 links, giving an estimated **14,170 nodes and 64,546 edges**.
- The GO term table contains 42,837 distinct terms and 83,581 term relationships. The annotation table contains 764,508 peptide identifiers, 7,266 term identifiers and 1,366,986 distinct pairs. Eight of the annotated terms are absent from the term table. The union of both tables contains **807,353 nodes and 1,450,567 edges** if every referenced identifier is retained. The release does not establish that every identifier survived model preprocessing.

DBAASP links above indicate measurements. The paper describes its pathogen links as inhibitory associations from seven databases. The two counts compare storage scale only. A peptide with an MIC report can be weak or inactive, and an unmeasured pair carries no outcome. A taxonomy is external information. Any evaluated peptide associations in a graph can also reveal the very labels an evaluation is intended to recover.

## Audit and sensitivity

The [audit script](../data_preprocessing/audit_target_taxonomy.py) checks case-insensitive whole-word prefixes against scientific names and synonyms, longest first. It allows NCBI acronyms for viruses, collapses below-species records to their species ancestor and skips ambiguous matches. A fallback recognizes older binomials in authored names at species rank. Under the stricter matching rule without this fallback, totals were 1,005 across all activities and 436 after filtering, including 325 bacteria. Both methods yielded nine multi-species bacterial genera and 16 same-genus pairs sharing at least 10 identities at the 50-identity cutoff. This is a check on one matching choice. Neither count is an official database census or a complete manual reconciliation.

The run used `names.dmp` and `nodes.dmp` from the [NCBI taxdump archive](https://ftp.ncbi.nlm.nih.gov/pub/taxonomy/taxdump.tar.gz) dated 2026-12-26. Its SHA-256 was `9b08e5e31d8317da4abc39093d4029a237fc366f56931e2e93956fdcad5e9bc6`. NCBI refreshes the archive, so later versions can change results. From the project root, pass the directory containing the two extracted files.

```sh
python3 -B data_preprocessing/audit_target_taxonomy.py /path/to/taxdump
python3 -B data_preprocessing/audit_target_taxonomy.py /path/to/taxdump --exact-only
```
