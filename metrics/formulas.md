# AMP evaluation metrics with formulas

[Short list](all-metrics.md) · [Worked lessons](../metrics.md) · [Guide to the papers](../evaluation-paper-guide.md)

| Question | Where to look |
|---|---|
| Do the outputs resemble the reference collection? Are they diverse or copied? | [1. General quality](#1-general-quality) |
| Do outputs match the requested organism label? | [2. Conditional fidelity](#2-conditional-fidelity) |
| Does changing the input change the output? | [3. Sensitivity](#3-sensitivity) |
| What information is visible in the organism vectors? | [4. Embedding analysis](#4-embedding-analysis) |
| Does embedding B improve on A, and how certain are we? | [5. Comparing models](#5-comparing-models) |
| How do we read additional scores reported in papers? | [6. Other paper metrics](#6-other-paper-metrics) |

**Reading the formulas.** $\mathbf{1}[E]$ is 1 when statement $E$ is true and 0 otherwise. A sum of indicators counts how often something happened. Dividing by the number of opportunities gives a fraction. All numerical examples are illustrative. Unless a convention is stated, a zero denominator gives an undefined score.

**Two different kinds of embedding.** In Sections 1–3, $x_i$ and $y_j$ can be vectors describing **peptides** in one shared evaluation space. In Section 4, the vectors describe **organisms**. Changing the organism representation under study should leave the ruler used to measure the outputs fixed.

**Scope.** A match to recorded examples or a predictor score cannot establish experimentally measured activity. Most comparisons below work with or without a requested minimum inhibitory concentration (MIC). Only an adherence score for a numerical request requires that request.

## 1. General quality

[Neighborhoods](#neighborhoods) · [Counting outputs](#counting-outputs) · [Diversity and copying](#diversity-and-copying) · [Distributions](#distributions)

### Neighborhoods

Let $X=(x_1,\ldots,x_N)$ be held-out reference points and $Y=(y_1,\ldots,y_M)$ generated points. Use a common distance $d$, for example Euclidean distance. Choose $1\le k<\min(N,M)$.

1. For each real point, find the distance to its $k$-th nearest **other real point**. Call this radius $r_i^X$. Compute $r_j^Y$ analogously among generated points.
2. Make two tables with real points as rows and generated points as columns. Each entry asks whether the distance is smaller than the chosen radius.

$$
A_{ij}=\mathbf{1}[d(x_i,y_j)<r_i^X],
\qquad
B_{ij}=\mathbf{1}[d(x_i,y_j)<r_j^Y].
$$

$A$ uses the real radius. $B$ uses the generated radius. Taking the maximum of a row or column of zeros and ones asks whether **at least one** entry is 1.

**Generative Precision.** What fraction of generated points fall inside at least one real neighborhood? Read $A$ by column.

$$
P=\frac{1}{M}\sum_{j=1}^{M}\max_i A_{ij}.
$$

**Generative Recall.** What fraction of real points lie inside at least one generated neighborhood? Read $B$ by row. An isolated generated point can have an enormous radius.

$$
R=\frac{1}{N}\sum_{i=1}^{N}\max_j B_{ij}.
$$

**Density.** How many real neighborhoods contain each generated point on average, relative to $k$? Count every overlap. A point inside four neighborhoods contributes four hits.

$$
\operatorname{Density}=\frac{1}{kM}\sum_{j=1}^{M}\sum_{i=1}^{N} A_{ij}.
$$

**Coverage.** What fraction of real neighborhoods receive a generated point? Read $A$ by row. A distant generated outlier cannot inflate the real radii.

$$
\operatorname{Coverage}=\frac{1}{N}\sum_{i=1}^{N}\max_j A_{ij}.
$$

**One calculation for all four.** Take $X=(0,2,10,12)$, $Y=(0.5,1.5,30)$ and $k=1$. The real radii are $(2,2,2,2)$ and the generated radii are $(1,1,28.5)$.

$$
A=\begin{pmatrix}
1&1&0\\
1&1&0\\
0&0&0\\
0&0&0
\end{pmatrix},
\qquad
B=\begin{pmatrix}
1&0&0\\
0&1&1\\
0&0&1\\
0&0&1
\end{pmatrix}.
$$

| Metric | Read the table | Result |
|---|---|---:|
| Precision | Two of three columns in $A$ contain a 1 | $2/3$ |
| Recall | All four rows in $B$ contain a 1 | $4/4$ |
| Density | Four ones in $A$, divided by $1\times3$ | $4/3$ |
| Coverage | Two of four rows in $A$ contain a 1 | $2/4$ |

The output at 30 gets credit for reaching 10 and 12 under Recall. Both real neighborhoods remain empty under Coverage. Precision, Recall and Coverage lie in $[0,1]$. Density can exceed 1, including when many outputs concentrate in the same small region.

**Conventions matter.** The strict inequality follows the [PRDC implementation](https://github.com/clovaai/generative-evaluation-prdc/blob/master/prdc/prdc.py#L70-L87). Using $\leq$ changes boundary cases, particularly when duplicates give radius zero. Keep the representation, distance, $k$ and sample counts comparable. Even two samples from the same distribution can have Coverage below 1.

[Full example](01-neighborhoods.md) · [Kynkäänniemi et al., 2019](https://proceedings.neurips.cc/paper/2019/file/0234c510bc6d908b28c70ff313743079-Paper.pdf) · [Naeem et al., 2020](https://proceedings.mlr.press/v119/naeem20a.html)

### Counting outputs

Suppose $L$ attempts yield $n$ valid peptide strings $s_1,\ldots,s_n$, including repeats. Let $U$ be the set of unique valid strings and $T$ the set of training identities. Declare which format checks count as valid and how sequence identity treats modifications.

$$
\begin{aligned}
\text{Validity}&=\frac{n}{L},\\
\text{Uniqueness}&=\frac{|U|}{n},\\
\text{Repeat rate}&=\frac{n-|U|}{n}=1-\text{Uniqueness},\\
\text{Training hit rate}&=\frac{1}{n}\sum_{j=1}^{n}\mathbf{1}[s_j\in T],\\
\text{Exact novelty}&=1-\text{Training hit rate}.
\end{aligned}
$$

Of 100 attempts, 90 are valid, 72 distinct and 9 valid draws already in training. This gives 90% validity, 80% uniqueness, 20% repeats, 10% training hits and 90% novelty. A repeated new sequence can count as novel every time. If the question concerns distinct identities, use $|U\setminus T|/|U|$ for distinct novelty.

### Diversity and copying

**Edit distance.** Let $E(s,t)$ be the minimum number of single-symbol insertions, deletions and substitutions needed to turn $s$ into $t$. For nonempty sequences, define

$$
d_e(s,t)=\frac{E(s,t)}{\max(|s|,|t|)}\in[0,1].
$$

**Internal diversity.** Average over all unordered pairs of valid draws, including equal strings at different indices. There are $n(n-1)/2$ pairs.

$$
D_{\rm int}=\frac{2}{n(n-1)}\sum_{i<j} d_e(s_i,s_j).
$$

A higher value means more separation among outputs. Replacing $d_e$ with $E$ gives the mean in edits. At least two valid draws are needed.

**Nearest training distance and continuous novelty.** Find the closest example in a nonempty $T$ for each draw, then summarize those distances.

$$
\delta_j=\min_{t\in T} d_e(s_j,t), \qquad
\bar\delta=\frac{1}{n}\sum_j\delta_j,\qquad
Q_p=\inf\left\{z:\frac1n\sum_j\mathbf{1}[\delta_j\le z]\ge p\right\}.
$$

Here $0<p\le1$. $Q_{0.5}$ is the empirical median under this quantile convention. A low $Q_{0.1}$ can expose close copies hidden by a large mean. Some papers call $\bar\delta$ continuous novelty.

**Near-copy rate.** For a stated tolerance $\tau$, the first form includes exact matches and the second counts only nonidentical neighbors.

$$
C_{\le\tau}=\frac1n\sum_j\mathbf{1}[\delta_j\le\tau],
\qquad C_{(0,\tau]}=\frac1n\sum_j\mathbf{1}[0<\delta_j\le\tau].
$$

For distances $(0,0.05,0.05,0.8)$, exact novelty is $3/4$, mean distance is $0.225$ and the inclusive near-copy rate at $0.05$ is $3/4$. Many outputs can be simultaneously novel and close to training.

**Maximum sequence identity.** For a specified global alignment let $m(s,t)$ count columns with identical symbols and $\ell(s,t)$ count all alignment columns including gaps. Under this convention,

$$
I_{\max}(s)=\max_{t\in T}\frac{m(s,t)}{\ell(s,t)}.
$$

A larger value means a closer reference match. Local alignments and other denominators can change the result. Report the convention.

**Vendi score.** Form a positive semidefinite similarity matrix $K$ on the $n$ draws with $K_{ii}=1$. The eigenvalues $\lambda_i$ of $K/n$ are nonnegative and sum to 1. Using natural logs with $0\ln 0=0$,

$$
V=\exp\left(-\sum_i \lambda_i\ln\lambda_i\right).
$$

Identical outputs under this similarity give $V=1$. Mutually dissimilar outputs with $K=I$ give $V=n$. Two equally common, internally identical and mutually dissimilar groups give $V=2$. [Friedman and Dieng](https://arxiv.org/abs/2210.02410)

**N-gram Jaccard overlap.** Let $G_q(S)$ contain distinct contiguous patterns of length $q$ in collection $S$, without crossing sequence boundaries.

$$
J_q(S,T)=\frac{|G_q(S)\cap G_q(T)|}{|G_q(S)\cup G_q(T)|}.
$$

If 6 of 10 distinct patterns in the union are shared, $J_q=0.6$. Frequencies disappear when converting to a set.

**Maximum Tanimoto similarity.** For binary fingerprints $f(s)$ and $f(t)$, the dot product counts shared active bits. Divide by the number of bits active in either vector and take the largest reference score.

$$
T_{\max}(s)=\max_{t\in T}
\frac{f(s)^\top f(t)}
{\|f(s)\|_2^2+\|f(t)\|_2^2-f(s)^\top f(t)}.
$$

This is Jaccard overlap on fingerprint features. The output lies in $[0,1]$ when defined. A high value describes feature overlap under that fingerprint. [More sample calculations](02-samples.md)

### Distributions

These compare whole collections. Smaller discrepancies mean better agreement on the features being measured. A real-versus-real comparison with similar sample counts helps show how much variation is expected from sampling alone.

**Length, residue frequency and property distributions.** For a scalar feature $f(s)$ such as sequence length, a histogram gives the fraction of sequences in each bin $B_b$. An empirical cumulative distribution gives the fraction at or below $z$.

$$
p_b=\frac1n\sum_j\mathbf{1}[f(s_j)\in B_b],
\qquad
F(z)=\frac1n\sum_j\mathbf{1}[f(s_j)\le z].
$$

If $m_a(s)$ counts occurrences of symbol $a$, two common frequencies are

$$
p_{\rm token}(a)=\frac{\sum_j m_a(s_j)}{\sum_j |s_j|},
\qquad
p_{\rm sequence}(a)=\frac1n\sum_j\frac{m_a(s_j)}{|s_j|}.
$$

The first gives long sequences more influence. The second weights each nonempty sequence equally. Both discard symbol ordering.

**Maximum mean discrepancy (MMD).** A kernel $K(u,v)$ measures similarity. One example is $K(u,v)=\exp(-\|u-v\|_2^2/(2\sigma^2))$ for bandwidth $\sigma>0$. Compare average similarity within each collection with similarity across collections.

$$
\begin{aligned}
K_{XX}&=\frac{1}{N^2}\sum_{i,i'} K(x_i,x_{i'}),\\
K_{YY}&=\frac{1}{M^2}\sum_{j,j'} K(y_j,y_{j'}),\\
K_{XY}&=\frac{1}{NM}\sum_{i,j} K(x_i,y_j),\\
\widehat{\mathrm{MMD}}_b^2&=K_{XX}+K_{YY}-2K_{XY},\\
\widehat{\mathrm{MMD}}_b&=\sqrt{\widehat{\mathrm{MMD}}_b^2}.
\end{aligned}
$$

If the three means are $0.8,0.7,0.6$, then $\mathrm{MMD}^2=0.3$ and $\mathrm{MMD}\approx0.548$. Neither is a percentage.

The biased estimate above includes self-pairs. For independent samples, the unbiased squared estimate uses

$$
\widehat{\mathrm{MMD}}_u^2=
\frac{\sum_{i\ne i'}K(x_i,x_{i'})}{N(N-1)}
+\frac{\sum_{j\ne j'}K(y_j,y_{j'})}{M(M-1)}
-2K_{XY}.
$$

It requires at least two observations per group and can be negative in a finite sample. A negative estimate has no real square root. State the estimator, kernel and scale. [Gretton et al., 2012](https://www.jmlr.org/papers/v13/gretton12a.html)

**Gaussian Fréchet distance (including FPD and FBD variants).** Summarize each collection by a mean $\mu$ and covariance $\Sigma$ in a fixed feature space. For example,

$$
\mu_X=\frac1N\sum_i x_i,\qquad
\Sigma_X=\frac{1}{N-1}\sum_i(x_i-\mu_X)(x_i-\mu_X)^\top.
$$

The squared distance is

$$
D_F^2=\|\mu_X-\mu_Y\|_2^2+
\operatorname{tr}\left(\Sigma_X+\Sigma_Y-
2(\Sigma_X^{1/2}\Sigma_Y\Sigma_X^{1/2})^{1/2}\right).
$$

The trace adds diagonal entries and the square roots are matrix square roots. In one dimension this becomes $(\mu_X-\mu_Y)^2+(\sigma_X-\sigma_Y)^2$. Equal means and standard deviations give zero even if one distribution has two peaks and the other has one. Check which encoder a paper uses and whether it reports $D_F^2$ or $D_F=\sqrt{D_F^2}$. [Gaussian distance](https://doi.org/10.1016/0047-259X(82)90077-X) · [FID convention](https://arxiv.org/abs/1706.08500)

**Wasserstein-1.** In one dimension, the area between cumulative distributions equals the average distance that probability mass must move. For equal sample sizes $n$, match the sorted observations by rank.

$$
W_1(P,Q)=\int_{-\infty}^{\infty}|F_P(z)-F_Q(z)|\,dz
=\frac1n\sum_{i=1}^n|x_{(i)}-y_{(i)}|.
$$

Only the final equality requires equal-sized empirical samples. Lengths $(10,12,16)$ versus $(10,14,18)$ give $(0+2+2)/3=1.33$ residues. Comparing many features separately can miss their dependence.

**KL divergence.** For probability histograms $P=(p_b)$ and $Q=(q_b)$ on the same bins, average the log ratio under $P$.

$$
D_{\rm KL}(P\|Q)=\sum_{b:p_b>0}p_b\log_2\frac{p_b}{q_b}.
$$

The value is nonnegative, depends on direction and becomes infinite when $p_b>0$ but $q_b=0$ for some bin.

**Jensen–Shannon divergence and distance.** Compare both histograms to their shared midpoint $H=(P+Q)/2$.

$$
\operatorname{JSD}(P,Q)=
\frac{D_{\rm KL}(P\|H)+D_{\rm KL}(Q\|H)}2,
\qquad
d_{\rm JS}=\sqrt{\operatorname{JSD}(P,Q)}.
$$

With base-2 logs the divergence lies in $[0,1]$ bits. Two identical histograms give 0. Disjoint histograms such as $(1,0)$ and $(0,1)$ give 1 bit. Binning affects all histogram comparisons. [Worked distribution examples](03-distributions.md)

## 2. Conditional fidelity

**Question.** If two generators look equally good overall, which one better matches the held-out examples for each requested organism?

### Per-label and pooled discrepancies

Let $X_c$ and $Y_c$ be real and generated collections for label $c$. Let $C$ be the number of eligible labels, $N_c=|X_c|$ and $M_c=|Y_c|$. Use a common discrepancy $D$ such as MMD². Smaller values indicate closer agreement.

$$
\begin{aligned}
D_c&=D(X_c,Y_c),\\
D_{\rm macro}&=\frac1C\sum_c D_c,\\
D_{\rm weighted}&=\frac{\sum_c N_cD_c}{\sum_c N_c},\\
D_{\rm pooled}&=D(\operatorname{concat}_c X_c,\operatorname{concat}_c Y_c).
\end{aligned}
$$

- **Per-label** shows which organisms account for the difference.
- **Macro** gives each organism one vote.
- **Frequency-weighted** gives each real record one vote in the average of label scores.
- **Pooled** removes the labels before computing the discrepancy. Repeated observations stay in the collections.

**Example.** If two labels have 90 and 10 references and discrepancies of 0.10 and 0.50, the macro score is $0.30$ and the weighted score is $0.14$. The pooled value cannot generally be recovered from those two scores. Use the same eligible labels across models and list exclusions.

### Matched versus alternative distance matrix

Let row $a$ be the requested label and column $b$ the real reference label. Use the same argument order even for an asymmetric discrepancy.

$$
D_{ab}=D(X_b,Y_a),\qquad
D_{\rm match}=\frac1C\sum_a D_{aa},\qquad
D_{\rm alt}=\frac{1}{C(C-1)}\sum_{a\ne b}D_{ab}.
$$

With $C>1$, a positive $D_{\rm alt}-D_{\rm match}$ means matched groups are closer on average. Inspect the diagonal too. A large gap alone can reflect exaggerated separation.

**Example of a complete reversal.** Suppose the two real labels have constant peptide lengths 10 and 20, with equal counts. A generator swaps their lengths. Using $W_1$ on lengths gives

$$
(D_{ab})=\begin{pmatrix}10&0\\0&10\end{pmatrix}.
$$

The pooled distance is 0 because the same lengths occur equally often. The macro distance is 10 residues because both requests are wrong on this feature.

### Label recovery and classification

Let $c_j$ be the requested label for output $j$. An evaluator gives assignment scores $q_j(b)$, and $\hat c_j=\arg\max_b q_j(b)$ is its top choice, with a declared rule for ties. There are $m$ outputs.

**Top-1 label recovery and confusion matrix.** Rows count requests, columns count assignments.

$$
H_{ab}=\sum_{j=1}^m \mathbf{1}[c_j=a,\ \hat c_j=b],
\qquad
\operatorname{Top1}=\frac1m\sum_j\mathbf{1}[\hat c_j=c_j]
=\frac{\operatorname{tr}(H)}{m}.
$$

For label $c$, the diagonal gives true positives, the rest of its column gives false positives, and the rest of its row gives false negatives.

$$
TP_c=H_{cc},\quad FP_c=\sum_{a\ne c}H_{ac},\quad FN_c=\sum_{b\ne c}H_{cb}.
$$

**Classification precision, recall and F1.**

$$
P_c=\frac{TP_c}{TP_c+FP_c},\qquad
R_c=\frac{TP_c}{TP_c+FN_c},\qquad
F1_c=\frac{2TP_c}{2TP_c+FP_c+FN_c}.
$$

Precision asks how often an assignment to $c$ matches the request. Recall asks how often requests for $c$ are recovered. F1 is their harmonic mean when defined. These use label decisions. Generative Precision and Recall in Section 1 use geometric neighborhoods.

**Balanced accuracy and macro F1.**

$$
\operatorname{BalancedAccuracy}=\frac1C\sum_c R_c,\qquad
\operatorname{MacroF1}=\frac1C\sum_c F1_c.
$$

Compute each F1 before averaging. State the handling of absent classes and zero denominators.

**Example.** Suppose the evaluator produces

$$
H=\begin{pmatrix}8&0\\1&1\end{pmatrix}.
$$

Top-1 is $9/10=90\%$. For the second label, precision is $1/1$ but recall is $1/2$. Balanced accuracy is $(1+0.5)/2=75\%$. Macro F1 is $(16/17+2/3)/2\approx80.4\%$. The rarer class explains the gap.

These are single-request scores. If multiple labels legitimately apply, recovery of the requested one is a narrower question than correctness across all labels. An unrecorded association is not automatically a negative.

### Diagonal enrichment and matched specificity ratio

When $q_j(b)$ is a probability, keep the full assignment vector. Average it over outputs requested for $a$. For each row compare the diagonal with the mean alternative probability.

$$
Q_{ab}=\frac1{M_a}\sum_{j:c_j=a}q_j(b),\qquad
p_a=Q_{aa},\qquad
u_a=\frac1{C-1}\sum_{b\ne a}Q_{ab}.
$$

$$
\operatorname{Enrichment}_a=p_a-u_a,\qquad
\operatorname{Ratio}_a=\frac{p_a}{u_a}.
$$

With a row $(0.60,0.25,0.15)$ and the first label requested, $u=0.20$. The advantage is 0.40, or 40 percentage points. The ratio is 3. Parity corresponds to a difference of 0 or a ratio of 1. A tiny denominator makes the ratio unstable.

If each row sums to 1 then $u_a=(1-p_a)/(C-1)$. For fixed $C$ these two scores encode the same diagonal probability. They do not give independent evidence. Report whether ratios are averaged by row or computed after pooling. [AMPHORA, Figure 3a](../papers/conditional/04-AMPHORA.pdf#page=17)

### Classification Accuracy Score

Let $h_Y$ be a classifier fitted on synthetic examples with their requested labels. Evaluate its predictions on held-out labeled real examples $(x_i,c_i)$.

$$
\operatorname{CAS}=\frac1N\sum_{i=1}^N\mathbf{1}[h_Y(x_i)=c_i].
$$

If 72 of 100 real labels are recovered, CAS is 72%. Ordinary label recovery checks assignments on generated examples. CAS asks how well information from synthetic examples transfers to real data. Both depend on the classifier and label quality. [Ravuri and Vinyals, 2019](https://arxiv.org/abs/1905.10887) · [Worked examples](04-conditions.md)

## 3. Sensitivity

**Question.** Does the generator respond to a change in the requested label? A model can respond strongly and still swap two labels, as in Section 2.

### Paired change rate and edit distance

Let $(u_i,v_i)$ be $n$ pairs of outputs where the request differs and the underlying random input is shared within each pair.

$$
\begin{aligned}
n_{\rm changed}&=\sum_i\mathbf{1}[u_i\ne v_i],\\
\text{Change rate}&=n_{\rm changed}/n,\\
\text{Mean edits across all pairs}&=\frac1n\sum_i E(u_i,v_i),\\
\text{Mean edits among changed pairs}&=\frac{\sum_i E(u_i,v_i)}{n_{\rm changed}},\\
\text{Mean normalized change}&=\frac1n\sum_i d_e(u_i,v_i).
\end{aligned}
$$

Edit counts $(0,0,1,4)$ yield a 50% change rate, 1.25 edits per pair and 2.5 per changed pair. A change of one symbol and a change of four count equally in the first score. If every sequence has length four, the mean normalized change is $5/16$.

The changed-only mean is undefined when every pair is identical. Arbitrarily aligning independent samples cannot give a controlled change rate. [AMPHORA example and interpretation](../evaluation-paper-guide.md#amphora--three-different-tests-in-one-figure)

### Between-label distribution gap

If individual pairs are unavailable, compare collections. For labels $a,b$, let $Y_a^{(1)},Y_a^{(2)}$ be independent samples for the same label, and similarly for $b$. Here is one symmetric comparison for a symmetric discrepancy $D$.

$$
\begin{aligned}
D_{\rm between}&=D(Y_a^{(1)},Y_b^{(1)}),\\
D_{\rm within}&=\tfrac12\left[D(Y_a^{(1)},Y_a^{(2)})+D(Y_b^{(1)},Y_b^{(2)})\right],\\
\Delta_{\rm gap}&=D_{\rm between}-D_{\rm within}.
\end{aligned}
$$

A between-label discrepancy of 0.08 and a within-label baseline of 0.03 give an excess of 0.05. This descriptive contrast depends on sample counts and the discrepancy. It says nothing about which label is better matched.

### Ablation or shuffle contrast

For a reported metric $S$, set $\eta=1$ when higher is better and $\eta=-1$ when lower is better. Let $S_{\rm full}$ use the original information and $S_{\rm control}$ use the named intervention.

$$
\Delta_{\rm control}=\eta(S_{\rm full}-S_{\rm control}).
$$

If error rises from 0.12 to 0.18 after shuffling, the full model's advantage is $(-1)(0.12-0.18)=0.06$. Say what was removed or shuffled and at which stage. Retraining with altered information asks a different question from changing an input only at evaluation.

### Internal influence share

If a paper supplies nonnegative attribution magnitudes $a_\ell(t)$ for sources $\ell$ at step $t$, a possible normalization is

$$
w_\ell(t)=\frac{a_\ell(t)}{\sum_h a_h(t)}.
$$

Contributions $(2,3,5)$ give shares $(0.2,0.3,0.5)$. This equation only normalizes supplied magnitudes. The underlying attribution method determines their meaning. The [AMPHORA discussion](../evaluation-paper-guide.md) explains why the reported panels alone are insufficient to recover that estimator.

### Numerical condition adherence

For requested values $r_i$ and comparable reported outcomes $o_i$ expressed on the same scale, use

$$
\operatorname{MAE}_{\rm request}=\frac1n\sum_i|o_i-r_i|.
$$

Absolute gaps of 0, 1 and 2 give 1 unit of mean error. For MIC-conditioned generation, specify units, transformation and handling of bounded measurements. A predicted outcome gives proxy agreement. Without a numerical request there is no numerical adherence score. Ordinary prediction error against known labels is still possible in [Section 6](#6-other-paper-metrics).

## 4. Embedding analysis

Here each row $e_i$ is an **organism embedding** and $g_i$ is a known category such as genus. These scores describe the representation. Evidence that the generator uses it comes from separate output comparisons.

### Cosine similarity

$$
\cos(e_i,e_j)=\frac{e_i^\top e_j}{\|e_i\|_2\|e_j\|_2}.
$$

For nonzero vectors, 1 means the same direction, 0 means perpendicular and $-1$ means opposite. Vectors $(1,2)$ and $(2,4)$ score 1 despite their different lengths. Compare directions within a shared coordinate system.

### Nearest-neighbor purity

Let $\mathcal N_k(i)$ be the $k$ nearest other organisms and $I$ the set of eligible query organisms.

$$
\operatorname{Purity@}k=
\frac1{|I|}\sum_{i\in I}\frac1k\sum_{j\in\mathcal N_k(i)}
\mathbf{1}[g_j=g_i].
$$

If three of four neighbors share the query's genus, that query contributes 0.75. State the distance, tie rule and treatment of organisms whose genus has no other representative. Large categories can give high purity by chance.

### Silhouette coefficient

For each organism let $G_i=\{j:g_j=g_i,\ j\ne i\}$ and $G(h)=\{j:g_j=h\}$. Compare mean distance to its own group with the smallest mean distance to another group.

$$
\begin{aligned}
a_i&=\frac1{|G_i|}\sum_{j\in G_i}d(e_i,e_j),\\
b_i&=\min_{h\ne g_i}\frac1{|G(h)|}\sum_{j\in G(h)}d(e_i,e_j),\\
s_i&=\frac{b_i-a_i}{\max(a_i,b_i)},\qquad
\bar s=\frac1n\sum_i s_i.
\end{aligned}
$$

For $a_i=2$ and $b_i=5$, the silhouette is $0.6$. A negative value means another group is closer on average. Values lie in $[-1,1]$. Use at least two groups. A common convention assigns 0 to singletons and cases with $a_i=b_i=0$. [Rousseeuw, 1987](https://doi.org/10.1016/0377-0427(87)90125-7)

### Representational similarity analysis (RSA)

For the same organisms in the same order, let $A$ and $B$ be distance matrices from two representations. Keep each distinct pair once, excluding the diagonal.

$$
u=(A_{ij})_{i<j},\qquad v=(B_{ij})_{i<j},\qquad
\operatorname{RSA}=\rho_{\rm Spearman}(u,v).
$$

For three organism pairs, distances $(1,2,5)$ and $(2,6,7)$ give RSA of 1 because all ranks agree. The sizes of the gaps have changed. Constant distance lists make this version undefined. See [rank correlation](#rank-correlation) and [Kriegeskorte et al., 2008](https://doi.org/10.3389/neuro.06.004.2008).

### Linear centered kernel alignment (CKA)

Let $U$ and $V$ contain the same $n$ organisms in corresponding rows. The number of features can differ. Subtract each column's mean with $H=I_n-\mathbf{1}\mathbf{1}^\top/n$, where $\mathbf{1}$ is a column of ones. Set $U_0=HU$ and $V_0=HV$.

$$
\operatorname{CKA}=
\frac{\|U_0^\top V_0\|_F^2}
{\|U_0^\top U_0\|_F\,\|V_0^\top V_0\|_F},
\qquad
\|A\|_F=\sqrt{\sum_{i,j}A_{ij}^2}.
$$

The numerator measures shared patterns of variation. The denominator accounts for the size of each representation's own variation. This version lies in $[0,1]$ when defined. Uniform rescaling or rotation of one copy of the same embedding preserves a score of 1. [Kornblith et al., 2019](https://proceedings.mlr.press/v97/kornblith19a.html)

### Effective rank

Let $\sigma_i$ be the singular values of the centered embedding matrix. Turn the strengths of the directions into shares.

$$
p_i=\frac{\sigma_i}{\sum_j\sigma_j},\qquad
r_{\rm eff}=\exp\left(-\sum_{i:p_i>0}p_i\ln p_i\right).
$$

For strengths $(3,1)$, the shares are $(0.75,0.25)$ and $r_{\rm eff}\approx1.75$. Two equal positive strengths give 2. This definition uses singular values directly. Squaring them first measures a different quantity. The range is 1 to ordinary rank for a nonzero matrix. Noise can also increase effective rank. [Roy and Vetterli, 2007](https://zenodo.org/records/40328)

### Probe accuracy and selectivity

A probe $h$ is a separate classifier reading the vectors. Let $g_i$ be the property to recover, and let $z_i$ be a random control label assigned consistently to each identity. Use a separate comparable probe $h_0$ for that control.

$$
\begin{aligned}
A_{\rm property}&=\frac1n\sum_i\mathbf{1}[h(e_i)=g_i],\\
A_{\rm control}&=\frac1n\sum_i\mathbf{1}[h_0(e_i)=z_i],\\
\text{Selectivity}&=A_{\rm property}-A_{\rm control}.
\end{aligned}
$$

Held-out accuracies of 85% and 70% give selectivity of 15 percentage points. A high control score can indicate identity memorization. Classification of previously unseen organisms is a different test from recognizing familiar ones. [Hewitt and Liang, 2019](https://arxiv.org/abs/1909.03368) · [Worked embedding examples](05-representations.md)

PCA, t-SNE, UMAP and attention plots can display patterns. They do not supply a single score for whether a generator used an embedding.

## 5. Comparing models

**Question.** When embedding B replaces A, how large is the difference? Does it depend on the architecture or the labels evaluated?

### Paired gain and baseline gains

For the same evaluation cases, let $S_A$ and $S_B$ be the scores. Keep the sign convention $\eta=+1$ for higher-is-better scores and $\eta=-1$ for lower-is-better scores.

$$
g(B,A)=\eta(S_B-S_A),\qquad
\bar g=\frac1C\sum_{c=1}^C\eta(S_{B,c}-S_{A,c}).
$$

Positive gains favor B. The second expression weights labels equally. If error falls from 0.21 to 0.16, B gains $0.05$. An accuracy increase from 0.70 to 0.75 is also $0.05$, or five percentage points.

For an identifier embedding and a fixed random vector per organism, respectively,

$$
g_{\rm ID}=\eta(S_B-S_{\rm ID}),\qquad
g_{\rm random}=\eta(S_B-S_{\rm random}).
$$

A stable random code can distinguish familiar labels. A small gain over that control leaves open how much the meaningful content contributed.

### Architecture interaction

Use both embeddings on both architectures. Let $S_{h,e}$ denote the score of architecture $h$ using embedding $e$.

$$
g_h=\eta(S_{h,B}-S_{h,A}),\qquad
I=g_1-g_2.
$$

| Architecture | Error with A | Error with B | Gain from B |
|---|---:|---:|---:|
| 1 | 0.24 | 0.16 | 0.08 |
| 2 | 0.22 | 0.19 | 0.03 |

The interaction is $0.08-0.03=0.05$. B improves both architectures, with the larger gain on architecture 1. Comparing only architecture 1 with A against architecture 2 with B cannot separate the two effects.

### Run mean, standard deviation and success rate

For $r$ independent runs with reported scores $S_1,\ldots,S_r$ and $R$ total attempts,

$$
\bar S=\frac1r\sum_iS_i,\qquad
s=\sqrt{\frac{\sum_i(S_i-\bar S)^2}{r-1}},\qquad
p_{\rm success}=\frac{\#\text{ attempts meeting the stated criterion}}{R}.
$$

Scores 0.71, 0.73 and 0.72 give mean 0.72 and sample standard deviation 0.01. If those were the only three successful runs in four attempts, success was 75%. State which runs entered the mean. A sample standard deviation requires at least two scores.

### Paired confidence interval

Suppose $G_1,\ldots,G_K$ are independent evaluation groups shared by A and B. Related records stay together. In bootstrap replicate $b$, draw $K$ group indices with replacement and use that same list $I_b$ for each model. Recompute the full metric for each sampled collection.

$$
g_b^*=\eta\left(S_B(I_b)-S_A(I_b)\right),\qquad
\operatorname{CI}_{95\%}=
\left[Q_{0.025}(g^*),Q_{0.975}(g^*)\right].
$$

The endpoints are percentiles across bootstrap gains. This is a percentile bootstrap interval. For nonlinear metrics such as macro F1, recompute the statistic from the resampled data. Respect the sampling design and define what happens if a class disappears.

An interval of $[0.01,0.05]$ favors B on this scale. An interval of $[-0.04,0.05]$ is compatible with either direction. Resampling evaluation groups alone describes uncertainty for those fitted models. It leaves out variability from retraining. [Paired bootstrap](https://aclanthology.org/W04-3250/) · [Worked example](06-comparisons.md)

### Subgroups and repeated observations

For label group $G$ such as rare or frequent organisms, define the mean paired gain and the difference between groups.

$$
g_G=\frac1{|G|}\sum_{c\in G}g_c,\qquad
\Delta_{\rm subgroup}=g_{\rm rare}-g_{\rm frequent}.
$$

Gains of 0.08 and 0.02 give a gap of 0.06 in favor of rare labels. The same formula applies to unseen versus familiar labels. Declare the subgroup definitions and counts.

For a per-record quantity $v_{ij}$ with $m_i$ records for each of $K$ peptide identities, compare two averages.

$$
\bar v_{\rm records}=\frac{\sum_i\sum_jv_{ij}}{\sum_i m_i},\qquad
\bar v_{\rm identities}=\frac1K\sum_i\frac1{m_i}\sum_jv_{ij}.
$$

The second gives one vote per identity, so repeatedly measured examples cannot dominate solely through their record count.

### Retention and resource use

$$
\operatorname{Retention}=\frac{n_{\rm retained}}{n_{\rm original}}.
$$

Keeping 40 of 100 draws gives 40% retention. A score on the retained subset describes a different collection. Label raw and retained scores separately.

| Quantity | Formula | Interpretation |
|---|---|---|
| Mean time per epoch | $\sum_{e=1}^{E}t_e/E$ | Training time divided by completed epochs |
| GPU-hours | $\sum_{g=1}^{G} t_g/3600$ | Sum of active seconds across GPUs converted to hours |
| Peak device memory | $\max_{g,t} m_g(t)$ | Largest memory use observed on any one device |
| Time for $m$ outputs | $T_m=t_{\rm end}-t_{\rm start}$ | Elapsed time for a fixed output count |
| Throughput | $m/T_m$ | Outputs per unit of time |
| Evaluator cost per item | $T_{\rm check}/n_{\rm checked}$ | Time spent scoring one item on average |

For example, two GPUs used for 30 minutes each consume one GPU-hour. Hardware, batch size, output count and the definition of elapsed time affect the comparison.

## 6. Other paper metrics

### Prediction errors and explained variation

Let $t_i$ be an observed value, $\hat t_i$ a prediction, $e_i=\hat t_i-t_i$ and $\bar t=\sum_i t_i/n$.

$$
\begin{aligned}
\operatorname{MAE}&=\frac1n\sum_i|e_i|,\\
\operatorname{MSE}&=\frac1n\sum_i e_i^2,\\
\operatorname{RMSE}&=\sqrt{\operatorname{MSE}},\\
R^2&=1-\frac{\sum_i e_i^2}{\sum_i(t_i-\bar t)^2}.
\end{aligned}
$$

- **MAE** gives the average absolute miss in the original units.
- **MSE** puts extra weight on large misses and has squared units.
- **RMSE** restores the original units while retaining sensitivity to large errors.
- **Coefficient of determination** $R^2$ compares squared error to always predicting the observed mean. Perfect predictions give 1, the mean baseline gives 0 and worse predictions give negative values. Constant observations make the denominator zero.

For observations $(1,2,3)$ and predictions $(1,2,5)$, MAE is $2/3$, MSE is $4/3$, RMSE is about $1.155$ and $R^2=1-4/2=-1$. The ranking is still perfect.

### Rank correlation

**Spearman's correlation.** Replace observations and predictions with their ranks $u_i$ and $v_i$, using average ranks for ties. Compute the Pearson correlation of those ranks.

$$
\rho_s=
\frac{\sum_i(u_i-\bar u)(v_i-\bar v)}
{\sqrt{\sum_i(u_i-\bar u)^2}\sqrt{\sum_i(v_i-\bar v)^2}}.
$$

**Kendall's $\tau_b$.** Inspect each unordered pair. Let $C$ count pairs ordered the same way, $D$ pairs ordered oppositely, $T$ pairs tied only in the observations and $U$ pairs tied only in the predictions. Pairs tied in both contribute to none of these counts.

$$
\tau_b=\frac{C-D}{\sqrt{(C+D+T)(C+D+U)}}.
$$

Both lie in $[-1,1]$ when defined. With three concordant pairs, no discordance and no ties, $\tau_b=1$. Constant inputs can leave these scores undefined. Ranking can agree even when predictions have large systematic errors.

### Sequence entropy

For symbol frequencies $p_a$, let $\mathcal A$ denote the alphabet.

$$
H=-\sum_{a:p_a>0}p_a\log_2 p_a,\qquad
0\le H\le\log_2|\mathcal A|.
$$

One symbol gives 0 bits. Two equally frequent symbols give 1 bit. This says how diverse individual symbols are. Reordering them preserves the score. Computing entropy on pooled frequencies and averaging per-sequence entropies answer different questions.

### Loss, perplexity and pseudo-perplexity

**Mean loss.** If a model defines a per-example loss $\ell_i$, its arithmetic mean is $\mathcal L=n^{-1}\sum_i\ell_i$. The definition of $\ell_i$ depends on the objective. Unrelated model families may report losses on different scales.

**Autoregressive cross-entropy and perplexity.** For $L$ scored tokens, $s_{<t}$ denotes the tokens before position $t$. Using natural logs,

$$
\mathcal L_{\rm NLL}=-\frac1L\sum_{t=1}^L\ln p(s_t\mid s_{<t}),
\qquad
\operatorname{PPL}=\exp(\mathcal L_{\rm NLL}).
$$

If every observed token has probability $1/4$, the loss is $\ln 4$ and perplexity is 4. A higher probability for the observed tokens gives a lower perplexity.

**Masked pseudo-perplexity.** Let $s_{\setminus t}$ denote the sequence with position $t$ masked. The evaluator can use context on both sides.

$$
\operatorname{PPPL}=
\exp\left(-\frac1L\sum_{t=1}^L\ln p(s_t\mid s_{\setminus t})\right).
$$

This uses a different conditional probability at each position. It does not give an autoregressive sequence likelihood. Keep tokenization, scoring model and averaging convention comparable. [Salazar et al., 2020](https://aclanthology.org/2020.acl-main.240/)

### BLEU

For candidate $j$, let $c_j(g)$ count occurrences of an $r$-gram $g$ and $m_j(g)$ be the largest count of that pattern in any one of its paired references. Clip the candidate count to the reference maximum before summing.

$$
p_r=\frac{\sum_j\sum_g\min(c_j(g),m_j(g))}
{\sum_j\sum_g c_j(g)}.
$$

If a candidate repeats a pattern five times but the most any paired reference uses it is twice, only two occurrences earn credit. For total candidate length $L>0$ and effective total reference length $R$ obtained by summing the closest reference lengths,

$$
\operatorname{BP}=\min(1,\exp(1-R/L)),\qquad
\operatorname{BLEU}=\operatorname{BP}\exp\left(\sum_{r=1}^{q} w_r\ln p_r\right).
$$

The weights are nonnegative and sum to 1. BP penalizes overly short candidates. If $p_1=0.8$, $p_2=0.45$, weights are equal and $\operatorname{BP}=1$, BLEU is $\sqrt{0.8\times0.45}=0.60$. A zero precision at a positively weighted order gives zero without smoothing. State the smoothing and short-sequence rules. Without meaningful paired references, overlap can be hard to interpret. [Papineni et al., 2002](https://aclanthology.org/P02-1040/)

### External predictor summaries

Let $a_j$ be a score supplied by a named evaluator. For an evaluator whose positive decision is $a_j\ge\tau$, summarize the fraction of positive decisions and the empirical score distribution.

$$
p_+=\frac1m\sum_j\mathbf{1}[a_j\ge\tau],\qquad
F_a(z)=\frac1m\sum_j\mathbf{1}[a_j\le z].
$$

Two collections can have the same positive fraction while their scores cluster very differently around the cutoff. Report the evaluator's definition of positive. Its assignments alone cannot establish experimental outcomes.

### Structure summaries

These are summaries of supplied structural scores. Contact definitions and archive comparisons vary across papers. The formulas below state explicit example conventions.

**Mean predicted local confidence.** Given per-residue pLDDT values $p_i$ on a 0–100 scale for a predicted structure with $L$ residues,

$$
\overline{\operatorname{pLDDT}}=\frac1L\sum_i p_i.
$$

Scores $(60,80,100)$ average to 80. A high mean can conceal a low-confidence region. This summarizes the predictor's local confidence. [EMBL-EBI explanation](https://www.ebi.ac.uk/training/online/courses/alphafold/inputs-and-outputs/evaluating-alphafolds-predicted-structures-using-confidence-scores/plddt-understanding-local-confidence/)

**Contact density.** If a paper supplies a contact indicator $A_{ij}$ and a set $\mathcal P$ of eligible unordered pairs, the contact fraction is

$$
D_{\rm contact}=\frac{\sum_{(i,j)\in\mathcal P}A_{ij}}{|\mathcal P|}.
$$

A report of 12 contacts among 60 eligible pairs gives 0.20. Some studies divide by sequence length instead, yielding contacts per residue. The denominator determines the interpretation.

**Fold novelty.** Let $b_j$ be the highest reported structural similarity of output $j$ to an archive, on a scale where 1 means identical and 0 means maximally dissimilar. Two possible summaries are

$$
\text{Mean dissimilarity}=\frac1m\sum_j(1-b_j),\qquad
\text{Fraction below }\tau=\frac1m\sum_j\mathbf{1}[b_j<\tau].
$$

One measures degree of difference and the other counts cases meeting a declared criterion. Both depend on the archive and comparison method. A low similarity alone cannot establish that a predicted structure is a new fold.

[Back to the short list](all-metrics.md) · [Paper-by-paper guide](../evaluation-paper-guide.md) · [Worked model comparison](../evaluation-walkthrough.md)
