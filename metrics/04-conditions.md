[All lessons](../metrics.md)

# How does a label change the output?

Imagine two art studios making drawings. We use **X and Y for the studio labels** in this lesson. A label can play three different roles. It can be what we requested, what a separate classifier guessed or the name of a reference collection. Mixing those roles can make a very good score look like evidence for the wrong claim.

[Conditional fidelity](#conditional-fidelity) · [Top-1](#top-1-label-recovery) · [Precision and recall](#per-class-precision-and-recall) · [Balanced accuracy](#balanced-accuracy) · [Macro F1](#macro-f1) · [Paired sensitivity](#paired-change-rate) · [Enrichment and ratios](#diagonal-enrichment) · [Numeric conditions](#mean-absolute-error-for-a-numerical-condition)

## Conditional fidelity

**How closely do the generated examples resemble the real examples bearing the same label?** This is a comparison of distributions. A lower discrepancy means a closer match. The score's units and range come from the distance used.

**Why an overall comparison fails.** In the real drawings, 80% from X are circles and 20% from Y are circles. Model A matches both proportions. Model B produces only circles under X and only squares under Y. With equal numbers from each studio, both models produce 50% circles overall. The pooled score misses the fact that B has removed the less common drawings.

### Step by step

1. Keep the real and generated drawings separated by studio. Call the two collections for label $c$ the reference $R_c$ and the generated sample $G_c$.
2. For this toy example the distance $D$ is the absolute difference in circle proportions. Model B's errors are $|1-0.8|=0.2$ for X and $|0-0.2|=0.2$ for Y.
3. Average the distances across the $K=2$ labels. Giving each label equal weight is called **macro averaging**.

$$
D_{\mathrm{macro}}=\frac1K\sum_{c=1}^{K}D(R_c,G_c).
$$

For A the result is 0. For B it is $(0.2+0.2)/2=0.2$, an error of **20 percentage points**. With a single binary feature the range is 0 to 1. When the distance is [MMD²](03-distributions.md), use the units of that discrepancy. A value of 0.2 on that scale is not a 20% error.

**What can still go wrong?** A score for circle frequency ignores color, area and texture. The choice of features defines the question. Equal weighting also gives an uncertain small studio as much influence as a well-documented one. [Benny et al.](https://arxiv.org/abs/2004.12361) explain why conditional generation needs comparisons within labels. Our binary example illustrates that principle.

## Top-1 label recovery

**Can a separate evaluator guess which label was requested?** Each output gets one guess. A larger fraction of correct guesses means the label is more recognizable. The range is 0 to 1.

**Why this differs from fidelity.** Suppose an evaluator always guesses X for a circle and Y for a square. It scores 80% on real drawings and Model A, yet 100% on Model B. B becomes easy to classify precisely because it drops unusual examples. Recognition can improve as fidelity deteriorates.

### Step by step

1. For output $i$, the evaluator assigns a score $s_{ic}$ to each candidate label $c$. For instance, a drawing scoring 0.3 for X and 0.7 for Y receives the guess Y.
2. Compare that guess $\hat c_i$ with the requested label $c_i$. Award 1 if they match and 0 otherwise.
3. Average across the $n$ outputs. The expression $\arg\max$ selects the label with the largest score.

$$
\hat c_i=\arg\max_c s_{ic},\qquad
\operatorname{Top1}=\frac1n\sum_{i=1}^n\mathbf 1[\hat c_i=c_i].
$$

The following **separate toy batch** will be used for the next four scores. This confusion matrix counts drawings. Rows describe what we requested and columns what the evaluator guessed.

| Requested | Guessed X | Guessed Y | Row total |
|---|---:|---:|---:|
| X | 8 | 2 | 10 |
| Y | 4 | 1 | 5 |
| Column total | 12 | 3 | 15 |

There are $8+1=9$ correct guesses. Top-1 is $9/15=60\%$. An evaluator guessing X every time would score $10/15=66.7\%$. Accuracy alone can reward guessing the frequent label.

**Limits.** Specify how ties are handled and which labels compete. One recorded label can be incomplete when several answers are legitimately possible. An unknown association is different from a documented negative. [KPPepGen, Figure 3c](../papers/conditional/01-KPPepGen.pdf#page=6) is a retrieval example. See the [paper guide](../evaluation-paper-guide.md#1-what-can-be-recovered-from-a-representation) for what the study establishes.

## Per-class precision and recall

**Which mistakes are we making for one label?** Both quantities range from 0 to 1 when defined. Higher is better for that classification question. The difference is which set of examples gets to vote.

**Why accuracy is insufficient.** Top-1 told us that nine labels were recovered. We have yet to find out how often an X guess was justified or how many requests for X were missed.

### Step by step

1. For X, the 8 correct X guesses are true positives ($TP$). The 4 Y drawings called X are false positives ($FP$). The 2 X drawings called Y are false negatives ($FN$).
2. **Precision reads down the X column.** Of everything called X, how much was requested as X?
3. **Recall reads across the X row.** Of everything requested as X, how much was called X?

$$
P_X=\frac{TP}{TP+FP}=\frac{8}{12}=66.7\%,
\qquad
R_X=\frac{TP}{TP+FN}=\frac{8}{10}=80\%.
$$

For Y the same arithmetic gives $P_Y=1/3$ and $R_Y=1/5$. The evaluator misses four of the five requests for Y.

**Where it fails.** If the evaluator never guesses Y, the precision denominator for Y is zero. Report how this undefined case is handled. [Generative Precision and Recall](01-neighborhoods.md) instead use neighborhoods of points and require no classifier. The [classification definitions](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html) concern a different calculation.

## Balanced accuracy

**How often can a label be recovered if each label has equal importance?** Balanced accuracy in its usual unadjusted multiclass form is the mean of class recalls. It ranges from 0 to 1. Higher is better for this question.

**Why introduce it?** In the matrix, twice as many drawings were requested from X as from Y. Ordinary accuracy gives X twice the weight. Balanced accuracy gives each studio one vote.

### Step by step

1. Read recall from the X row, $8/10=0.8$.
2. Read recall from the Y row, $1/5=0.2$.
3. Average the two recalls. For $K$ supported labels the formula is

$$
\operatorname{BA}=\frac1K\sum_{c=1}^K R_c=\frac{0.8+0.2}{2}=0.5.
$$

**Interpretation.** Ordinary accuracy was 60%. [Balanced accuracy](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.balanced_accuracy_score.html) is 50%. Guessing X every time also gives 50%, from recalls of 1 and 0. Two models can tie while making very different errors. Keep the class recalls visible.

## Macro F1

**Can each label be recovered without also assigning it to lots of other examples?** F1 combines precision and recall for a label. Macro F1 gives each label equal weight. Both range from 0 to 1 when defined. Higher is better for label recovery.

**Why introduce it?** A classifier that calls everything X has perfect X recall. F1 also accounts for all the Y drawings it called X.

### Step by step

1. For a single class, take the harmonic mean of its precision and recall. Equivalently, use the counts directly.
2. For X this gives $16/(16+4+2)=16/22=0.7273$. For Y it gives $2/(2+2+4)=2/8=0.25$.
3. Average the two class scores.

$$
F1_c=\frac{2TP_c}{2TP_c+FP_c+FN_c},
\qquad
\operatorname{MacroF1}=\frac{1}{K}\sum_{c=1}^K F1_c
\approx 0.489.
$$

**Interpretation.** A macro F1 of 0.489 does not mean 48.9% of outputs were classified correctly. That percentage was 60%. Averaging class F1 values is also different from computing one F1 from the average precision and average recall. [AMPHORA, Figure 2c–d](../papers/conditional/04-AMPHORA.pdf#page=10) reports macro F1 and balanced accuracy across four broad classes, alongside individual recalls.

## Paired change rate

**Does a model respond to an input change?** This is the fraction of matched output pairs that differ at all. It ranges from 0 to 1. Higher means more frequent responses. There is no universal best value.

**Why we need pairs.** A random generator might produce a different drawing every time even if it ignores the label. Comparing independent outputs can confuse sampling noise with a response to the input.

### Step by step

1. Suppose four genuinely paired examples differ only in the label shown to the model. Each output is represented by a string of four symbols.
2. Compare the two strings in each row. Any difference counts as 1.
3. Average the last column. Let $u_i,v_i$ be the outputs in pair $i$.

| First output | Paired output | Edits required | Changed? |
|---|---|---:|---:|
| 1111 | 1111 | 0 | 0 |
| 1234 | 1234 | 0 | 0 |
| 2222 | 2223 | 1 | 1 |
| 3333 | 4444 | 4 | 1 |

$$
\operatorname{ChangeRate}
=\frac1n\sum_{i=1}^n \mathbf1[u_i\ne v_i]
=\frac{0+0+1+1}{4}=0.5.
$$

**What it misses.** One changed symbol and four changed symbols both count once. A model that consistently reverses the labels could also have high sensitivity. A shared seed number across unrelated models does not guarantee a comparable random input. If genuine pairs are unavailable, this rate cannot be recovered by lining up independent files.

## Mean paired edit distance

**How big was the response?** The mean number of insertions, deletions or substitutions required to turn one output into its partner gives the size of the change. Larger means more edits. Raw distance ranges from 0 up to the longer string length for each pair, under unit edit costs.

### Step by step

1. Read the edit counts in the table, $0,0,1,4$.
2. Add them to get 5.
3. Divide by all four pairs, including the two unchanged ones.

$$
\overline d_{\text{paired}}=\frac1n\sum_{i=1}^n d_{\text{edit}}(u_i,v_i)
=\frac54=1.25\ \text{edits}.
$$

If the question were restricted to changed pairs, the result would be $5/2=2.5$ edits. Dividing every distance by the longer string length first would give a different, normalized average of $5/16=0.3125$ here.

**Where it fails.** It cannot tell whether the response went in the right direction. [AMPHORA, Figure 2f](../papers/conditional/04-AMPHORA.pdf#page=10) puts change frequency and magnitude on separate axes. [The figure guide](../evaluation-paper-guide.md#2-how-does-an-input-affect-the-output) explains the paired design and why repeated samples from one checkpoint are different from independent training runs.

## Diagonal enrichment

**Does the evaluator give the requested label more probability than the alternatives?** This difference measures the average *absolute advantage* of the matching label. For probability values it ranges from $-1$ to $1$. Zero means no advantage over the mean alternative.

**Why introduce it?** Top-1 gives identical credit to a narrow victory and a decisive one. With three labels, probability vectors $(0.34,0.33,0.33)$ and $(0.90,0.05,0.05)$ both pick the first label. Their margins tell a different story.

### Step by step

1. Suppose the first label was requested. Read its mean assigned probability $p=0.34$. In a matrix of requested labels by assigned labels, the matching entries lie on the diagonal.
2. Average the probabilities for the other labels, $q=(0.33+0.33)/2=0.33$.
3. Subtract the average alternative probability.

$$
\Delta=p-q=0.34-0.33=0.01.
$$

**Interpretation.** The first example has a one percentage point advantage. The second has an 85 point advantage. With many labels, beating the average alternative still allows one particular competitor to have a larger probability. For $(0.36,0.50,0.14)$, the first label beats the alternative average of 0.32 but loses top-1.

## Matched-to-alternative ratio

**How large is the advantage relative to the alternative probability?** The ratio is nonnegative for $q>0$ and has no fixed upper bound. A ratio of 1 means parity. Above 1 favors the matching label.

### Step by step

1. Use the same matching probability $p$ and average alternative $q$ as for diagonal enrichment.
2. Check that the denominator is positive. Divide instead of subtracting.
3. Interpret the result relative to 1.

$$
\rho=\frac{p}{q}=\frac{0.34}{0.33}\approx1.0303.
$$

The matching score is about 3.03% higher **relative to the alternatives**. The absolute advantage is still one percentage point.

**What can mislead us?** A small denominator can produce an enormous ratio. A zero denominator makes the ordinary ratio undefined. The average of several ratios generally differs from the ratio of the averages. [AMPHORA, Figure 3a and p. 17](../papers/conditional/04-AMPHORA.pdf#page=17) calls this a specificity ratio. The probabilities there are assignments in a representation space. The name alone does not establish measured selectivity.

## Mean absolute error for a numerical condition

**How far did the result miss the requested value?** Mean absolute error (MAE) averages absolute differences. It ranges from 0 upward, and smaller means closer agreement on the stated scale.

**Why a signed average fails.** Imagine that two drawings requested at width 10 come back with measured widths of 8 and 12. Their errors cancel if we retain the signs. Neither drawing has the requested width.

### Step by step

1. Let $t_i$ be the requested width and $a_i$ the measured width. The two signed errors are $-2$ and $+2$.
2. Take absolute values to get 2 and 2.
3. Average them over the two drawings.

$$
\operatorname{MAE}=\frac1n\sum_{i=1}^n |a_i-t_i|=\frac{2+2}{2}=2.
$$

**When does this apply to MIC?** For adherence to a requested minimum inhibitory concentration, a numerical request and a comparable outcome must both exist. With no request there is no adherence error to compute. With only a model prediction, the calculation describes agreement with that predictor. Predicting known measured values on historical records is a separate regression task.

The other metrics in this lesson do not require a numerical request. They require the corresponding labels, reference distributions, probabilities or matched pairs. If two inputs change together, a difference cannot be attributed to either one alone. [OmegAMP Table 4](../papers/conditional/02-OmegAMP.pdf#page=8) gives a numerical property example using standardized units.

[Read about embedding geometry](05-representations.md) · [Compare A and B](../evaluation-walkthrough.md) · [All lessons](../metrics.md)
