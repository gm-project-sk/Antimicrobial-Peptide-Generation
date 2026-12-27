# What does the organism embedding change?

**For a fixed generator, does replacing a species ID with an external embedding better reproduce the differences between species in held-out data? If so, which errors shrink?**

This is a proposed analysis for a small panel of familiar labels. All numbers below are fictional. The score measures agreement with recorded distributions. It cannot establish biological activity, the source of a difference, or generalization to new organisms.

[Worked score](#1-how-well-are-species-differences-reproduced) · [Two explanations](#2-why-did-the-score-change) · [Embedding controls](#3-what-did-the-embedding-contribute) · [Full distributions](#4-how-to-use-whole-distributions) · [Reliability](#5-when-is-the-result-believable)

## 1. How well are species differences reproduced?

Suppose we record the percentage of short peptides within each species. The feature is deliberately simple so we can check the arithmetic. Use the same definition of short throughout.

| Collection | A | B | C | D | E | F | G | Mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Held-out observations | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 50 |
| Ignores species | 50 | 50 | 50 | 50 | 50 | 50 | 50 | 50 |
| Doubles the differences | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 50 |
| Swaps several labels | 50 | 40 | 55 | 35 | 45 | 65 | 60 | 50 |

For each species $c$, let $p_c$ be its held-out value and $q_c$ the corresponding model value. **Subtract each row's own mean** so we can compare how much each species deviates from the average. Each species gets one vote, regardless of its record count.

$$r_c=p_c-\bar p,\qquad g_c=q_c-\bar q,\qquad S=\sum_c r_c^2.$$

The reference row becomes $r=(-15,-10,-5,0,5,10,15)$ and $S=700$. A model that ignores species has $g=0$, so its squared error is exactly $S$. Use that as the reference error.

$$\boxed{Q=1-\frac{\sum_c(g_c-r_c)^2}{S}}$$

- **$Q=1$** means every species difference is reproduced. A common shift can still be wrong.
- **$Q=0$** means the same squared error as ignoring the species differences. Several behaviors give this score.
- **$Q<0$** means greater error than ignoring the differences. Reversing the pattern gives $Q=-3$.

The formula has a direct interpretation in terms of pairs. Each difference $p_i-p_j$ has a sign and a size. The numerator of the next expression measures how far the model misses both.

$$Q=1-\frac{\sum_{i<j}[(q_i-q_j)-(p_i-p_j)]^2}{\sum_{i<j}(p_i-p_j)^2}.$$

This follows from $\sum_{i<j}(x_i-x_j)^2=K\sum_i(x_i-\bar x)^2$ for $K$ labels. Seven labels give 21 pairs, all sharing the same seven species.

## 2. Why did the score change?

Fit a straight line through the origin to the centered pairs $(r_c,g_c)$. The slope $a$ is the multiplier that best describes how the model reproduces the real pattern.

$$a=\frac{\sum_c r_c g_c}{S},\qquad b=\frac{\sum_c(g_c-a r_c)^2}{S}.$$

**Scale $a$** describes the part aligned with the reference. A value of 0.5 means the aligned part is half as strong. A value of 2 means twice as strong. A negative value means the aligned part points in the opposite direction. A slope near zero can coexist with large, unrelated differences.

**Residual $b$** measures the variation left after fitting that multiplier. It is zero for any exact rescaling, including reversal. A large value means one multiplier cannot explain the discrepancy. Sampling noise can also raise it.

Because $\sum_c r_c(g_c-a r_c)=0$, the two sources of squared error add exactly.

$$\boxed{Q=1-(a-1)^2-b}$$

| Model behavior | Scale $a$ | Residual $b$ | Fit $Q$ | Overall bias $\bar q-\bar p$ |
|---|---:|---:|---:|---:|
| Matches | 1 | 0 | 1 | 0 |
| Adds 10 points to every species | 1 | 0 | 1 | +10 |
| Halves differences | 0.5 | 0 | 0.75 | 0 |
| Ignores differences | 0 | 0 | 0 | 0 |
| Doubles differences | 2 | 0 | 0 | 0 |
| Swaps labels as above | 0.5 | 0.75 | 0 | 0 |
| Reverses the pattern | −1 | 0 | −3 | 0 |

**Check the swapped row.** Its centered vector is $(0,-10,5,-15,-5,15,10)$. The dot product with $r$ is 350. This gives $a=350/700=0.5$. After subtracting $0.5r$, the squared residual is 525, so $b=525/700=0.75$. Hence $Q=1-0.25-0.75=0$.

Keep the overall bias alongside $Q$. All rows shifted by +10 points would have the right differences but the wrong absolute levels. The usual mean squared error separates into these two parts.

$$\frac1K\sum_c(q_c-p_c)^2=(\bar q-\bar p)^2+\frac{S}{K}(1-Q).$$

## 3. What did the embedding contribute?

Compare strategies within the same architecture on the same held-out records, labels, evaluation features and sample budgets. Let $I$ be a learned species ID baseline and $E$ an alternative representation.

$$\boxed{\Delta_{\rm ID}=Q_E-Q_I=\underbrace{(a_I-1)^2-(a_E-1)^2}_{\text{gain from scale}}+\underbrace{b_I-b_E}_{\text{gain from residual}}}$$

This is the central comparison. A positive component means that source of error shrank.

| Representation | $a$ | $b$ | $Q$ | Gain from scale | Gain from residual | Total gain |
|---|---:|---:|---:|---:|---:|---:|
| Species ID | 0.50 | 0.15 | 0.60 | — | — | — |
| Embedding A | 0.90 | 0.19 | 0.80 | +0.24 | −0.04 | +0.20 |
| Embedding B | 0.60 | 0.04 | 0.80 | +0.09 | +0.11 | +0.20 |

**A and B tie.** A recovers the size of the differences more closely while increasing residual error. B reduces both errors and has the smaller residual. This explains the numerical gain. It does not identify the internal mechanism that produced it.

### Would arbitrary codes have worked?

A fixed vector can identify a familiar species even if its original meaning is irrelevant. Compare $E$ with consistent one-to-one reassignments of the same vectors. For each reassignment $\pi$, $Q_{E_\pi}$ refers to a separately fitted comparison with that same mapping throughout. A swap made only at evaluation asks whether a fitted model relies on its familiar inputs.

$$\Delta_{\rm map}=Q_E-\frac1B\sum_{j=1}^B Q_{E_{\pi_j}}.$$

Suppose both embeddings score 0.80. A averages 0.79 when reassigned and B averages 0.61. The assignment advantages are 0.01 and 0.19. If those differences hold across repeats and independent evaluation groups, B supplies stronger evidence that the correct correspondence mattered on this panel.

A control that assigns one distinct vector to each familiar label can express a lookup table. In particular, if a $K$-row embedding matrix has full row rank, an unrestricted linear projection can map it to any $K$ target vectors of the required dimension. A gain may reflect how the model learns from the representation. It cannot by itself establish semantic understanding.

### Does the result depend on architecture?

If both embeddings are evaluated in both architectures, compare the gains.

$$I=(Q_{1,E}-Q_{1,I})-(Q_{2,E}-Q_{2,I}).$$

If the gains are 0.20 and 0.05, the interaction is 0.15 in favor of architecture 1. With one embedding per architecture, the two effects cannot be separated.

## 4. How to use whole distributions

The scalar example sees only the fraction of short peptides. For a broader comparison, represent each **output** distribution by its mean in the same fixed kernel feature space. This uses the kernel mean formulation of [Gretton et al., Lemma 4](https://jmlr.org/papers/volume13/gretton12a/gretton12a.pdf#page=5). The centered score and decomposition above are project proposals based on squared error and projection.

Let $\phi$ be the shared output feature map. Each label has reference samples $X_c$ and generated samples $Y_c$.

$$p_c=\frac{1}{|X_c|}\sum_{x\in X_c}\phi(x),\qquad q_c=\frac{1}{|Y_c|}\sum_{y\in Y_c}\phi(y).$$

Use the same equations, replacing products by inner products and squares by squared norms. A characteristic kernel can distinguish distributions at the population level. Ordinary linear features capture only differences in feature means. The evaluation features must be independent of which organism embedding is being compared.

For the empirical squared MMD including self-pairs, define

$$D_{\rm macro}=\frac1K\sum_c\|q_c-p_c\|^2,\qquad D_{\rm overall}=\|\bar q-\bar p\|^2,\qquad S=\sum_c\|p_c-\bar p\|^2.$$

$$D_{\rm macro}=D_{\rm overall}+\frac{S}{K}(1-Q).$$

Here overall means an equally weighted mixture of species. Pooling records by frequency changes the weights. Unbiased estimates that omit self-pairs do not generally satisfy this finite-sample identity.

**Why the usual list of per-species MMD scores is insufficient.** Centering requires information about the relationships across labels. For any two groups of output samples $U,V$, the inner product of their empirical mean embeddings is exactly the average kernel similarity between all pairs.

$$\langle\mu_U,\mu_V\rangle=\frac{1}{|U||V|}\sum_{u\in U}\sum_{v\in V}k(u,v).$$

This supplies the cross-label terms as well as the matched terms. The same kernel and scale must apply across all groups and models.

## 5. When is the result believable?

1. **Do the reference differences repeat?** Compare two independent collections of held-out records, preferably from disjoint studies with common label coverage. If the centered reference patterns contradict each other, apparent model errors may reflect study composition. A missing record provides no negative label.
2. **Check the denominator.** With $S=0$, $Q$, $a$ and $b$ are undefined. If $S$ is small relative to reference sampling noise, show the unnormalized errors and uncertainty. Avoid ranking models by unstable ratios.
3. **Quantify paired differences.** Report gains for each repeated fit. In a paired bootstrap, resample the same independent evaluation groups for every model and recompute the scores. Keep dependent records together. This describes evaluation uncertainty conditional on the fits. Training variation is a separate source of uncertainty. See the [paired interval example](06-comparisons.md).
4. **Respect the panel size.** The 21 pairs share labels and cannot count as 21 independent replicates. If one species drives the conclusion, show how the estimated gain changes when each species is omitted in turn. This checks influence within the panel. It cannot establish transfer to a new species.
5. **State what was measured.** Seven fixed labels support a claim about those labels under the recorded study conditions. Any stronger claim about transfer requires separate evidence. Differences between embedding strategies can also reflect input dimension, trainable capacity or information leakage.

[Back to the project guide](../metrics.md) · [Definitions of existing scores](formulas.md)
