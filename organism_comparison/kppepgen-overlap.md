# Can KPPepGen serve as an independent comparison?

**Decision for the student project** — Use the NCBI hierarchy for the main comparison with species identity and a shuffled hierarchy. Treat KPPepGen as a separate, externally supervised comparison if its learned vectors are verified. Its released annotation data overlap substantially with this project's reference data.

## What is available

The [Figure 1c release inventory](kppepgen-release.md) checks the files against the [authors’ code](https://github.com/wyky481l/KPPepGen#readme). [Zenodo v2](https://zenodo.org/records/15660801) contains the initial text features, annotations and one pretraining checkpoint with both peptide and organism weights. The final pathogen prompt table is absent. The checkpoint disagrees with the current code on a projector name and a layer size. No numerical reproduction of the paper’s prompts has been verified.

The authors list seven source databases including dbAMP, a different resource from DBAASP. Databases can cover the same papers and peptide records. The [paper's supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC12591163.1/ADVS-12-e07457-s001.pdf#page=1) describes pooled pathogen labels and inhibitory associations. DBAASP records here represent the presence of an eligible MIC measurement, irrespective of the outcome.

## What the datasets share

These counts refer to the local DBAASP snapshot and the [NCBI reconciliation dated 26 December 2026](target-taxonomy.md). The comparison used the KPPepGen v2 peptide–pathogen annotation table, checked against its archive CRC. It contains 14,110 distinct strings and 64,487 distinct string–label pairs. Counts below precede any project train/test split.

| DBAASP reference subset | Distinct sequences found anywhere in the annotation table | Same sequence and corresponding label |
|---|---:|---:|
| Four-species panel | 6,353 / 7,668 (82.9%) | 14,736 / 17,545 (84.0%) |
| Nine-species panel | 6,486 / 7,854 (82.6%) | 19,124 / 24,959 (76.6%) |
| All 444 eligible species | 6,961 / 8,514 (81.8%) | No complete label crosswalk verified |

The panels overlap. Each denominator counts distinct sequences or distinct sequence–species pairs in that row only. Repeated measurements, strains and terminal forms collapse when the amino-acid string and target species agree. The sequence comparison uses case-sensitive exact equality. For the [two prespecified panels](../data_preprocessing/audit_linear_panel.py), I matched the abbreviated pathogen names in the authors' table to the corresponding panel species. I used only the direct label for each species, without pooling additional serovar labels. This assumption is specific to these panels. Initials and species epithets alone can be ambiguous. The subsequent release audit verified that the two versions list the same 56 targets. A full crosswalk to DBAASP species remains unverified.

## How to interpret this evidence

- A species name shared across the datasets establishes label coverage. This is expected when studying familiar species.
- A sequence present in the external annotation table weakens a claim of complete novelty to the full system. The table alone cannot show which examples contributed to particular trained weights.
- An identical sequence–species link is relevant to a claim of recovering unknown associations. The link does not establish that both resources recorded the same strain, experiment, concentration, or MIC.
- Freezing a representation prevents later updates. Its earlier training information remains. Evaluation of a claim about unseen peptides therefore requires accounting for the provenance of external representations as well as the local split.

No test split, model quality or measured biological performance was evaluated here. Near matches, chemical equivalence, source-publication overlap and the separate GO training corpus were outside this audit.
