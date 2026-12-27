# Evaluating organism embeddings in linear AMP generation

[How to measure what changes when an embedding replaces a species ID](metrics/embedding-comparison.md) · A seven-label example and two ways to explain a tied score.

[All metrics in one file](metrics/all-metrics.md) · [Formulas and worked examples](metrics/formulas.md) · [Start with the four neighborhood metrics](metrics/01-neighborhoods.md)

## Worked lessons

**Start with [Precision, Recall, Density and Coverage](metrics/01-neighborhoods.md).** Four real points form two groups. A generator misses the second group entirely. Why does Recall still give it 100%? Work through the distances by hand, then change one point to see which scores move.

Each lesson starts with a question and a case where a simpler comparison can mislead. The examples explain the inputs, arithmetic, formula, scale and limits of each score. All example inputs are fictional.

1. [Neighborhoods](metrics/01-neighborhoods.md) — Why do [Recall](metrics/01-neighborhoods.md#generative-recall) and [Coverage](metrics/01-neighborhoods.md#coverage) disagree? How can [Density](metrics/01-neighborhoods.md#density) exceed 1?
2. [Individual samples](metrics/02-samples.md) — How can 75% of outputs be new while 75% are within one edit of training? Includes validity, uniqueness, novelty, pairwise distance, copying and Vendi score.
3. [Distributions](metrics/03-distributions.md) — How can collections with identical means and variances be completely different? Includes MMD, Fréchet distance, Wasserstein-1 and Jensen–Shannon divergence.
4. [Conditional generation](metrics/04-conditions.md) — Why can perfect label recovery signal a loss of diversity? Includes conditional fidelity, top-1, balanced accuracy, macro F1, paired sensitivity, enrichment, ratios and numerical conditions.
5. [Inside an embedding](metrics/05-representations.md) — How can every nearest neighbor have the right label while the overall groups overlap? Includes purity, silhouette, cosine similarity, RSA, CKA, effective rank and probes.
6. [Comparing models](metrics/06-comparisons.md) — Did the embedding help, did the architecture matter, and how much uncertainty remains? Includes paired gains, controls, interactions, run variation and confidence intervals.

**How MIC changes the question.** The general scores and organism-label comparisons apply with or without a requested minimum inhibitory concentration. An [error against a numerical request](metrics/04-conditions.md#mean-absolute-error-for-a-numerical-condition) needs that request and a comparable outcome. A prediction and a measurement support different conclusions.

[Complete A/B example](evaluation-walkthrough.md) · [Papers mapped to figures](evaluation-paper-guide.md) · [Quick reference](#what-to-report-first)

## Project question

**Research question** — When does an organism embedding add information beyond a species identifier, and does the answer depend on the model architecture?

The main comparison is the **change in conditional fidelity** when the representation changes. Check whether that change survives controls for arbitrary identifiers, repeated observations and near copies. Report general generation quality alongside it so a gain from copying is visible.

This is a proposed evaluation guide. All worked scores are hypothetical. The section on [the local data](#what-the-local-data-can-support) uses counts from the project audit. No trained model results are reported.

## What to report first

| Question | Main measure | Interpretation |
|---|---|---|
| Are the outputs structurally admissible? | [Validity](#validity-diversity-and-copying) | Higher is better. Identify rules guaranteed by construction. |
| Is the model repeating or copying examples? | [Uniqueness, diversity, nearest training distance and near-copy rate](#validity-diversity-and-copying) | High uniqueness can coexist with extensive copying. |
| Does it reproduce the held-out distribution? | [Pooled MMD and coverage](#distributional-fidelity-and-coverage) | Low discrepancy and broad coverage are complementary. |
| Does the organism label matter? | [Sensitivity and per-organism discrepancy](#organism-conditioned-evaluation) | A large response to the label can point in the wrong direction. |
| Does the embedding contribute beyond identity? | [Paired gains against ID, random and reassigned controls](#explaining-why-representations-differ) | The strongest evidence comes from agreement across controls. |
| Does the effect depend on the architecture? | [Difference in gains](#architecture-interaction) | Compare the gains directly, with uncertainty. |
| What does the representation preserve? | [Similarity, effective rank, RSA and probes](#looking-inside-an-embedding) | These provide clues about the mechanism. |
| How reliable is the conclusion? | [Intervals, seed variability and sensitivity checks](#uncertainty-and-reproducibility) | Separate data uncertainty from training variability. |

Keep these measures separate. A single weighted score can hide a loss of coverage, a rise in copying or a failure on a less frequent organism.

## Define the comparison

| Symbol | Meaning |
|---|---|
| $T$ | Training identities across **all** organisms |
| $R$ and $R_c$ | Held-out reference examples overall and for organism $c$ |
| $N$ | Number of raw draws, including invalid outputs and repeats |
| $G=(g_1,\ldots,g_n)$ | Valid draws, with duplicates retained. $G_c$ is the subset for label $c$. |
| $K$ | Number of organism labels included in the comparison |
| pp | Percentage points. A change from 60% to 65% is +5 pp. |

Use **training data for copying** and **held-out data for fidelity**. Keep variants of the same sequence and closely related examples in the same split. Use the same split, evaluator, feature definitions and sample budgets across models. If post-filtering is present, report the raw and retained pools separately, including the fraction retained.

In this project, a peptide identity includes its sequence and terminal state. Report exact duplicates by identity and also by sequence alone. A change to the terminal annotation can create a new identity without changing a single residue. A sequence found in training under a different organism is still a global training hit.

**Three different claims.** Sensitivity concerns whether changing a label changes the output. Conditional fidelity concerns agreement with the recorded distribution for that label. Biological specificity concerns measured differences in activity. Computational comparisons of generated outputs alone cannot establish the third claim.

## Validity, diversity and copying

### A worked example with five draws

Use abstract digit strings to make the arithmetic visible. The toy rule accepts exactly four digits. The training set contains **1111** and **3333**. The draws are **1111**, **1112**, **1112**, **9999** and **X**. The final draw is invalid.

| Metric | Definition | Worked result |
|---|---|---|
| Validity | Valid draws divided by all attempts | 4/5 = **80%** |
| Uniqueness | Distinct valid objects divided by valid draws | 3/4 = **75%** |
| Exact training hit rate | Valid draws found in training divided by valid draws | 1/4 = **25%** |
| Exact novelty | Valid draws absent from training divided by valid draws | 3/4 = **75%** |
| Diversity | Mean normalized edit distance over all unordered pairs of valid draw indices | 3.5/6 = **0.583** |
| Nearest training distance | Smallest normalized distance to any training example for each draw | **0, 0.25, 0.25, 1** |
| Near-copy rate including exact hits | Fraction with nearest distance at or below a declared threshold | At 0.25, 3/4 = **75%** |
| Near-copy rate excluding exact hits | Fraction with positive nearest distance at or below the threshold | At 0.25, 2/4 = **50%** |

The duplicate **1112** counts twice. If you deduplicate before calculating novelty, the result changes to 2/3. Both summaries can be useful if the denominator is explicit. When there are no valid draws, report validity and mark the other scores undefined. Pairwise diversity needs at least two draws.

For nonempty sequences, one normalized edit distance and the corresponding summary statistics are

$$
d(x,y)=\frac{\operatorname{Levenshtein}(x,y)}{\max(\operatorname{len}(x),\operatorname{len}(y))},
\qquad d_{\min}(x,T)=\min_{t\in T} d(x,t).
$$

$$
\operatorname{Diversity}(G)=\frac{2}{n(n-1)}\sum_{i<j}d(g_i,g_j).
$$

The six pair distances in the example are 0.25, 0.25, 1, 0, 1 and 1. A generator can return many distinct sequences only one edit apart. Report the median and lower tail of nearest training distances, along with the exact hit rate. The toy cutoff illustrates the definition. In the report, justify any cutoff and show how the conclusion changes across thresholds.

For linear peptides, document which structural rules the checker enforces, including whether the chain and terminal annotations are consistent. If the output format guarantees validity, describe that guarantee and report failures separately. Passing a structural check gives no evidence of antimicrobial activity.

See [seqme, Table 1](https://doi.org/10.1093/bioadv/vbag212) for sequence metrics and [QMAP](https://doi.org/10.1038/s41598-026-56004-8) for how train–test similarity affected a peptide prediction benchmark.

## Distributional fidelity and coverage

### Maximum mean discrepancy

**MMD** compares two distributions using a kernel $k$, a function that measures similarity between examples. The squared population quantity is

$$
\operatorname{MMD}^2(R,G)=
\mathbb E[k(r,r')]+\mathbb E[k(g,g')]-2\mathbb E[k(r,g)].
$$

Here $r,r'$ are independent reference draws and $g,g'$ are independent generated draws. If the three average similarities are 0.60, 0.54 and 0.55 respectively, the estimated squared discrepancy is $0.60+0.54-2(0.55)=0.04$. The corresponding MMD is 0.20.

Smaller values mean closer agreement under the chosen features and kernel. Compare against the discrepancy between two equally sized subsets of real data. A value of 0.04 has a different interpretation if real-versus-real comparisons typically give 0.038 than if they give 0.002.

- Use one common, fixed evaluation representation across the competing models. Letting each model score itself in its own embedding space changes the measuring scale.
- Record the kernel, bandwidth, sample counts and whether the reported statistic is MMD or MMD². An unbiased finite-sample estimator of MMD² can be slightly negative even though the population quantity is nonnegative.
- Include an interpretable feature comparison such as length distribution. When length is supplied explicitly, matching it mainly checks that constraint.

Source — [Gretton et al., A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html).

### Generative precision, recall and coverage

[Work through the same points for all four PRDC metrics](metrics/01-neighborhoods.md), including Density. The example shows how an isolated generated point can inflate Recall and why Coverage can still overlook a rare group.

These metrics use neighborhoods in a shared feature space. The chosen representation and neighborhood size affect the results.

| Metric | What counts as a success? | Example |
|---|---|---|
| Generative precision | A generated point falls inside the estimated support of the held-out examples. | 92 of 100 generated points qualify, giving **92% precision**. |
| Generative recall | A held-out point falls inside the estimated support of generated samples. | 31 of 100 reference points qualify, giving **31% recall**. |
| Density | Count all reference neighborhoods containing each generated point, average and divide by $k$. | Four memberships across three generated points with $k=1$ give **1.33**. This is a normalized count. |
| Neighborhood coverage | A neighborhood around a reference point contains at least one generated sample. | 35 of 100 reference neighborhoods are touched, giving **35% coverage**. |

High precision with low recall can indicate concentration on a narrow subset. Recall uses neighborhoods defined by the generated data. Coverage uses neighborhoods defined by the reference data. Keep sample counts comparable because larger pools have more opportunities to cover a neighborhood.

Sources — [Kynkäänniemi et al. on generative precision and recall](https://proceedings.neurips.cc/paper/2019/file/0234c510bc6d908b28c70ff313743079-Paper.pdf) and [Naeem et al. on density and coverage](https://proceedings.mlr.press/v119/naeem20a.html).

### Optional ways to inspect discrepancies

| Metric | What it captures | Example and limitation |
|---|---|---|
| Fréchet biological distance | Agreement of feature means and covariances under a Gaussian approximation | Two distributions with the same first two moments can score zero even if one has two clusters and the other has one. |
| Wasserstein-1 distance | How far probability mass has to move to match another distribution | Shifting every length by two positions gives a distance of two in length units. Only the specified feature is compared. |
| Jensen–Shannon divergence | Disagreement between two probability histograms | With base-2 logs, identical histograms give 0 and disjoint histograms give 1. The bin definitions matter. |
| [Vendi score](https://arxiv.org/abs/2210.02410) | Effective number of distinct samples under a similarity function | For a normalized similarity matrix, identical samples give 1 and ten mutually orthogonal samples give 10. Diversity alone cannot establish fidelity. |
| N-gram Jaccard similarity | Overlap of sets of consecutive token patterns | Six shared patterns in a union of ten give 0.60. A set comparison discards frequency information. |

## Organism-conditioned evaluation

### Why pooling can hide a complete label reversal

Imagine equal numbers of examples labeled A and B. The reference has 80% short sequences for A and 20% for B. Length is a toy feature here and is free to vary.

| Example | Short for A | Short for B | Pooled short | Absolute gap between labels | Mean absolute error per label |
|---|---:|---:|---:|---:|---:|
| Aligned | 80% | 20% | 50% | 60 pp | 0 pp |
| Ignores labels | 50% | 50% | 50% | 0 pp | 30 pp |
| Reverses labels | 20% | 80% | 50% | 60 pp | 60 pp |
| Overproduces short sequences | 100% | 40% | 70% | 60 pp | 20 pp |

The first three models agree perfectly with the pooled short fraction. The aligned and reversed models also have identical gaps between labels. Checking each label against its own reference exposes the reversal. This issue occurs across conditional generative modeling, as illustrated by [Benny et al.](https://doi.org/10.1007/s11263-020-01424-w).

### Conditional fidelity

For a distribution discrepancy $D$, report each $D(R_c,G_c)$ and its equal-weight average across organisms.

$$
D_{\mathrm{macro}}=\frac{1}{K}\sum_{c=1}^{K}D(R_c,G_c).
$$

For example, discrepancies of 0.03, 0.04, 0.21 and 0.24 give a macro average of 0.130. A second model with 0.05, 0.06, 0.07 and 0.08 averages 0.065. The first model wins for two labels while the second is more consistent.

Report the reference count for each label. A frequency-weighted mean emphasizes common organisms. A pooled discrepancy compares the mixed distributions and can differ from either average. Flag labels with insufficient data rather than silently dropping them.

### Sensitivity to a label change

When two archived sets of outputs share the same random inputs and differ only in the supplied label, report the fraction of pairs that change and their mean edit distance. If 75 of 100 pairs differ, the change rate is **75%**. One changed token and a completely different sequence both count as a change, so the distance adds context.

For independent samples, compare between-label distribution distances with the variation between two same-label samples of equal size. A gap of 0.06 is weak evidence if same-label comparisons routinely reach 0.07. Randomly pairing independent sequences does not produce a controlled label-swap test.

### Label recovery

An independent evaluator can estimate how often a requested label is recoverable from the output. Report the confusion matrix, per-class recall and macro average. First verify the evaluator on held-out real examples.

| Requested label | Assigned A | Assigned B | Assigned C | Assigned D |
|---|---:|---:|---:|---:|
| A | 70 | 20 | 5 | 5 |
| B | 25 | 60 | 10 | 5 |
| C | 5 | 5 | 80 | 10 |
| D | 10 | 5 | 20 | 65 |

Here the top-1 accuracy is $(70+60+80+65)/400=68.75\%$. A and B are frequently confused. Check whether the same pattern occurs on real data before attributing it to the generator.

Top-1 recovery assumes a single correct category. A peptide may have multiple measured organism associations. Missing measurements remain unknown. If the evaluator is trained on what researchers chose to test, the score can capture study selection. Report recovery as a proxy and keep the evaluator independent of any filtering or ranking step.

**Recovery can rise as fidelity falls.** A generator that drops every ambiguous example makes the requested label easy to guess. Compare recovery on real examples with recovery on generated examples and inspect within-label coverage. The [two-studio example](evaluation-walkthrough.md#1-a-model-can-be-too-easy-to-recognize) shows why 100% recovery can be misleading.

Two examples from the paper collection illustrate different meanings of label recovery.

- [KPPepGen, Figure 3c](papers/conditional/01-KPPepGen.pdf#page=6) compares prompt representations using top-1 pathogen assignment across 56 targets. [Published paper](https://doi.org/10.1002/advs.202507457)
- [AMPHORA, Figure 2](papers/conditional/04-AMPHORA.pdf#page=10) uses an embedding-based assignment score for four broad target classes. Its macro F1 cannot be interpreted as species-level accuracy. [Figure 3a](papers/conditional/04-AMPHORA.pdf#page=11) separately compares matched and alternative species assignments. [Preprint](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1)

### What the local data can support

The [local coverage audit](linear-amp-study.md#6-what-the-local-data-support) counts **7,889 identities, 18,001 identity–species observations and 2,970 sequence similarity groups** in the four-species panel. Only 999 identities have measurements for all four species in one shared reported context. Similarity groups are approximate and can link dissimilar members through chains of intermediate sequences.

One matched subset in the [audit](data_preprocessing/audit_linear_panel.py) has 918 observations in one measured direction and 187 in the other. Always guessing the majority direction gives $918/1105=83.08\%$ accuracy on this subset before splitting. Its **balanced accuracy** is only $(100\%+0\%)/2=50\%$ because it misses the entire minority class.

For a retrospective model readout that distinguishes two measured outcomes, report the recall of each direction and their average. Keep matched observations together, report observed ties and missing cases separately, and derive any majority baseline from the training split. A sequence-only generator has no direct measured response for a new output. An external prediction is another proxy.

See the [balanced accuracy definition](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html). The counts describe the local snapshot and its eligibility rules. Claims about unseen organisms require separate evidence.

## Explaining why representations differ

An experiment is most informative when two explanations predict different results. Decide in advance which comparison would distinguish them.

| Possible explanation | Comparison | How to interpret the result |
|---|---|---|
| Any unique code is sufficient. | Learned category IDs versus the proposed representation | A tie with a narrow interval limits the evidence for an additional benefit on known labels. |
| The input shape or projection explains the gain. | Fixed random vectors with the same width, similar norms and the same projection as the external vectors | If random vectors gain just as much, the result gives little evidence for the meaning of the external information. Repeat across random code assignments. |
| The correct correspondence matters. | Correctly assigned fixed external vectors versus the same vectors reassigned among labels, with the comparison models trained separately | A consistent advantage for the correct assignment supports a role for the correspondence. Check for leaked outcome text or study identifiers. |
| A few frequently measured peptides dominate. | Average a per-observation score once per row, then give each identity equal total weight | A change in ranking reveals dependence on measurement frequency. Give each similarity group equal weight as a further check. |
| Familiar sequences explain the gain. | Compare the gain across levels of similarity to the training set and inspect the near-copy rates | A gain concentrated among close neighbors provides weak evidence of generalization to unfamiliar sequences. |
| The metric rewards a shortcut. | Compare against a frequency-only or length-only summary on the same held-out cases | Similar performance leaves little evidence that richer information is needed for this particular metric. |

**Why the random control matters.** A one-hot label followed by a learned linear projection is equivalent to selecting an embedding row, up to a shared bias. More generally, a fixed matrix $E$ with $K$ independent rows followed by an unrestricted learned projection $W$ can express any compatible $K$-row lookup table $EW$. A model can therefore recognize four familiar categories even from arbitrary codes. The geometry can still influence optimization and regularization.

Globally renaming a trainable ID changes only the indexing. Reassigning **fixed external vectors** tests whether their geometry helps when associated with the correct labels. With four labels, there are only 24 permutations including the original and potentially fewer distinct assignments. Changing the mapping only at evaluation time asks a different question about sensitivity to unexpected inputs.

### Worked comparison against controls

Suppose the score is a percentage where higher is better. Each row describes a different hypothetical result on the same cases.

| Scenario | Learned ID | Fixed random | External | Gain over ID | Gain over random |
|---|---:|---:|---:|---:|---:|
| I | 65% | 66% | 74% | +9 pp | +8 pp |
| II | 65% | 73% | 74% | +9 pp | +1 pp |

The external score is identical in both scenarios. Scenario I warrants investigating the external information. In scenario II, an arbitrary code accounts for most of the observed gain. Check uncertainty before attributing either difference to the representation.

For a lower-is-better metric such as MMD, define improvement as **baseline minus alternative** so that positive always means improvement. For example, a drop from 0.080 to 0.065 is a gain of 0.015 MMD units.

### Architecture interaction

Does the **change** from the baseline to the alternative differ across architectures?

| Architecture | Baseline | Alternative | Gain |
|---|---:|---:|---:|
| A | 65% | 76% | +11 pp |
| B | 72% | 74% | +2 pp |

The difference in gains is $11-2=9$ pp. Estimate an interval for this difference directly. A statistically significant change in A and an inconclusive change in B alone cannot establish an interaction. [Gelman and Stern explain this distinction](https://sites.stat.columbia.edu/gelman/research/published/signif4.pdf).

Use the same output metric, comparison cases and evaluation budget for both architectures. Training losses such as autoregressive cross-entropy, VAE reconstruction loss and diffusion denoising loss have different meanings. Keep those curves as within-model diagnostics.

## Looking inside an embedding

Use these diagnostics to explain a specific observed difference. With very few organism labels, treat geometric summaries as descriptive evidence.

### Cosine similarity

$$
\cos(u,v)=\frac{u^\top v}{\lVert u\rVert_2\lVert v\rVert_2}.
$$

For nonzero vectors, a value near 1 means similar directions, 0 means orthogonal directions and −1 means opposite directions. If A and B have cosine 0.91 and A and C have cosine 0.15, A is more closely aligned with B. Compare the original and projected representations. A learned projection can change these relationships.

### Representational similarity analysis

[RSA](https://doi.org/10.3389/neuro.06.004.2008) compares the arrangement of the same categories in two spaces, even if their dimensions differ. Make a distance matrix for each representation in the same label order. Compare the entries above the diagonal using Spearman rank correlation.

For example, the three distances for pairs AB, AC and BC might be **0.4, 0.6, 0.9** in one representation and **4, 5, 8** in another. Their rankings agree perfectly, giving a correlation of 1. Their absolute distances differ.

Four labels give six pairs. Nine labels give 36 pairs. Those pairs share labels and are statistically dependent. If every off-diagonal distance is equal, as for distinct one-hot vectors under Euclidean distance, the correlation is undefined. Report this explicitly.

### Effective rank

For an embedding matrix with one row per label, subtract the mean row if the question concerns variation between labels. Let $\sigma_i$ be its positive singular values. The [Roy–Vetterli effective rank](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf) is

$$
p_i=\frac{\sigma_i}{\sum_j\sigma_j},
\qquad r_{\mathrm{eff}}=\exp\left(-\sum_i p_i\log p_i\right).
$$

Three equal nonzero singular values give effective rank 3. One nonzero value gives 1. If all rows are identical after centering, report zero between-label variation since the normalization is undefined. A centered matrix for four organisms has rank at most **three**, even with 768 columns. The predictive value of those dimensions requires a separate test.

### Probing

A probe asks whether another simple model can recover information from a representation. For example, a document embedding might allow a probe to recover author identity more easily than topic. That establishes decodability. Whether the original model relies on the information is a separate question.

Organism-level probes are especially fragile here. Repeating the same four vectors across thousands of peptide records still gives only four distinct organism inputs. A random row split can allow memorization of the entire lookup table. Treat probing as optional. See [Hewitt and Liang on probe controls](https://aclanthology.org/D19-1275/).

## Uncertainty and reproducibility

1. **Pair the comparisons.** Evaluate every representation on the same held-out groups and give models comparable sample budgets. Keep all observations for one identity together. For distributional scores, recompute the entire statistic on each resample.
2. **Separate sources of uncertainty.** Resample held-out similarity groups together across methods to estimate sensitivity to reference data. Repeat generated pools to measure sampling variability. Show training-seed variation separately. A group-based interval is conditional on the observed organisms.
3. **Show the individual runs.** Scores of 0.71, 0.73 and 0.72 have mean 0.720 and sample standard deviation 0.010. Scores of 0.74, 0.70 and 0.76 have mean 0.733 and sample standard deviation 0.031. The second mean is higher and much less stable. Three seeds give only a rough estimate.
4. **Define a meaningful change before viewing the test results.** For an illustrative tolerance of ±1 pp, a 95% interval of [−0.3, +0.7] pp lies within that tolerance. An interval of [−2, +10] pp leaves open both a loss and a substantial gain. A wide interval that crosses zero is inconclusive.
5. **Separate primary and exploratory results.** State the main metric and comparison in advance. Label additional comparisons as exploratory and account for multiple testing when making several formal claims.

### Reporting template

Use one row per architecture, representation, seed, split and evaluation stage. Preserve a per-organism breakdown and retain the counts behind each rate.

| Record | Include |
|---|---|
| Run identity | Architecture, representation source and dimension, fixed or trainable status, seed, split version, checkpoint |
| Evaluation inputs | Organism, reference count, raw and retained counts, number of independent groups, feature space, kernel and distance settings |
| General metrics | Validity, uniqueness, diversity, exact novelty, nearest-distance quantiles, near-copy rate, pooled MMD, coverage |
| Conditional metrics | Per-label discrepancy, macro average, sensitivity, supported retrospective metrics and baseline scores |
| Explanation | Change versus ID and random controls, reassignment result, interaction if applicable, paired intervals and seed variability |
| Cost | Training time, sampling time per fixed number of draws, peak memory, checker runtime per sample |

For the [course guide](Final%20Project%20Guide.pdf), see pages 7–8 for the timed checker, platform smoke test and W&B milestones, and pages 11–12 for the rubric. The checker benchmark covers at least 100 samples. Keep a nearest-neighbor audit table alongside the aggregate metrics.

**Example conclusion.** “The external representation gained nine percentage points over a learned ID and one point over matched random codes. The interval for the second comparison included zero. The results support a difference from the ID baseline, while the contribution of the external information remains uncertain.” This example assumes that the first comparison is itself reliably positive.
