# AMP evaluation metrics in one place

[Mathematical definitions, notation and worked examples for all six groups](formulas.md)

[1. General quality](#1-general-generation-quality) · [2. Conditional fidelity](#2-conditional-fidelity) · [3. Sensitivity](#3-sensitivity) · [4. Embeddings](#4-embedding-analysis) · [5. Comparisons](#5-comparing-models) · [6. Other measures](#6-other-measures-in-the-papers)

A generator can copy training data, miss groups of real examples, ignore an input or exaggerate differences between labels. Each problem needs a different check. Similarity to recorded AMPs and agreement with a predictor cannot establish measured biological activity.

## 1. General generation quality

### Precision, Recall, Density and Coverage (PRDC)

**Question.** Do generated peptides resemble real examples, and how much of the reference collection do they represent? Here each point represents a peptide. The organism embeddings under comparison are a separate input.

Imagine four held-out AMP embeddings at positions 0, 2, 10 and 12 on a one-dimensional map. Three generated peptide embeddings sit at 0.5, 1.5 and 30. The numbers are fictional coordinates. With $k=1$, a point's neighborhood extends to the nearest other point in its own collection. The four real radii are all 2. The generated radii are 1, 1 and 28.5.

| Metric | What earns credit? | Result |
|---|---|---:|
| Generative Precision | A generated point falls inside at least one real neighborhood. | 2/3 |
| Generative Recall | A real point falls inside at least one generated neighborhood. | 4/4 |
| Density | Count all real neighborhoods containing each generated point. Average those counts and divide by $k$. | (2 + 2 + 0)/3 = 1.33 |
| Coverage | A real neighborhood contains at least one generated point. | 2/4 |

**Why do Recall and Coverage disagree?** The generated outlier at 30 has radius $30-1.5=28.5$. Its neighborhood reaches all the way back to 1.5, so it includes 10 and 12. Recall credits both. The real neighborhoods around 10 and 12 have radius 2. Neither contains a generated point. Coverage detects the missing group.

Precision, Recall and Coverage range from 0 to 1. Higher means more points pass the corresponding test. Density can exceed 1. Concentrating outputs in one region can raise Density while leaving Coverage low. Results depend on the common evaluation space, distance, $k$, sample sizes and boundary convention.

[Full calculation](01-neighborhoods.md) · [Kynkäänniemi et al., 2019](https://proceedings.neurips.cc/paper/2019/file/0234c510bc6d908b28c70ff313743079-Paper.pdf) · [Naeem et al., 2020](https://proceedings.mlr.press/v119/naeem20a.html)

### Validity, diversity and copying

Suppose 100 attempts produce 90 valid outputs. Among them are 72 distinct identities and 9 draws already present in training. Repeats count in the rates below.

| Metric | Calculation or meaning |
|---|---|
| Validity | Valid attempts / all attempts = 90%. State which format rules are checked. |
| Uniqueness | Distinct valid identities / valid draws = 72/90 = 80%. |
| Repeat rate | Excess copies / valid draws = 18/90 = 20%. |
| Exact training hit rate | Valid draws found in training / valid draws = 9/90 = 10%. |
| Exact novelty | One minus the hit rate = 90%. Identify the reference archive, which can differ between papers. |
| Internal diversity | Average edit distance over pairs of generated draws. Divide each distance by the longer sequence length for a normalized value in [0,1]. |
| Nearest training distance | For each output, take the smallest distance to any training example. Summarize the mean, median and lower quantiles. Some papers call the mean continuous novelty. |
| Near-copy rate | Fraction within a stated distance of training. Say whether exact hits count. |
| Maximum sequence identity | Highest sequence identity to a reference example under the specified alignment convention. |
| Vendi score | Effective number of distinct examples under a similarity rule. Range from 1 to the sample count with standard normalization. |
| N-gram Jaccard overlap | Shared short patterns divided by all distinct patterns present in either set. Counts ignore repetitions. |
| Maximum Tanimoto similarity | For binary molecular fingerprints, the largest shared-feature fraction over reference molecules. It compares molecular features, which can differ from string resemblance. |

No valid outputs means the summaries over valid draws are undefined. Sequence-only and sequence-plus-terminal-state identity rules can yield different counts. [Worked examples](02-samples.md)

### Whole distributions

| Metric | What the calculation sees | Limitation |
|---|---|---|
| MMD and MMD² | Squared maximum mean discrepancy equals mean real–real similarity plus mean generated–generated similarity minus twice mean cross-similarity. | Depends on the kernel and scale. MMD² is not an error percentage. |
| Fréchet distance, FPD or FBD | Differences in means and covariances under a Gaussian approximation. | Different distributions can share those summaries. Check distance versus squared distance. |
| Wasserstein-1 | Average distance probability mass has to move. In one dimension with equal sample counts, average absolute differences between sorted values. | Comparing features individually can miss their dependence. |
| Jensen–Shannon divergence | Average divergence from the equal mixture of the two histograms. Range 0 to 1 bit with base-2 logarithms. | Binning matters. Its square root is the Jensen–Shannon distance. |
| KL divergence | Average log probability ratio under the first distribution. | Direction matters. Missing support can give infinity. |
| Length, residue frequency and property distributions | Compare named features across collections. | Correct means can hide missing subgroups and differences in ordering. |

Smaller discrepancies mean closer agreement on the chosen representation. A real-versus-real comparison of comparable size gives useful context for sampling variability. [Worked examples](03-distributions.md)

## 2. Conditional fidelity

**Question.** Does agreement survive when we inspect each organism label separately? These measures can apply with or without a requested MIC if the required labels or references exist.

| Metric | Calculation or meaning |
|---|---|
| Per-label discrepancy | Compare the generated and held-out distributions for the same label, for example with MMD². Smaller means closer agreement. |
| Macro-average discrepancy | Average the per-label discrepancies with equal weight per label. |
| Frequency-weighted discrepancy | Weight each label by its share of reference records. |
| Pooled discrepancy | Ignore labels and compare the combined collections. It can hide a complete label reversal. |
| Matched versus alternative distance matrix | Rows represent requested labels and columns represent reference labels. Inspect diagonal and off-diagonal cells separately. |
| Top-1 label recovery | Fraction where the highest-ranked label matches the request. Multiple legitimate labels complicate interpretation. |
| Confusion matrix | Count requested labels by row and assigned labels by column. Off-diagonal cells expose confusions. |
| Classification precision | Correct assignments of a label divided by all assignments to it. |
| Per-class recall | Correct assignments of a label divided by all requests for it. |
| Balanced accuracy | Mean of class recalls. Each class gets equal weight. |
| F1 and macro F1 | Per class, compute $2TP/(2TP+FP+FN)$ from true positives, false positives and false negatives. Average the class scores equally for macro F1. |
| Diagonal enrichment | Matching assignment probability minus average alternative probability. Zero means parity. |
| Matched specificity ratio | Matching probability divided by average alternative probability. One means parity. A zero denominator makes the ratio undefined. |
| Classification Accuracy Score | Accuracy on real labeled examples of a classifier trained on synthetic examples. This reverses the usual direction of label recovery. |

High label recovery can reflect exaggerated differences and reduced variety. Classification precision and recall count label decisions. Generative Precision and Recall count points in neighborhoods. [Worked examples](04-conditions.md)

## 3. Sensitivity

| Measure | What it answers |
|---|---|
| Paired change rate | Fraction of matched output pairs differing at all. |
| Mean paired edit distance | Average magnitude of the change. Specify raw versus normalized edits and whether the denominator includes unchanged pairs. |
| Between-label distribution gap | Distance between collections under different labels. Ordinary within-label variation provides context. |
| Ablation or shuffle contrast | Change in a named score when information is removed or reassigned. Specify whether the change occurred during learning or evaluation. |
| Internal influence share | A model-specific attribution of a response to an input or layer. Different architectures may lack a shared scale. |
| MIC or other numerical condition MAE | Average absolute gap between a numerical request and a comparable outcome. With no request, adherence is undefined. A predicted outcome gives proxy agreement only. |

Higher sensitivity means a larger or more frequent response. It cannot show whether the direction was appropriate. Arbitrarily pairing independent outputs does not yield a controlled change rate. [Paired examples](04-conditions.md#paired-change-rate)

## 4. Embedding analysis

| Metric | Interpretation |
|---|---|
| Cosine similarity | Agreement between vector directions, from −1 to 1 for nonzero vectors. |
| Nearest-neighbor purity | Fraction of neighbors sharing a known category such as genus. State which labels have eligible peers. |
| Silhouette coefficient | Compare mean within-group distance $a$ with the nearest competing group mean distance $b$ using $(b-a)/\max(a,b)$. Values near 1 indicate separation. |
| Representational similarity analysis (RSA) | Correlation between corresponding pairwise distances, often using ranks. A constant distance list makes rank correlation undefined. |
| Linear centered kernel alignment (CKA) | Agreement between centered similarity patterns for the same examples across representations. Standard linear CKA ranges from 0 to 1 when defined. |
| Effective rank | Exponential of the entropy of normalized singular values. It describes how many directions carry the variation. |
| Probe accuracy and selectivity | Accuracy of a separate classifier reading a known property, and its gain over a control task. The original model may ignore recoverable information. |

PCA, t-SNE, UMAP and attention plots illustrate patterns. A visual cluster cannot establish causal use. [Worked calculations](05-representations.md)

## 5. Comparing models

| Summary | Calculation or meaning |
|---|---|
| Paired gain | For lower-is-better error, A minus B on shared cases. A positive number favors B. Reverse the subtraction for higher-is-better scores. |
| Gain over ID or stable random codes | Difference from each baseline on the same scale. A stable random vector can identify a familiar label. |
| Architecture interaction | Difference between the embedding gains within two architectures. Two systems differing in both factors cannot isolate this interaction. |
| Run mean, standard deviation and success rate | Typical result, spread across independent training runs and proportion meeting the stated success criteria. |
| Paired confidence interval | Uncertainty in the difference. State whether it covers reference groups, generated draws, training runs or a combination. |
| Subgroup comparisons | Frequent versus rare labels and familiar versus unseen labels may give different rankings. |
| Retention rate | Retained count divided by original count. Show raw and selected results separately. |
| Resource measures | Runtime per epoch, total GPU-hours, peak memory, generation time for a fixed count and checker time per sample. |

[Worked comparison and uncertainty examples](06-comparisons.md)

## 6. Other measures in the papers

| Metric | What it describes |
|---|---|
| MAE, MSE and RMSE | Mean absolute error, mean squared error and its square root against known outcomes. State the scale and units. |
| Spearman correlation and Kendall's tau | Ranking agreement. Predictions can have perfect order and a large numerical offset. |
| R² | Numerical fit relative to a mean baseline in the standard coefficient of determination. It can be negative. |
| Sequence entropy | Diversity of the symbol frequency distribution. It ignores symbol order. |
| Loss, perplexity and pseudo-perplexity | Model fit or sequence plausibility under a specified scoring convention. Raw losses from different model families rarely share a scale. |
| BLEU | Reference n-gram precision with a brevity penalty. Legitimate new outputs can have little reference overlap. |
| Predictor-positive fraction and score distribution | What an external model assigns to the collection. These inherit the evaluator's biases. |
| Predicted structure confidence (pLDDT), contact density and fold novelty | Properties of predicted structures or their similarity to an archive. Model confidence differs from experimental verification. |

[Paper-by-paper sources](../evaluation-paper-guide.md) · [A/B comparison](../evaluation-walkthrough.md) · [Original notes](../metrics.md)
