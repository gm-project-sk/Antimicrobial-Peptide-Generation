# Can one species label guide linear AMP generation?

**Research question.** When the only prompt is *Escherichia coli* or *Pseudomonas aeruginosa*, does a generator produce sequences that resemble previously unseen linear peptides with stronger measured activity against the requested species relative to the other?

Both species are [Gram-negative](https://www.nature.com/articles/srep37639), so Gram class alone cannot explain a difference. [KPPepGen](https://pubmed.ncbi.nlm.nih.gov/40953451/) provides a precedent for organism-conditioned generation. This pilot isolates the value of a species label using measurements of the same peptide against both species.

**Hypothesis.** With genuine labels, generated samples will be closer to the corresponding held-out peptide groups than samples from the same generator trained with shuffled labels. Swapping which reference group goes with each prompt should also make the match worse. If either comparison fails, the evidence for useful conditioning is inconclusive.

## What the label means

Minimum inhibitory concentration (MIC) is the lowest concentration that inhibits visible growth in the reported test. A lower MIC indicates stronger inhibition under those conditions. Label a peptide by the species with the lower MIC when at least one matched comparison shows a fourfold or larger difference and none shows a difference that large in the other direction. Fourfold is a proposed study threshold for a clear contrast. It has no clinical interpretation.

The [local DBAASP snapshot](../dbaasp_download/run_summary.json) contains 25,542 records. The [audit](../data_preprocessing/audit_coverage.py) matches the reported reference field, medium and unit within each peptide record. It takes the median of exact positive MICs for each species within that context. These [paired counts](../data_preprocessing/audit_linear_panel.py) precede any train/test split or detailed review of assay conditions.

| Outcome among 3,377 matched peptide identities | Count | Use |
|---|---:|---|
| Lower MIC for *E. coli* by the rule above | 918 | *E. coli* label |
| Lower MIC for *P. aeruginosa* by the rule above | 187 | *P. aeruginosa* label |
| No fourfold difference | 2,268 | Outside the primary comparison |
| Fourfold differences in both directions across contexts | 4 | Ambiguous, exclude |

The 1,105 labeled identities represent 1,092 distinct amino acid sequences. Three sequences appear under both labels with different terminal states. That observation alone cannot establish what caused the reversal.

## One model and one variable

- **Input at generation time.** One species label. Use the paired measurements only to assign training labels and define evaluation groups. The other species is always the comparator.
- **Output.** One candidate linear chain of 5–50 standard L-amino acid residues with a free N-terminus and an end marker for a free or amidated C-terminus. Exclude cycles, crosslinks and nonstandard residues. The screen treats missing terminal modification annotations as unmodified.
- **Comparison.** Use one small autoregressive generator. Train it with the true labels, with labels shuffled among training identities while preserving counts, and with one shared label for all identities. Keep the same examples, training budget, sampling settings and number of draws per prompt. Repeat across random seeds.

## How to decide

**Split by sequence similarity.** Use five folds that each cover both directions. Keep identical sequences, their terminal variants and close analogues in the same fold. The [existing grouping method](../data_preprocessing/audit_scaffolds.py) connects sequences with at least 80% normalized edit similarity. Applied to the 1,105 labeled identities alone, it gives 648 groups, including 125 containing a *P. aeruginosa* label. These are approximate similarity groups. [QMAP](https://pubmed.ncbi.nlm.nih.gov/42236847/) explains the motivation for separating related sequences in AMP evaluation.

**Primary test on generated samples.** For each peptide, count how often each adjacent amino acid pair occurs and divide by the number of pairs in the peptide. Compare these distributions for generated and held-out peptides using [maximum mean discrepancy](https://www.jmlr.org/papers/v13/gretton12a.html). Use the same Gaussian kernel with a bandwidth fixed from training data throughout each fold. Average the two species' distances equally. Smaller is better.

Compare the true-label distance with both controls. Then keep the generated samples fixed and exchange the two reference groups. Report each species separately. For each comparison estimate a paired 95% confidence interval for the distance reduction by resampling held-out similarity groups. Support the hypothesis only if all three intervals lie above zero. Report variation across training seeds separately.

**Diagnostic on measured peptides.** Score each held-out peptide under both prompts and see which gives it higher probability. Average the two species' success rates, awarding half credit for ties. Always guessing *E. coli* scores 83.1% ordinary accuracy and 50% balanced accuracy. Check whether length, terminal state or composition alone explain the result.

**Quality checks.** Verify that the reconstructed molecule has one open peptide backbone, the stated termini and no extra crosslinks. Report invalid draws, diversity and exact and near copies of training sequences before filtering. A result driven by copies says little about new candidates.

## Where the claim stops

[DBAASP](https://academic.oup.com/nar/advance-article/doi/10.1093/nar/gkag1050/9005753) links activity to experimental context. This screen pools strains and can combine incomplete or composite references. Check that the result survives holding out publications identified by PMID. A field saying that a peptide was tested gives no evidence of a favorable result. Untested pairs are unknown. Excluding ranges, inequalities and small differences favors well-measured, clear contrasts.

A peptide can have a fourfold preference and still be weak against both species. Sequence similarity is a proxy for agreement with a selected historical dataset. Establishing activity or selectivity of new candidates requires independent measurements. This experiment also leaves toxicity, efficacy, and transfer to other organisms open.
