[All lessons](../metrics.md)

# What does the difference between two models tell us?

Suppose we have two generators of studio drawings. A and B differ in the way they represent the studio. Our main score is an error, measured on a scale of 0 to 1. Smaller means a better fit to the real collection. Every number here is fictional.

A score describes one model. A **contrast** is a calculation on scores from two or more conditions that answers a specific question. An ablation, where a component is removed from a comparison, is a study design. We still need a score to quantify what happened.

## Paired improvement

**By how much does B improve on A when judged on the same cases?** A signed gain keeps the direction. For an error bounded between 0 and 1, the gain lies between $-1$ and $1$. Positive values favor B under the convention below.

**Why pair the results?** The second studio might be much harder to model than the first. If A was only tested on the first studio and B only on the second, the difference would combine model performance with task difficulty.

### Step by step

1. Write the errors for each studio in the same row. Call them $A_i$ and $B_i$ for studio $i$.
2. Subtract B's error from A's error to keep improvements positive. For a higher-is-better score such as accuracy, reverse the subtraction.
3. Average the row differences over $K$ studios if each studio matters equally.

| Studio | A error | B error | Reduction in error |
|---|---:|---:|---:|
| X | 0.08 | 0.04 | +0.04 |
| Y | 0.24 | 0.18 | +0.06 |
| Z | 0.07 | 0.08 | −0.01 |

$$
\bar g=\frac1K\sum_{i=1}^{K}(A_i-B_i)
=\frac{0.04+0.06-0.01}{3}=0.03.
$$

**Interpretation.** The average reduction is 0.03 error units. If the inputs were fractions of wrong classifications, that would be 3 percentage points. If they were MMD², the units would be squared discrepancy. Do not convert arbitrary distances to percentages.

**Where it can mislead.** B lost on Z. Replacing the rows with their average hides that loss. A sample-weighted score can even reverse the winner. See the [900 versus 100 records example](../evaluation-walkthrough.md#why-put-the-same-weight-on-every-label).

## Gain over a control

**Could an arbitrary code explain the same gain?** If a description contains the studio name, it can act as a convenient identifier. A gain over a weak baseline alone cannot establish that the other words mattered.

### Step by step

1. Suppose a label-recovery score is 65% for a simple studio ID, 73% for a fixed arbitrary vector per studio and 74% for the real description. Higher means the evaluator could identify more labels.
2. Compute the difference relative to the ID. It is $74-65=9$ percentage points.
3. Change the comparison to the arbitrary vector. The difference is only $74-73=1$ percentage point.

$$
g_{\text{ID}}=S_{\text{description}}-S_{\text{ID}},
\qquad
g_{\text{random}}=S_{\text{description}}-S_{\text{random}}.
$$

Each difference is between −100 and 100 percentage points on this scale. A larger positive difference means a larger advantage over the named comparison.

**What can we conclude?** The real description had the highest point estimate. The arbitrary vector also worked well. The remaining one-point difference might be small relative to variation between runs. Furthermore, [high label recovery can coexist with poor fidelity](../evaluation-walkthrough.md#1-a-model-can-be-too-easy-to-recognize).

**Why the word “shuffle” can be confusing.** Consistently giving X the description of Y keeps a stable identifier for X. Randomly redistributing descriptions across individual rows can break even that identity. Changing an input at evaluation time leaves the trained model fixed. Learning on altered records concerns a different model. The [paper guide](../evaluation-paper-guide.md#three-ways-to-break-a-connection) compares examples of these controls.

## Architecture interaction

**Does the gain from changing the embedding depend on the architecture?** The interaction on an additive scale is the difference between the two gains. With both starting scores on a 0 to 1 scale it lies between $-2$ and $2$. The sign tells us which architecture gained more.

**What can go wrong with two scores?** Suppose architecture 1 with A has error 0.12, and architecture 2 with B has error 0.08. Those two measurements compare whole systems. They leave the separate contributions of architecture and embedding unknown.

### Step by step

1. Read each row across the same architecture. Use the same output metric for all four measurements.
2. Calculate the reduction in error on each row.
3. Subtract the second reduction from the first.

| Architecture | A error | B error | Gain |
|---|---:|---:|---:|
| 1 | 0.12 | 0.06 | +0.06 |
| 2 | 0.09 | 0.08 | +0.01 |

$$
I=(A_1-B_1)-(A_2-B_2)
=(0.12-0.06)-(0.09-0.08)=0.05.
$$

**Interpretation.** In this example, architecture 1 gained 0.05 more than architecture 2 when A was replaced with B. An interaction of zero is compatible with a large improvement in both architectures. This comparison needs all four cells. Different internal training objectives can have unrelated units, so comparing raw training losses across models would not answer the question.

**How certain is the difference?** The interval should concern $I$ itself. A convincing effect on one row and a noisy result on another do not prove the two effects differ. [Gelman and Stern](https://sites.stat.columbia.edu/gelman/research/published/signif4.pdf) explain why.

## Variation across training runs

**Is the result typical or did one run stand out?** Sample standard deviation measures how far run scores spread around their mean. It is nonnegative, expressed in score units, and smaller means more consistency. Consistency by itself says nothing about quality.

### Step by step

1. Imagine three independent training runs of the same system gave scores 0.71, 0.73 and 0.72. Their mean $\bar s$ is 0.72.
2. Subtract the mean from each score and square the differences. The results are 0.0001, 0.0001 and 0.
3. For $R=3$ runs divide the sum by $R-1=2$, then take the square root.

$$
s_{\mathrm{runs}}=\sqrt{\frac{\sum_{r=1}^R(s_r-\bar s)^2}{R-1}}
=\sqrt{\frac{0.0002}{2}}=0.01.
$$

**What can go wrong?** Three independent runs give a rough estimate. Three sets of samples drawn from a single checkpoint tell us about sampling variability under that checkpoint. They cannot establish training stability. With one trained checkpoint, the sample standard deviation across training runs is undefined.

## Paired confidence intervals

**How sensitive is the estimated gain to the evaluation cases?** An interval reports uncertainty in the estimated difference. A narrow interval means the estimate is more precise under the assumptions. An interval entirely above zero favors B under our positive-gain convention. Whether the change matters is a separate judgment.

### How paired resampling works

1. Imagine four independent fictional collections with gains $0.01,0.03,0.05,0.03$. The observed average is 0.03.
2. Draw four collection indices with replacement. The list $(1,1,3,4)$ gives an average of $(0.01+0.01+0.05+0.03)/4=0.025$. The same indices have to apply to both models or the comparison is no longer paired.
3. Repeat the calculation over resamples. For a simple average, the example arithmetic works. For a nonlinear statistic such as F1 or MMD², recompute that statistic on the resampled data in each model before taking the difference.
4. For the percentile bootstrap interval, take the 2.5th and 97.5th percentiles of the resampled gains. Write $Q_p$ for the fraction-$p$ quantile and $g^*$ for the collection of resampled gains.

$$
\mathrm{CI}_{95\%}^{\mathrm{percentile}}=
[Q_{0.025}(g^*),Q_{0.975}(g^*)].
$$

In this tiny illustration, all $4^4=256$ ordered resamples can be counted. Using inverse empirical cumulative probabilities gives **[0.015, 0.045]**. Four groups are far too few to rely on this interval for a serious conclusion. The example explains the mechanics. [Koehn](https://aclanthology.org/W04-3250/) discusses paired bootstrap comparisons in machine translation.

**What is uncertain here?** Resampling only reference groups leaves the generated outputs and trained checkpoints fixed. Repeated or related observations cannot count as independent just because they occupy different rows. Intervals for a fixed set of labels also do not establish how a model will behave on new labels.

**How to read inconclusive results.** Suppose changes within ±0.01 would be negligible for a particular application, with that tolerance defined in advance. An interval of [−0.003, 0.007] fits inside the tolerance. The much wider interval [−0.04, 0.10] includes both a meaningful loss and a meaningful gain. Both intervals include zero. Only the first one limits the plausible difference to the stated small range.

[Back to the worked A/B comparison](../evaluation-walkthrough.md) · [All lessons](../metrics.md)
