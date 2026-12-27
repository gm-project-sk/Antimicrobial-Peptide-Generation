# Reading evaluation figures in AMP papers

**What did the authors actually score?** Follow one example through the evaluation first. Sometimes the plotted point represents a generated sequence. In other papers it represents a pre-existing observation, an organism vector or an entire trained model. The claim changes with the object being scored.

[Start with the A/B walkthrough](evaluation-walkthrough.md) · [Metric formulas](metrics.md) · [Organism representations](representations/organism-representations.md)

## Choose a question

1. [What can be recovered from a representation?](#1-what-can-be-recovered-from-a-representation) — KPPepGen and PathoMIC.
2. [How does an input affect the output?](#2-how-does-an-input-affect-the-output) — AMPHORA, AMPGAN v2 and OmegAMP.
3. [What counts as a new or diverse output?](#3-what-counts-as-a-new-or-diverse-output) — BioAMPify, OmegAMP, M3CAD, ApexOracle and a PLOS comparison.
4. [How well do entire collections agree?](#4-how-well-do-entire-collections-agree) — seqme, conditional evaluation, neighborhood metrics and transfer tests.
5. [When should we doubt the evaluator?](#5-when-should-we-doubt-the-evaluator) — predictor bias, leakage, non-independent observations and uncertainty.

PDF page numbers point to the copies in this repository. Numbers explicitly attributed to a figure or table are published or preprint results. The small examples with shapes, studios and digits are illustrations. This is a curated reading guide, not an exhaustive review.

## 1. What can be recovered from a representation?

### KPPepGen — how do you read a top-1 score?

Open [Figure 3c on page 6](papers/conditional/01-KPPepGen.pdf#page=6). The horizontal axis divides the results into all 56 target labels, the ten most represented and the ten least represented. The vertical axis is the percentage of cases in which the assigned label ranked first. Bar colors distinguish three representations of the label.

Imagine a library with three shelves. A book receives similarity scores of 0.40, 0.85 and 0.60 against the three shelf vectors. The second shelf wins. If the recorded shelf was the second one, this query earns 1 point. Otherwise it earns 0. The average over queries is **top-1 accuracy**.

The [KPPepGen paper](https://doi.org/10.1002/advs.202507457) compares a mean of training-example embeddings, a description embedding and a graph-derived prompt. It ranks prompts by cosine similarity to a peptide embedding. The most useful feature of the plot is that it separates frequent and rare labels, which could behave very differently in the overall average.

**Limit of the figure.** The main text does not clearly identify the split of all query examples, how multiple valid associations are counted or whether the candidate set changes in the subgroup bars. Read it as a retrieval comparison. It does not establish the percentage of novel generated outputs with a measured effect. A peptide can have multiple known associations, and an unrecorded association may simply be untested.

### KPPepGen — how separated are the groups?

In [Figure 3d and the discussion on page 7](papers/conditional/01-KPPepGen.pdf#page=7), the dots represent **peptide embeddings** for the ten least represented labels. Each color is a label. The two plotting axes come from t-SNE and have no physical units.

The **silhouette coefficient** compares two distances for each item. Suppose an item sits 2 units from the other members of its own group on average. Its nearest competing group has an average distance of 5. Its silhouette is (5 − 2) / 5 = **0.6**. An item closer on average to another group gets a negative score. The overall score averages items.

The figure reports a change from **−0.154 to 0.235**. This supports stronger separation of the labeled groups in the reported analysis. The main text does not make clear whether the coefficient was computed before or after the two-dimensional projection. That distinction matters because a plot can change the distances. See [Rousseeuw's original definition](https://doi.org/10.1016/0377-0427%2887%2990125-7).

### PathoMIC — do nearby species belong to the same genus?

In [Figure 5, pp. 11–12](papers/organism-studies/07-PathoMIC.pdf#page=11), the dots now represent **organism labels**. The paper draws 366 labels. For the numerical score it considers the 282 that have another member of the same genus in the set.

Find a label's closest other vector. If it shares the genus, score 1. Otherwise score 0. Across the 282 eligible names, the original text representation gets 260 right, so its **one-neighbor genus purity** is 260 / 282 = 92.20%. The authors measure proximity by cosine distance in the original normalized spaces. They do not count neighbors on the t-SNE plot.

Read [Table 2](papers/organism-studies/07-PathoMIC.pdf#page=8) next to the figure.

| Organism representation | Same-genus neighbor | Few-shot MSE ↓ | Zero-shot MSE ↓ |
|---|---:|---:|---:|
| Frozen text before adaptation | 92.20% | — | — |
| SP, adapted text | 79.79% | **0.1528** | 0.4442 |
| GNN, text and taxonomy | **99.65%** | 0.1675 | **0.4118** |
| GNN-RI, fixed random inputs and taxonomy | 97.87% | 0.1677 | 0.4249 |

The dashes mean that the frozen input alone has no separate prediction row here. **The best genus score and the best few-shot prediction score occur in different rows.** Also notice how the prediction ranking changes when target labels lack training observations.

The [PathoMIC preprint](https://arxiv.org/abs/2608.26228) predicts existing measurements on a logarithmic scale. MSE averages squared prediction errors. Spearman correlation compares rankings. Kendall's tau measures agreement in the ordering of pairs. If a predictor adds the same offset to every answer, the order can be perfect while the numerical predictions are wrong. These metrics require outcomes with known values. There is no such ground truth for an arbitrary newly generated object.

## 2. How does an input affect the output?

### AMPHORA — three different tests in one figure

Keep [Figure 2 on p. 10](papers/conditional/04-AMPHORA.pdf#page=10) open. The explanations below use [the results on pp. 4–5](papers/conditional/04-AMPHORA.pdf#page=4) and [the evaluation definitions on pp. 16–17](papers/conditional/04-AMPHORA.pdf#page=16) in the July 2026 preprint.

**Panels a–b ask about the overall generator.** Panel a rescales each metric and aligns the directions so darker is better. A shade of 0.8 is not 80% accuracy. Panel b places embedding distribution distance on the horizontal axis, an external predictor's positive fraction on the vertical axis and neighborhood precision in the marker size. The three encodings describe different qualities.

**Panels c–e ask whether a broad target class can be recovered.** A nearest-neighbor evaluator assigns generated outputs to four classes, antibacterial, antifungal, antiviral and antiparasitic. It compares peptide representations with a labeled reference. This is much coarser than identifying a particular species.

To read the scores, suppose the evaluator receives 10 drawings requested from Studio X. It labels 8 of them X. It also calls 4 drawings from elsewhere X.

- **Recall for X** is 8/10 = 80%. Of the requests for X, how many came back as X?
- **Precision for X** is 8/12 = 66.7%. Of all the drawings called X by the evaluator, how many had actually requested X?
- **F1 for X** is the harmonic mean of precision and recall, here 16/22 = 72.7%. False positives and missed requests both reduce it.
- **Macro F1** averages the F1 values of the classes equally. **Balanced accuracy** averages class recalls equally. Panel d shows those individual recalls.

In panel c, the reported macro F1 values are **0.335** for broad class alone, **0.373** with genome, **0.379** with text and **0.391** with both. The full-versus-class difference is **0.056**. Global shuffling gives **0.270**, a drop of **0.121** from full. The within-class shuffle is described as closer to the matched setting. The main text does not give its exact value. The sparse parasite class remains in both averages even though its recall cell is suppressed in panel d.

**Panel f asks whether changing an input changes a paired output.** The left axis counts the fraction of paired sequences that differ. Diamonds refer to the right axis, the mean number of edits. Read the bars from left to right.

| Input changed | What the label means | Changed pairs |
|---|---|---:|
| Genome only | Genome varies, text is absent | 36/130 = 27.7% |
| Full, genome changed | Genome varies, text stays present and fixed | 26/130 = 20.0% |
| Text only | Text varies, genome is absent | 113/130 = 86.9% |
| Full, text changed | Text varies, genome stays present and fixed | 115/130 = 88.5% |

The broad class is still present. The 130 pairs come from 26 condition pairs and five sampling seeds. The paper's [uncertainty discussion on p. 19](papers/conditional/04-AMPHORA.pdf#page=19) explicitly distinguishes this from training several independent models.

**A useful disagreement.** Text swaps changed sequences far more often than genome swaps. Yet the two single-source macro F1 values differed by only 0.006. This is a concrete reason to report sensitivity separately from accuracy. The small numerical F1 difference alone cannot establish which source is more beneficial.

**Panels g–i ask where the model responds internally.** Panel g compares influence shares in the sequence and structure streams. Panels h and i trace the reported influence over forward flow time. Sampling runs right to left on these axes. The paper describes distinct patterns for the two streams. The main paper does not fully specify the influence estimator, so these plots are model-specific evidence. They do not define a generally comparable measure across architectures.

### AMPHORA — the species-level figure is Figure 3a

Open [Figure 3a on p. 11](papers/conditional/04-AMPHORA.pdf#page=11). Each row corresponds to a species. The horizontal axis is a ratio. The dashed reference line is **1**, meaning equal matched and average alternative assignment probabilities.

Imagine an evaluator gives a collection a mean probability of 0.12 for its requested label and an average of 0.10 for other labels.

- **Diagonal enrichment** subtracts the two probabilities. Here it is 0.02, or two percentage points.
- **Specificity ratio**, in the paper's terminology, divides them. Here it is 1.2, or 20% higher relative to the comparison value.

The distinction matters. An increase from 0.01 to 0.012 also has ratio 1.2 and an absolute difference of only 0.002. A tiny denominator can inflate a ratio.

The paper reports a mean ratio of **1.075** and mean difference of **0.00613** across 12 species. They are separate averages. The latter is 0.613 percentage points. The readout uses an internal representation and reference records from the combined training and validation collections, with repeated references for some species. It measures association with those reference sets. It cannot establish generalization to a previously unseen species or a measured biological effect. In particular, 1.075 is not a 7.5% increase in measured activity.

### Three ways to break a connection

It is easy to read every shuffle as the same experiment. Here is what changes in three actual comparisons.

| Comparison | Information disturbed | Information that survives |
|---|---|---|
| [PathoMIC Shuffle, p. 5](papers/organism-studies/07-PathoMIC.pdf#page=5) | Assignment of descriptions to training observations | Description frequencies and correct evaluation labels |
| [PathoMIC GNN-RI, p. 5](papers/organism-studies/07-PathoMIC.pdf#page=5) | Textual meaning of initial features | Stable random identifiers, real taxonomy and learned graph layers |
| [AMPHORA, p. 17](papers/conditional/04-AMPHORA.pdf#page=17) | Assignment of context during evaluation | The trained checkpoint. The within-class variant also keeps broad group membership aligned |

One asks whether consistent labels mattered during learning, one asks whether initial text semantics helped a graph model, and one asks how a trained model responds to disrupted inputs. These are experimental comparisons. The metric is the score measured under each comparison.

### AMPGAN v2 — correct length can coexist with collapsed content

The [AMPGAN v2 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC8281497/) describes two different failures in its training-stability analysis. Some runs followed the requested length but produced almost no variation in symbols. Others produced more varied symbols while ignoring the length request. See the [local article](papers/02-AMPGAN-v2.txt) for the discussion around Figure S3.

The authors tracked agreement between requested and observed length using an R² score, and also inspected **character entropy**. For example, 1111 and 1212 have the same length. The first has zero bits of character entropy, while the second has one bit because its two symbols occur equally often. A shuffled 1122 has the same entropy as 1212. Entropy alone ignores the order.

The paper reports only three successful trials in 30 attempts under its criteria. This is a useful warning about reporting only the best checkpoint. The stability of training can be a result in its own right.

### OmegAMP — if the condition is a number, how far off is the answer?

[OmegAMP Figure 2b](papers/conditional/02-OmegAMP.pdf#page=9) and [Table 4](papers/conditional/02-OmegAMP.pdf#page=8) study numerical property control. **Mean absolute error** gives the average size of the misses, in the units of the quantity being measured. If requested sizes are 2, 5 and 8 and realized sizes are 3, 5 and 6, the absolute errors are 1, 0 and 2. MAE is 1. Table 4 expresses its errors in standard deviation units.

This metric makes sense for a numeric request. It would be meaningless to subtract two arbitrary species ID numbers. [Table 12 on p. 26](papers/conditional/02-OmegAMP.pdf#page=26) also reports MAE, but it asks how well properties can be predicted from peptide representations. One tests control over outputs, the other tests how much can be read from a representation.

## 3. What counts as a new or diverse output?

### Three definitions hiding behind the word novelty

Imagine training contains 1111. A second reference archive contains 1111 and 1112. A generator outputs 1112 and 9999.

1. Compared with the training list, **both** items are exact-new. The rate is 100%.
2. Compared with the second archive, **one** is exact-new. The rate is 50%.
3. Compared with training by nearest normalized edit distance, the scores are 1/4 and 4/4. Their average is **0.625**. It measures the degree of difference, not a fraction of new items.

The reference collection and the definition of similarity can both change the answer.

- [OmegAMP Table 2 and Appendix H](papers/conditional/02-OmegAMP.pdf#page=24) define novelty by absence from their experimentally validated AMP collection. Uniqueness concerns repetitions inside the generated collection. Diversity uses sequence alignment. [Public paper](https://arxiv.org/pdf/2504.17247#page=24).
- [BioAMPify, pp. 13–15](papers/conditional/03-BioAMPify.pdf#page=14) discusses novelty relative to training, high-identity matches, repeats and minimum edit distance. Its mean distance of 22.9 among generated examples and mean minimum distance of 13.0 to real examples answer different questions. A common length scale matters for raw edit counts.
- A [PLOS Computational Biology study](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1014771) uses normalized edit distance to the closest training example as a continuous novelty score. It defines similarity as one minus this distance. Reporting both as separate positive findings would double count one observation.

### BioAMPify — can an implementation detail dominate validity?

Read [the discussion on p. 19](papers/conditional/03-BioAMPify.pdf#page=19). The authors attribute the high invalidity of one baseline to lowercase characters being judged outside the uppercase vocabulary. This is a real output-format failure under that checker. It is weak evidence for a broad claim about the architecture family.

The same paper reports validation **perplexity** and **BLEU**. Perplexity describes the probability given to observed tokens under a model. BLEU measures overlap of short token patterns with references and includes a brevity penalty. BLEU can be calculated on text samples without a likelihood model, but an open-ended task may have many equally reasonable outputs with little pattern overlap. Neither score identifies which target label is represented.

### M3CAD — can every output be new while the collection is repetitive?

[M3CAD, p. 5](papers/conditional/05-M3-CAD.pdf#page=5) discusses within-collection similarity, similarity to training and length distributions before and after selection. The authors describe a setting with low maximum similarity to training yet high similarity among generated examples.

Imagine a model invents one drawing unlike any training drawing and returns 100 subtle variations of it. It can score highly for novelty against training and poorly for diversity within the collection. Both assessments are correct.

### ApexOracle — what if similarity is calculated on a different object?

[ApexOracle Figure 3c–d](papers/graph-study/ApexOracle.pdf#page=7) reports maximum molecular fingerprint similarity to reference compounds, grouped by token length. The [public figure](https://arxiv.org/pdf/2507.07862#page=7) uses Tanimoto similarity. For binary feature sets this is the number of shared features divided by the number present in either set. If three of five distinct features are shared, similarity is 0.60.

The maximum is the similarity to the closest reference. Token edits compare spellings. Fingerprints compare features of molecular representations. A score in one space does not convert directly into the other. Making the reference collection larger also gives an example more opportunities to find a close match.

## 4. How well do entire collections agree?

### seqme — what space is the comparison made in?

The [seqme paper](https://arxiv.org/abs/2511.04239) and its [metric catalog](https://seqme.readthedocs.io/en/stable/api/metrics_index.html) distinguish comparisons of raw strings, vector representations and derived properties. These three views can disagree.

- **Strings.** Two outputs may have very different spelling. Edit distance detects it.
- **Derived properties.** The same outputs can have identical lengths. A length histogram will miss the difference.
- **Embeddings.** A learned encoder may group them together or keep them apart. Every conclusion inherits the strengths and blind spots of that encoder.

For an interpretable single feature, **Wasserstein-1 distance** describes how far values would have to move on average to align two distributions. In one dimension, compare sorted lists of the same size. Moving [2, 4, 9] to [3, 4, 11] costs (1 + 0 + 2) / 3 = 1 unit. **Jensen–Shannon divergence** compares probability histograms. With base-2 logs, equal histograms give 0 and completely disjoint histograms give 1. The choice of bins can hide differences.

### Fréchet distance, MMD and precision–recall

[AMPHORA Figure 2 and methods](papers/conditional/04-AMPHORA.pdf#page=16) report several collection-level metrics. They are useful for different failure modes.

**Fréchet distance in embedding space**, called FPD in that paper, compares the centers and covariance patterns of two clouds of vectors. A lower distance means closer agreement in those summaries. Equal means and covariances can describe very different shapes. For example, equal mass at −1 and +1 has mean 0 and variance 1. A second distribution putting half its mass at zero and a quarter each at ±√2 has those very same moments. The two distributions have no common support. See also the [finite-sample warning for Fréchet scores](https://openaccess.thecvf.com/content_CVPR_2020/papers/Chong_Effectively_Unbiased_FID_and_Inception_Score_and_Where_to_Find_CVPR_2020_paper.pdf).

**MMD** can see differences beyond means and covariances with a suitable kernel. The price is dependence on a similarity rule and its scale. [Work through the drawing example](evaluation-walkthrough.md#2-how-to-compare-more-than-one-feature) before interpreting a reported number.

**Generative precision, recall, density and coverage (PRDC)** separate how typical the generated examples look from how much variety they represent. Imagine each real example has its own neighborhood. Precision asks whether a generated point lands in any real neighborhood. Density counts how many real neighborhoods contain that point, relative to the neighborhood size parameter. Density can exceed one. Coverage asks how many real neighborhoods received a generated point. Recall reverses which sample defines the neighborhoods. [Kynkäänniemi et al.](https://proceedings.neurips.cc/paper/2019/hash/0234c510bc6d908b28c70ff313743079-Abstract.html) and [Naeem et al.](https://proceedings.mlr.press/v119/naeem20a.html) explain the distinction.

**Vendi score** is an optional alternative summary of diversity. Suppose ten different filenames all refer to the same drawing. A similarity measure that recognizes this gives an effective diversity of 1. Ten mutually dissimilar drawings with an identity similarity matrix give 10. In between, it gives an effective count. It says nothing about which labels the drawings match. [Friedman and Dieng](https://arxiv.org/abs/2210.02410).

### Two useful ideas from conditional image generation

**Within-label and between-label comparisons.** [Benny et al.](https://link.springer.com/article/10.1007/s11263-020-01424-w) distinguish the distribution inside each group from the arrangement of group averages. A caricature may separate the group centers clearly while losing most of the variation inside each group. The studio example is deliberately built around this possibility.

**Which direction does a classifier transfer?** In the [Classification Accuracy Score paper](https://proceedings.neurips.cc/paper/2019/hash/fcf55a303b71b84d326fb1d06e332a26-Abstract.html), a classifier learns from synthetic images and is evaluated on real images. That reverses the familiar practice of using a real-data classifier to read generated examples. Synthetic drawings could be easy to label because every drawing has the same shortcut. When the shortcut disappears in real drawings, the classifier can fail. This is an optional transfer question, distinct from direct distribution matching.

## 5. When should we doubt the evaluator?

**The judge may have learned the wrong distinction.** In [OmegAMP Table 2](papers/conditional/02-OmegAMP.pdf#page=7), different classifiers give different positive fractions for the same collection. [Generative models for antimicrobial peptide design](https://link.springer.com/article/10.1186/s13040-026-00558-w) reports model-specific predictor preferences. [Sidorczuk et al.](https://pubmed.ncbi.nlm.nih.gov/35988923/) show how negative-example selection affects classifier benchmarks. Agreement with a predictor is evidence about that predictor. It is not a new experimental observation.

**The test can contain familiar material.** [QMAP](https://www.nature.com/articles/s41598-026-56004-8) investigates similarity leakage in prediction benchmarks. [DataSAIL](https://www.nature.com/articles/s41467-025-58606-8) studies information leakage in data splitting. A held-out row can contain an object already observed under a different label. A frozen external representation may also have been exposed to evaluation information before the current study.

**Many rows can describe very few independent objects.** Four labels give only six distinct label pairs. Those pairs share endpoints. Thousands of outputs from four fixed condition vectors cannot establish how the method behaves across hundreds of new labels. The [local taxonomy audit](organism_comparison/graph-feasibility.md) found no same-genus pair in the original group of four and just one such pair in the original nine. A within-panel nearest-genus score would be undefined in the first case and concern only two eligible labels in the second.

**A statistical difference may be too small to matter.** Show the magnitude and uncertainty of the difference, counts of independent observations, and what variation the interval includes. A gain estimated on one checkpoint can describe that checkpoint even when evidence about training variability is absent.

## Five questions for every new paper

1. What is one observation in this figure, and what is the denominator?
2. Does the comparison use training examples, held-out examples, an external archive or predictions?
3. Does the metric describe an individual object, a distribution, a label, or the relationship between two representations?
4. Could a model score well by copying, exaggerating group differences, or exploiting the evaluator?
5. What is the strongest conclusion the evidence supports, and what remains unmeasured?

[Return to the worked comparison](evaluation-walkthrough.md) · [Open definitions and formulas](metrics.md)
