# How much confidence to place in the frozen evaluators

Keep the current eight models for the first study. The main uncertainty is whether they recognize which organism a peptide favors. This review tested LLAMP on published experimental records. No generated sequences were tested.

## LLAMP validation

I used the [released LLAMP checkpoint and test split](https://github.com/GIST-CSBL/LLAMP/tree/ca836f7ebe386c347e9462d04f46ce66a92aef47) with the authors’ CLS pooling, tokenizer, species features and unchanged learned weights. Transformers 4.44.0 was installed temporarily outside the project. The installed PyTorch version could not read the legacy checkpoint with its default restricted loader, so I read the tensor arrays with a restricted parser. All learned parameters loaded. The only extra key was a position index buffer.

On all 3,741 test rows, I obtained R² of 0.5364 and mean absolute error of 0.3795 log10 µM. The [authors' inference notebook](activity/LLAMP/Inference.ipynb) reports 0.5364 and 0.3794. After removing whitespace, one test peptide also occurred in training. I excluded it from the following seven-target results. This leaves 2,364 measurements on 857 peptides. Close relatives may remain. This is an internal benchmark, with no independent validation on the generator's outputs.

### Activity classification

I applied the same illustrative 16 µM cutoff to measured and predicted MIC, counting equality as active. Balanced accuracy averages the fraction of actives and the fraction of inactives classified correctly. The final column gives approximate 95% intervals from 1,500 bootstrap samples of peptides, preserving all observations for each sampled peptide.

| Species | Measurements | Balanced accuracy | Approximate interval |
|---|---:|---:|---:|
| *E. faecium* | 55 | 78.8% | 67–90% |
| *S. aureus* | 694 | 76.0% | 73–79% |
| *K. pneumoniae* | 193 | 78.9% | 73–85% |
| *A. baumannii* | 129 | 83.3% | 76–90% |
| *P. aeruginosa* | 508 | 77.6% | 74–81% |
| *E. cloacae* | 37 | 64.9% | 49–81% |
| *E. coli* | 748 | 83.0% | 80–86% |

Giving each species equal weight yielded **77.5%** balanced accuracy (approximately 74–81%). The same analysis yielded 71.9% at 8 µM and 77.0% at 32 µM. The cutoff changes the task. These are research conventions and cannot establish a clinical breakpoint. Use a prespecified threshold for the comparison.

### Which organism was more susceptible?

For the earlier *E. coli* and *P. aeruginosa* comparison, I kept test peptides measured against both species with at least a fourfold difference in measured MIC. I compared the direction of the measured and predicted differences. This analysis uses species-level records and cannot ensure matched strain, laboratory or assay conditions.

| Lower measured MIC | Predicted *E. coli* | Predicted *P. aeruginosa* | Correct direction |
|---|---:|---:|---:|
| *E. coli* | 100 | 3 | 97.1% |
| *P. aeruginosa* | 14 | 11 | 44.0% |

Ordinary accuracy was 86.7%, but always choosing *E. coli* would score 80.5%. Balanced accuracy was **70.5%**. Only 25 peptides favored *P. aeruginosa*. This is a warning that the model may undercount that direction. Of the 21 possible species pairs, only six had at least ten clear examples in each direction on this split.

## How to interpret the other seven models

- **APEX and ANIA** can check results for their supported targets. APEX provides six groups and ANIA three. The [BATTLE-AMP benchmark](https://doi.org/10.1093/bib/bbag649) found strong APEX enrichment on one screening benchmark and substantial variation across organisms. It did not establish a single best evaluator for all seven.
- **triAMPh** has a relevant unseen-peptide split. I found 3,517 of 5,770 default test IDs in training, compared with zero of 1,748 inductive test IDs. A recurring ID can be valid for predicting missing associations. The inductive split better matches a new peptide task. The [upstream package](https://github.com/BirolLab/triAMPh) includes only a subset of reference embeddings, so its scores still need validation locally.
- **HemoPI2 and Macrel** provide preliminary hemolysis screens. [QMAP](https://www.nature.com/articles/s41598-026-56004-8) reports limited predictability for hemolysis under homology-aware testing. This is a general limitation of the endpoint, not an individual score for these downloads.
- **ToxiPep and ToxinPred3** share 4,782 exact training sequences out of 7,056 unique sequences in the ToxiPep 0.9 split. Their agreement should carry less weight than independent evidence. The [ToxiPep paper](https://doi.org/10.1016/j.csbj.2025.05.039) describes the shared sources. These flags cannot establish human-cell safety.

For the generator comparison, report each organism and each direction separately. If the ranking of generators reverses across evaluators, report that disagreement. Additional paired experimental measurements would be especially informative where one direction is rare.
