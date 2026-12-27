# Which embedding worked better?

Imagine you have two trained generators and a folder of outputs from each. Model A uses one way to represent the organism. Model B uses another. You want to know **which model better reproduces the patterns associated with each recorded label, and what evidence explains the difference**.

The example below uses imaginary drawings so the answers can be checked by hand. All scores in this walkthrough are illustrative. For results from actual papers, open the [paper reading guide](evaluation-paper-guide.md). The [metrics reference](metrics.md) has formulas and additional examples.

**Start here** · [A worked comparison](#1-a-model-can-be-too-easy-to-recognize) · [The main metric](#2-how-to-compare-more-than-one-feature) · [General quality](#3-what-else-could-explain-a-win) · [Inside the model](#4-what-does-the-model-do-with-the-embedding) · [Architecture effects](#5-did-the-embedding-help-or-did-the-architecture-change) · [Decision](#6-how-to-report-a-winner-or-an-inconclusive-result)

## First decide which claim the two models can support

**Same generator architecture, different embeddings.** If the remaining choices are comparable, you can study the effect of switching representations for that architecture. If the new input also adds a much larger trainable network, the comparison includes that change.

**Different generator architectures and different embeddings.** You can compare the two complete systems. If B wins, the experiment alone cannot say how much came from its embedding. [Section 5](#5-did-the-embedding-help-or-did-the-architecture-change) shows the missing comparison.

**No measured outcomes for the new outputs.** The accessible question concerns resemblance to records and use of labels. A database can reflect which items researchers chose to study, which studies were published, and which organisms share observations. Matching those patterns does not establish biological activity or selectivity.

### The shortlist

| Decision | Measures I would show | How to read them |
|---|---|---|
| Which model better matches the label-specific records? | Per-label MMD² and its macro average | Lower is closer under a common evaluation rule. Show the individual labels behind the mean. |
| Is that agreement bought by repetition or lost variety? | Validity, uniqueness, exact training hits, nearest training distance and within-label coverage | Read the trade-offs beside the primary score. Greater distance alone is not a goal. |
| Is the label recognizable? | Confusion matrix, macro F1 and balanced accuracy | High scores can also arise from exaggerating differences. Compare with real examples. |
| Does the model react? | Paired change rate and mean edit distance, if genuine pairs exist | More change means more sensitivity. It says nothing about whether the change is appropriate. |
| Why might it react? | A matched ID comparison, a random-code comparison and a relevant representation diagnostic | Distinguish stable identity, information in a representation and evidence of its use. |
| Is the conclusion stable? | Paired difference, uncertainty interval and individual training runs | Interpret a gain in the context of the sources of variability the interval covers. |

The first two rows answer the main comparison. The remaining rows help explain or qualify it. Some require evidence that ordinary output files do not contain.

## 1. A model can be too easy to recognize

Two art studios produce circles and squares. Neither studio specializes exclusively in one shape. We have 100 previously unseen drawings from each studio. We also have 100 drawings under each studio label from each model.

| Source | Studio X | Studio Y | Combined |
|---|---|---|---|
| Real drawings | 80 circles, 20 squares | 20 circles, 80 squares | 50% circles |
| Model A | 80 circles, 20 squares | 20 circles, 80 squares | 50% circles |
| Model B | 100 circles, 0 squares | 0 circles, 100 squares | 50% circles |

### First question. Do the overall distributions agree?

Both models produce 100 circles and 100 squares. **They tie on the pooled distribution.** Combining the two labels has erased precisely the difference we care about.

### Second question. Can we guess the requested label from the drawing?

Imagine an evaluator that guesses X for every circle and Y for every square. On real drawings, it gets 80 circles from X and 80 squares from Y right. That gives 160 correct guesses out of 200, or **80%**.

It also scores 80% on A. It scores **100% on B**. If our only question is whether we can infer the requested label from the output, B wins.

### Third question. Which model captures what each studio really draws?

Compare the fraction of circles from each model with the real fraction for the **same** studio.

- For A, the two absolute errors are |80 − 80| and |20 − 20|. The mean error is **0 percentage points**.
- For B, the two absolute errors are |100 − 80| and |0 − 20|. The mean error is **20 percentage points**.

**A wins on conditional fidelity.** B lost all the unusual drawings from each studio. That loss made its labels easier to recover. The pooled distribution had hidden it completely.

### Fourth question. Does the label influence the output?

The gap between X and Y in the fraction of circles is 60 points for A and 100 for B. B responds more strongly on this feature. A reproduces the observed gap more accurately.

Now imagine a third model producing 20% circles for X and 80% for Y. Its absolute gap is 60 points, exactly the real gap, but the direction is reversed. Its average error per studio is 60 points. A large response cannot establish that a model uses the label appropriately.

This example adapts the distinction between pooled and conditional comparisons in [Benny et al., Evaluation Metrics for Conditional Image Generation](https://link.springer.com/article/10.1007/s11263-020-01424-w). The drawings and numbers are our own.

## 2. How to compare more than one feature

In the drawing example, circle frequency describes everything because the only other possibility is a square. A real object can vary in many ways. It is possible to match the average size and average color while putting the wrong colors on the wrong sizes.

### The main comparison I would report

For the stated question, I would use **per-label distribution discrepancy, averaged equally across labels**, as the primary measure of fidelity. Lower is better. A suitable general measure is maximum mean discrepancy (MMD). The equal-weight summary is called a macro average. This is a proposed interpretation of the research question, not a universal benchmark for biological quality.

Think about three collections of pairwise comparisons in **one common evaluation space**.

1. How similar are two examples drawn from the held-out reference?
2. How similar are two examples drawn from the model?
3. How similar is a model example to a reference example?

The similarity rule is called a **kernel**. With a standard kernel, the squared discrepancy combines those three averages as follows.

    MMD² = real–real similarity + model–model similarity
           − 2 × real–model similarity

The second term matters. A model that repeats a single typical output may have high similarity to many real examples. It will also have extremely high similarity to itself, which can expose the missing variation.

### Calculate MMD² on the drawings

Give identical shapes a similarity of 1 and different shapes 0. In Studio X, real drawings are 80% circles. Model B produces only circles. Treat the observed proportions as distributions and draw with replacement.

- Two real drawings match with probability 0.8² + 0.2² = **0.68**.
- Two drawings from B always match, giving **1.00**.
- One real drawing and one from B match when the real drawing is a circle, giving **0.80**.

The result is 0.68 + 1.00 − 2 × 0.80 = **0.08**. For A, all three terms are 0.68, giving **0**. Studio Y gives the same two scores. Pooling the studios would give 0 for both models.

One revealing display puts the requested label on the rows and the reference label on the columns. Each cell compares a generated collection to a real one. For the same drawing example, the full squared discrepancies are

| Requested studio | A vs real X | A vs real Y | B vs real X | B vs real Y |
|---|---:|---:|---:|---:|
| X | **0.00** | 0.72 | **0.08** | 1.28 |
| Y | 0.72 | **0.00** | 1.28 | **0.08** |

The bold cells compare matching labels. Both models are closer to the correct studio than to the other one. B has a bigger separation between correct and incorrect studios, yet worse agreement in the matching cells. This is why a large separation or a high correct-label rank makes a poor substitute for the actual matching distances.

The value 0.08 is a **squared discrepancy**, not an 8% error rate. In the drawing example, the percentage-point differences are easier to explain. In richer data, the kernel can compare many features jointly. See [Gretton et al.](https://jmlr.org/papers/v13/gretton12a.html) and the [estimator notes](metrics.md#maximum-mean-discrepancy).

### Why put the same weight on every label?

Imagine a separate experiment with the following errors. Smaller is better.

| Label | Reference records | A error | B error |
|---|---:|---:|---:|
| X | 900 | 0.01 | 0.03 |
| Y | 100 | 0.15 | 0.05 |
| Equal weight for each label | | **0.080** | **0.040** |
| Weight by record count | | **0.024** | **0.032** |

B wins when the question gives each label equal importance. A wins when the question gives each record equal importance. Neither average compares the two pooled distributions. This is why a per-label plot with reference counts is valuable even when the report needs one headline number.

### Three ways a score can mislead

**Different rulers.** Suppose A is judged in its own learned space and B in another. Even a change of scale can alter the distances. Hold the evaluation representation and its settings fixed across systems. A simple, interpretable feature check can reveal whether a ranking depends on the chosen evaluator.

**Small reference groups.** Two samples of real data from the same group usually differ. A real-versus-real comparison of comparable size gives useful context. For example, a discrepancy of 0.04 looks less surprising if real-versus-real discrepancies are often 0.03–0.05. This range is a reference for sampling noise, not a universal pass threshold.

**Sparse evidence.** A group with very few independent examples can have a noisy estimate even if a model produces thousands of outputs. Show the count and uncertainty for each label. Clearly distinguish an unavailable score from a measured zero.

## 3. What else could explain a win?

### Does the model repeat or copy examples?

Consider a toy task where valid outputs contain exactly four digits. The training set contains 1111 and 3333. The model returns 1111, 1112, 1112, 9999 and X.

1. **Validity** is 4/5. X breaks the format. If the output format guarantees validity, a perfect score may tell us very little about the learned model.
2. **Uniqueness** is 3/4 among the valid draws. One output appeared twice.
3. **Exact novelty** is also 3/4, for a different reason. Exactly one of the four valid draws was already in training.
4. **Nearest training distance** reveals that both copies of 1112 were only one edit from 1111. In total, three of the four valid draws are either exact matches or one edit away.
5. **Internal diversity** compares draws with one another. Under normalized edit distance the six pairs average 0.583. One distant example, 9999, accounts for most of that spread.

Count repeats when describing how often the generator does something. Deduplicating first changes the question to how many *distinct* objects have a property. For the full calculation see the [five-draw example](metrics.md#a-worked-example-with-five-draws).

### Does the model cover the variety seen in the reference?

Imagine a map of real drawings with three neighborhoods, landscapes, portraits and cartoons. All model drawings resemble realistic portraits.

- **Generative precision** can be high. Most model drawings fall inside some real neighborhood.
- **Generative recall** can be low. Many real drawings fall outside the neighborhoods formed by model drawings.
- **Coverage** can also be low. Many neighborhoods centered on real drawings contain no model example.

These are different from the precision and recall of a classifier guessing a label. The classifier counts decisions. The generative metrics count positions on a map. See [Kynkäänniemi et al.](https://proceedings.neurips.cc/paper/2019/hash/0234c510bc6d908b28c70ff313743079-Abstract.html) and [Naeem et al.](https://proceedings.mlr.press/v119/naeem20a.html).

Even ordinary diversity can be misleading when pooled. In the studio example B produces both shapes overall, yet within either studio B has zero shape diversity.

### Was the apparent gain present before selection?

If the report describes only selected outputs, it describes the generator and the selection process together. A pool with 10 retained items out of 1,000 has a different meaning from one with 950 out of 1,000. Keep the original count and distinguish raw from retained results. [M3CAD](papers/conditional/05-M3-CAD.pdf#page=5) illustrates why the distribution can change after selection.

## 4. What does the model do with the embedding?

There are three places to look. Imagine tracing a studio label from its original vector through a learned transformation and finally to a drawing. We can ask what information exists at the start, what survives internally and what changes at the end.

### A. Is the information available?

**Nearest-neighbor purity.** Suppose eight studios have at least one other studio from their city. For each, find the closest other studio in the original vector space. If six of the eight neighbors share the city, purity is 75%. The reference rate depends on how many studios come from each city. A studio with no same-city peer cannot possibly succeed, so the denominator matters.

**Representational similarity analysis (RSA).** Imagine that two spaces have different widths. In the first, distances for the three pairs XY, XZ and YZ are 2, 6 and 8. In the second they are 1, 3 and 4. The ordering is identical. A rank correlation of 1 captures that agreement, even if the coordinates mean different things. RSA can compare the relationships before and after a transformation. Three pairs here just illustrate the arithmetic.

**A probe.** A separate simple classifier tries to read city from a vector. If it works on unfamiliar studios, city information appears recoverable. If the same few studio IDs recur in both training and testing, the probe can memorize their cities. Thousands of rows for four studios still give just four distinct studio vectors.

Sources include [PathoMIC, Figure 5](papers/organism-studies/07-PathoMIC.pdf#page=12), [Kriegeskorte et al. on RSA](https://www.frontiersin.org/journals/systems-neuroscience/articles/10.3389/neuro.06.004.2008/full) and [Hewitt and Liang on probing controls](https://aclanthology.org/D19-1275/).

### B. What survived inside the model?

Compare the same set of objects at two stages. A score like neighbor purity could fall from 90% to 65% after a learned projection, while the final task improves. One plausible explanation is that the projection retains other useful distinctions. Lower purity by itself cannot identify which information replaced it.

**Centered kernel alignment (CKA)** compares how two layers arrange the same examples. Think of each layer as producing a table of which drawings resemble which others. CKA compares centered versions of those tables. With linear CKA, rotating all the coordinates leaves the score unchanged. The layers can agree geometrically even if no individual coordinate lines up. Use this as an optional descriptive analysis. Few distinct examples make strong claims fragile. See [Kornblith et al.](https://proceedings.mlr.press/v97/kornblith19a.html).

Raw attention weights, a colorful two-dimensional plot and a high probe score all leave open whether the final output actually depends on the displayed information.

### C. What changed at the output?

In a genuinely paired comparison the other sources of randomness correspond. Suppose the changes in four paired strings require 0, 0, 1 and 7 edits.

- **Change rate** is 2/4 = 50%.
- **Mean edit distance** across all four pairs is 8/4 = 2.
- **Mean among changed pairs** is 8/2 = 4. That different denominator doubles the reported magnitude.

These measurements require a well-defined pairing. Pairing independent samples by row number confounds ordinary sampling variation with a label effect. A seed number shared by different architectures does not guarantee equivalent random inputs. If only unpaired output collections exist, their distributional gaps can be described and compared with ordinary within-label variation. The historical paired change rate cannot be reconstructed from those collections.

### D. Did the meaning of the embedding matter?

Changing an input to a trained model examines its sensitivity. Training a separate comparison model asks what it could learn without the original information. These questions often get conflated.

Consider these fictional scores on a common 0–100 scale where higher is better.

| Studio representation | Study I | Study II |
|---|---:|---:|
| Learned ID | 65 | 65 |
| Stable random code for each studio | 66 | 73 |
| Real description | 74 | 74 |

The description improves on the learned ID by 9 points in both studies. In Study II it improves on an arbitrary stable code by just one point. That weakens the case that the **meaning of the words** explains the gain. Training variability could easily matter for that last point.

Three distinct controls illustrate the difference.

- **A fixed random code** still identifies a studio consistently. It tests whether arbitrary identities can carry a similar signal.
- **A consistent reassignment** of entire descriptions gives X the same wrong description every time. Unique identifiers survive, but the intended description-to-studio mapping breaks.
- **An observation-level shuffle** can give X different descriptions on different rows. It also disrupts consistent identification.

Real examples of these distinctions appear in the [paper reading guide](evaluation-paper-guide.md#three-ways-to-break-a-connection).

## 5. Did the embedding help or did the architecture change?

Suppose only the diagonal of the following table was available. Architecture 1 with A scores 0.12 and architecture 2 with B scores 0.08. Lower is better. We can say the second system scored better. Now uncover the other two cells.

| Architecture | Embedding A | Embedding B | Improvement from A to B |
|---|---:|---:|---:|
| 1 | 0.12 | 0.06 | +0.06 |
| 2 | 0.09 | 0.08 | +0.01 |

Within architecture 1, switching to B reduces the error by 0.06. Within architecture 2, it reduces the error by 0.01. The **difference in gains** is 0.05. This is the interaction between architecture and embedding. The complete comparison also reveals that the lowest score actually belongs to architecture 1 with B.

Use a common outcome measure for this comparison. A diffusion denoising loss and an autoregressive cross-entropy have different scales and meanings. Smaller numbers across those two training curves cannot identify a winner. A significant result in one row and an inconclusive result in the other also cannot establish an interaction. The uncertainty belongs on the 0.05 difference itself. [Gelman and Stern](https://sites.stat.columbia.edu/gelman/research/published/signif4.pdf) explain the issue.

## 6. How to report a winner or an inconclusive result

### What can be answered with the evidence already available?

| Evidence on hand | What it can establish |
|---|---|
| Raw outputs with requested labels | Validity, duplication and within-label diversity. |
| Training identities as well | Exact overlap and distance to training examples. |
| A shared held-out reference with labels | Overall and per-label fidelity and coverage. |
| Matched counterfactual outputs | Change rate and size of the response under the stated pairing. |
| Saved input vectors or activations | Geometry, purity, similarity across layers and probe results. |
| Additional comparison runs | Whether alternative explanations such as stable ID or architecture account for a gain. |

### What would make a conclusion credible?

1. **State the primary question before reading test scores.** In this walkthrough it is fidelity to the held-out distribution for the typical label. A classifier score answers a different question. Declare which changes would be practically meaningful.
2. **Compare like with like.** Preserve the same evaluation cases, sample counts, identity rules, evaluator, and treatment of invalid outputs. Distinguish genuinely unfamiliar labels from new examples of familiar labels. Show performance on real reference examples for any evaluator that guesses a label.
3. **Keep the uncertainties separate.** Differences between independent training runs, repeated drawing from one checkpoint and limited reference data have different meanings. Five samples from the same model do not count as five trained models.
4. **Evaluate the difference directly.** For a lower-is-better score, use A minus B so a positive difference favors B. When estimating uncertainty from held-out data, resample the same independent groups for both systems and recompute the metric. Keep duplicates and related observations together. Sampling variation in the generated pools requires its own accounting. A reference-only interval is conditional on the observed outputs. [Koehn](https://aclanthology.org/W04-3250/) illustrates paired resampling for generator evaluation.
5. **Show the limitations.** One run per model supports a comparison of those checkpoints. A broad interval crossing zero leaves plausible gains and losses. Evidence of practical equivalence requires a narrow interval inside a prespecified tolerance.

### Example wording for a report

> B reduced the mean per-label discrepancy by 0.030. The paired 95% interval for the reduction was 0.008 to 0.052 across held-out groups. Coverage fell from 78% to 61%, and the gain was concentrated in two labels. For these checkpoints, B matched the measured distribution more closely on average while covering less of its range. We cannot attribute the difference to semantic information without a matched identity comparison.

Those numbers are invented. If the interval instead ran from −0.040 to +0.100, the very same point estimate would leave the direction uncertain.

**A compact presentation** can use a per-label A-versus-B plot with uncertainty, a second panel for copying and coverage, and one diagnostic that addresses a specific explanation. Keep individual runs, denominators and additional measures in the appendix. The [course guide, pp. 7–8](Final%20Project%20Guide.pdf#page=7) separately asks for validity, memorization, runtime and tracking evidence.

[Study the papers figure by figure](evaluation-paper-guide.md) · [Open the mathematical reference](metrics.md)
