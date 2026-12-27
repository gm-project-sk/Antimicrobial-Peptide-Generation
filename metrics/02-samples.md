[All lessons](../metrics.md)

# Are the samples valid, varied and new?

Imagine a generator that writes four-digit strings. It produces a different string on every attempt. That sounds encouraging until you discover that every string came straight from the training set. **Repetition within the output and copying from training are separate questions.**

Use the same five attempts throughout this lesson. Each attempt is called a *draw*. Keep the draws in their original order, including repeats.

| Draw | Output | Exactly four digits? | Seen in training? |
|---|---|---|---|
| 1 | 1111 | Yes | Yes |
| 2 | 1112 | Yes | No |
| 3 | 1112 | Yes | No |
| 4 | 9999 | Yes | No |
| 5 | X | No | Excluded from the copying check |

The training set $T$ contains **1111** and **3333**. We have $N=5$ attempts and $n=4$ valid draws. Write $G=(g_1,\ldots,g_n)$ for the ordered list of valid draws. Here $g_2$ and $g_3$ are two draws of the same string.

## Format validity

A model can have 100% unique outputs just by printing a different error message each time. How many of its attempts actually produce something we can use?

**Inputs.** Use the raw attempts and a precise acceptance rule. Our rule accepts exactly four decimal digits. A leading zero is allowed.

1. Check every attempt against the rule before discarding any output.
2. Count how many pass. The first four strings pass and X fails.
3. Divide the number that pass by the total number attempted.

$$
\mathrm{Validity}=\frac{n}{N}=\frac45=0.80
$$

**Reading the result.** Validity ranges from 0 to 1. Higher means fewer failed attempts. Here 80% pass. A generator restricted to four digits by construction will always score 100%, even if it prints **0000** every time.

If there were no attempts, validity is undefined. If every attempt failed, validity is zero and all the remaining scores in this lesson are undefined.

## Uniqueness

All four accepted strings look valid. How many different strings did we actually get?

**Input.** Use $G$, including duplicates.

1. List the different strings once each. We have **1111**, **1112** and **9999**.
2. Call the number of distinct strings $u$. Here $u=3$.
3. Divide $u$ by the original number of valid draws.

$$
\mathrm{Uniqueness}=\frac{u}{n}=\frac34=0.75
$$

**Reading the result.** For $n$ valid draws, uniqueness ranges from $1/n$ to 1. Higher means less exact repetition. A score of 75% here means three distinct strings among four draws. Only two draws occur exactly once, which answers a different question.

Uniqueness depends on sample size. Even a good generator can eventually repeat itself. Compare equal numbers of valid draws and report how many attempts each model needed.

## Exact novelty and training hits

A generator that returns **1111** and **3333** once each gets perfect uniqueness. Both strings occur in training. How often does the generator produce something it has never seen there?

**Inputs.** Compare each valid draw in $G$ with the full training set $T$, across all labels. Decide what makes two outputs identical. Here every digit must match.

1. Mark each draw that appears in $T$. Only **1111** matches.
2. Count those matches as $h$, the number of exact training hits. We have $h=1$.
3. Divide the hits and the remaining draws separately by $n$.

$$
\mathrm{HitRate}=\frac{h}{n}=\frac14=0.25
$$

$$
\mathrm{ExactNovelty}=\frac{n-h}{n}=\frac{4-1}{4}=0.75
$$

**Reading the result.** Both rates range from 0 to 1 and sum to 1. Higher novelty means fewer exact training hits. Both occurrences of **1112** count as novel. Counting each distinct output once instead would give $2/3$ novelty. State which denominator you use.

The identical scores for novelty and uniqueness here are a coincidence. Even a single changed digit earns full credit for exact novelty.

## Internal diversity through pairwise edit distance

Consider **1111**, **1112** and **1113**. All are distinct, but only the last digit varies. How far apart are the generated strings on average?

**Input.** Use at least two valid draws from $G$. The training set plays no role in this comparison.

1. Take two strings $x$ and $y$. Find the smallest number of single-digit insertions, deletions and substitutions needed to turn one into the other. Call this count $L(x,y)$, the [Levenshtein edit distance](https://computingbiology.github.io/docs/wagner1974.pdf).
2. Divide by the length of the longer string. Write $|x|$ for the number of digits in $x$. We call the result $d(x,y)$.

$$
d(x,y)=\frac{L(x,y)}{\max(|x|,|y|)}
$$

For **1111** and **1112**, one substitution suffices, so $d=1/4=0.25$. The two copies of **1112** have distance zero.

3. Compare every pair of draw positions $i$ and $j$ once. Requiring $i<j$ avoids comparing a draw with itself or counting a pair twice.
4. Divide the total distance by the number of pairs, $n(n-1)/2$. Here we have $4\times3/2=6$ pairs.

| Draw positions | 1 and 2 | 1 and 3 | 1 and 4 | 2 and 3 | 2 and 4 | 3 and 4 |
|---|---:|---:|---:|---:|---:|---:|
| Distance | 0.25 | 0.25 | 1 | 0 | 1 | 1 |

$$
\mathrm{Diversity}(G)=\frac{\sum_{i<j}d(g_i,g_j)}{n(n-1)/2}
=\frac{0.25+0.25+1+0+1+1}{6}\approx0.583
$$

**Reading the result.** Both the pair distance and its average range from 0 to 1. Higher means greater separation. One unusual draw, **9999**, accounts for three of the six distances and most of their sum. Check whether a few outliers drive the average.

## Distance to the nearest training example

The output **1112** counts as novel even though it differs from **1111** by one digit. How close is each draw to anything in training?

**Inputs.** Use $G$, a nonempty training set $T$ and the same distance $d$ as above.

1. For each draw $g_i$, calculate its distance to each training string $t$ in $T$.
2. Keep the smallest distance in each row. Denote it by $m_i$.

$$
m_i=\min_{t\in T}d(g_i,t)
$$

| Draw | To 1111 | To 3333 | Nearest distance |
|---|---:|---:|---:|
| 1111 | 0 | 1 | 0 |
| 1112 | 0.25 | 1 | 0.25 |
| 1112 | 0.25 | 1 | 0.25 |
| 9999 | 1 | 1 | 1 |

3. Sort the nearest distances. For four draws, average the middle two to get the median, $(0.25+0.25)/2=0.25$.

**Reading the result.** Each distance ranges from 0 to 1. Zero means an exact hit. Higher values mean greater separation from training. A high median can hide a few exact copies. A very distant output can also be nonsense.

## Near-copy rate

The median gives a typical distance. How often do we see an output within a small distance of training?

**Inputs.** Use the nearest distances $m_i$ and a declared cutoff $\tau$. Here $\tau=0.25$ allows up to one edit for these four-digit strings.

1. Count the distances at or below the cutoff. Call this count $a$. The values $0,0.25,0.25$ qualify.
2. Count the positive distances at or below the cutoff. Call this count $b$. Only $0.25,0.25$ qualify.
3. Divide each count by all $n$ valid draws.

$$
\mathrm{IncludingExact}=\frac{a}{n}=\frac34=0.75
$$

$$
\mathrm{ExcludingExact}=\frac{b}{n}=\frac24=0.50
$$

**Reading the result.** Both rates range from 0 to 1. Lower means fewer close matches under the chosen rule. The second rate can fall if near copies become exact copies, so always show the exact hit rate too. The cutoff matters. At $\tau=0.20$, only the exact hit qualifies. Proximity alone cannot establish that the model memorized a sample.

## Vendi score

Three distinct strings appear in four draws, but one string appears twice. How many **equally common, mutually distinct** strings would give the same effective diversity?

**Inputs.** Use $G$ and a similarity rule. For this example, identical strings have similarity 1 and different strings have similarity 0. The [Vendi score paper](https://arxiv.org/abs/2210.02410) also permits graded similarities.

1. Build a square table $K$ with one row and column per valid draw. Entry $K_{ij}$ is the similarity of $g_i$ and $g_j$. The two middle rows match because draws 2 and 3 are identical.

$$
K=\begin{pmatrix}
1&0&0&0\\
0&1&1&0\\
0&1&1&0\\
0&0&0&1
\end{pmatrix}
$$

2. Divide $K$ by $n$. The eigenvalues $\lambda_i$ of $K/n$ give the weights carried by independent directions in the similarity table. These weights sum to 1. For exact matches, there is a shortcut. Count how often each distinct string occurs and divide by $n$. The three distinct strings give weights $1/4,2/4,1/4$. The fourth weight is zero because one row duplicates another.
3. Compute the entropy $H$ of those weights using the natural logarithm $\ln$. Entropy measures how evenly the weight is spread. A zero weight contributes zero. Raise $e\approx2.718$ to the power $H$ to express diversity as an effective count.

$$
H=-\sum_{\lambda_i>0}\lambda_i\ln\lambda_i
=-\left(2\times0.25\ln0.25+0.5\ln0.5\right)\approx1.040
$$

$$
\mathrm{Vendi}(G)=e^H\approx2.83
$$

**Reading the result.** The score ranges from 1 to $n$. Higher means more effective variety. Three equally common, distinct strings would score 3. Our repeated draw reduces this to 2.83.

Under this exact-match rule **1112** is as different from **1111** as **9999** is. Graded similarities change what the score measures. They must give a symmetric, positive semidefinite matrix with ones on the diagonal, meaning its eigenvalues are nonnegative and every string matches itself perfectly.

## What can we conclude about the five draws?

Four outputs passed the format rule. Three of those four were absent from training, yet three were within one edit of a training string. **Both findings are true** because the two copies of **1112** count toward both totals. The scores describe repetition and resemblance. Judging whether the outputs match a requested label requires a separate comparison.

[Next lesson on distributions](03-distributions.md) · [All lessons](../metrics.md)
