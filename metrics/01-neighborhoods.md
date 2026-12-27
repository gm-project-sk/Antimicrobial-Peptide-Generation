[All lessons](../metrics.md)

# How can Recall be 100% when the model misses half the data?

[Precision](#generative-precision) · [Recall](#generative-recall) · [Coverage](#coverage) · [Density](#density)

Imagine a collection with two distinct groups. Your generator reproduces the first group, completely misses the second and produces one strange outlier. Four metrics applied to those same outputs give four different answers.

**Generative Precision and Recall** here mean the nearest-neighbor measures in [Kynkäänniemi et al., 2019, Section 2](https://proceedings.neurips.cc/paper/2019/file/0234c510bc6d908b28c70ff313743079-Paper.pdf). [Naeem et al., 2020, Figure 1 and Section 3](https://proceedings.mlr.press/v119/naeem20a/naeem20a.pdf#page=3) analyzed their failure cases and proposed **Density and Coverage**. Together the four are often called PRDC. The similarly named [classification scores](04-conditions.md#per-class-precision-and-recall) count label decisions.

## What we are given

Suppose every object has a position in the **same** feature space. Usually each position has many coordinates. One dimension lets us do everything by hand.

- Four real reference points $X=(0,2,10,12)$. Their number is $N=4$.
- Three generated points $Y=(0.5,1.5,30)$. Their number is $M=3$.
- $k=1$. Each point looks for its nearest **other** point in its own collection.

Picture a number line. Two generated points sit between 0 and 2. There is no generated point anywhere near 10 or 12. The remaining generated point is far away at 30.

### What is a neighborhood?

Place the tip of a compass at a point. Open the compass until it reaches the $k$-th nearest other point in the same collection. That distance is the radius. Everything inside that radius belongs to the neighborhood. In one dimension the neighborhood is an interval, in two dimensions a filled disk, and in many dimensions a ball.

Write $r_k^X(x_i)$ for the radius of real point $x_i$ computed using the other real points. The distances from 2 to the other real points are 2, 8 and 10. The nearest distance is 2. If we chose the second neighbor, the radius would be 8.

In the formulas, $d(x,y)=\lVert x-y\rVert_2$ is ordinary Euclidean distance, which becomes $|x-y|$ on the number line. The symbol $\mathbf{1}[\cdot]$ gives 1 for a true statement and 0 otherwise. The symbol $\exists$ means “there is at least one.”

### Build the four real neighborhoods once

| Center | Nearest other real point | Radius | Interval | Generated points inside |
|---:|---:|---:|---|---|
| 0 | 2 | 2 | $(-2,2)$ | 0.5 and 1.5 |
| 2 | 0 | 2 | $(0,4)$ | 0.5 and 1.5 |
| 10 | 12 | 2 | $(8,12)$ | None |
| 12 | 10 | 2 | $(10,14)$ | None |

We use a strict $<$ comparison, as in the [authors' PRDC implementation, lines 70–87](https://github.com/clovaai/generative-evaluation-prdc/blob/master/prdc/prdc.py#L70-L87). Using $\leq$ instead includes the boundary. All four main scores below are the same under either convention. At the end we will see a case where it matters.

## Generative Precision

**What fraction of the generated outputs look locally familiar?** Precision takes a generated point and asks whether it is inside *any* real neighborhood. It ranges from **0 to 1**. Higher means more generated points pass this local resemblance test.

**Why ask this?** A generator can produce a very diverse collection by scattering points across empty parts of the space. Counting how many different things it produced would reward that behavior. Precision checks where they landed.

### Step by step

1. Use the four real neighborhoods above.
2. Visit each **generated** point once. The point 0.5 is in two real neighborhoods, so it earns 1. The point 1.5 also earns 1. The point 30 is in none and earns 0.
3. Divide by the number of **generated points**, which is three.

$$
\operatorname{Precision}
=\frac{1}{M}\sum_{j=1}^{M}
\mathbf{1}\!\left[\exists\,i\ \text{with}\ d(y_j,x_i)<r_k^X(x_i)\right]
=\frac{1+1+0}{3}=\frac23.
$$

**Interpretation.** About 67% of the outputs landed in a region supported by the reference. Landing in two real neighborhoods earns exactly as much credit as landing in one.

**Where it fails.** If every output were between 0 and 2, Precision would reach 1 even though the group around 10 and 12 was entirely missing. An isolated real point can also have a very large radius. Precision treats membership in that one large neighborhood as sufficient evidence.

## Generative Recall

**What fraction of the real examples lie inside the neighborhoods formed by the generator?** Recall ranges from **0 to 1**. Higher means more reference points are included in the generator's estimated region.

**Why introduce it?** The generator that only reproduces the first group can have perfect Precision. To find what it missed, start counting real points. In this version of Recall, the generated points set the radii.

### Step by step

1. Build the neighborhoods of the **generated** points using other generated points.

| Center | Nearest other generated point | Radius | Interval | Real points inside |
|---:|---:|---:|---|---|
| 0.5 | 1.5 | 1 | $(-0.5,1.5)$ | 0 |
| 1.5 | 0.5 | 1 | $(0.5,2.5)$ | 2 |
| 30 | 1.5 | 28.5 | $(1.5,58.5)$ | 2, 10 and 12 |

2. Visit each **real** point. The points 0 and 2 pass. So do 10 and 12, because both sit within the enormous interval centered at 30.
3. Divide by the four real points. Count 2 once even though it lies in two generated intervals.

$$
\operatorname{Recall}
=\frac{1}{N}\sum_{i=1}^{N}
\mathbf{1}\!\left[\exists\,j\ \text{with}\ d(x_i,y_j)<r_k^Y(y_j)\right]
=\frac{1+1+1+1}{4}=1.
$$

**Why this is misleading.** The nearest generated point to 10 is 1.5, a distance of 8.5. The real point at 10 has a neighbor only 2 units away. Yet Recall gives the generator full credit for 10. The generated outlier defined such a large neighborhood that it included a region the model never sampled.

This is a possible failure of the geometric estimate. Randomly scattered outputs do not always get high Recall.

## Coverage

**What fraction of the real examples have a generated neighbor close by, using the real data to define “close”?** Coverage ranges from **0 to 1**. Higher means more reference neighborhoods have been reached at the stated sample count and $k$.

**What changes from Recall?** We still give each real point one vote. This time the real point decides how close a generated neighbor must be. The position of the outlier at 30 can no longer enlarge the acceptance radius around 10.

### Step by step

1. Return to the real neighborhoods. For these four points the radius is 2 in every case.
2. For each real point, find its **closest generated point**. If even the closest one is outside the radius, all the others must be outside too.

| Real center | Closest generated point | Distance | Inside radius 2? |
|---:|---:|---:|---|
| 0 | 0.5 | 0.5 | Yes |
| 2 | 1.5 | 0.5 | Yes |
| 10 | 1.5 | 8.5 | No |
| 12 | 1.5 | 10.5 | No |

3. Count the two successful reference points and divide by all four.

$$
\operatorname{Coverage}
=\frac{1}{N}\sum_{i=1}^{N}
\mathbf{1}\!\left[\min_{1\le j\le M} d(x_i,y_j)<r_k^X(x_i)\right]
=\frac{1+1+0+0}{4}=0.5.
$$

**Interpretation.** The model reached half the reference neighborhoods. In this example the neighborhoods divide equally between the two groups. If 99 of 100 real points came from the first group, a model missing the entire second group could still cover 99% of the points. Coverage gives each reference point a vote, regardless of how many groups there are.

### What Coverage fixes and what it cannot fix

Coverage avoids the particular failure caused by an oversized **generated** neighborhood. It remains sensitive to the real reference, distance measure, duplicates, sample counts and $k$. A very isolated reference point may have a huge neighborhood of its own.

One generated point can also touch several real neighborhoods. In the example, 0.5 alone already touches the first two. Adding generated points while keeping the same reference and radii can never reduce Coverage.

**A useful surprise.** Even a perfect distributional match need not yield Coverage of 1. [Naeem et al., Lemma 2](https://proceedings.mlr.press/v119/naeem20a/naeem20a.pdf#page=4) show that for two independent samples from the same distribution, with no distance ties and equal sample counts growing large at fixed $k$, expected Coverage tends to $1-2^{-k}$. It is about 50% for $k=1$ and 87.5% for $k=3$. Those are illustrative expectations under specific assumptions. A score by itself has no universal pass mark.

## Density

**How many real neighborhoods support each generated point?** [Naeem et al., Equation 4](https://proceedings.mlr.press/v119/naeem20a/naeem20a.pdf#page=4) use this count to distinguish a point inside one unusually broad neighborhood from one supported by many neighbors. Density is nonnegative and **can exceed 1**. A higher number means more overlapping local support, and extreme concentration can also cause that.

**Why Precision misses this.** A point inside one neighborhood gets the same Precision credit as a point inside ten. Density keeps the count. It divides by $k$ because increasing $k$ generally makes the real neighborhoods larger.

### Step by step

1. Keep the four real neighborhoods used for Precision and Coverage.
2. For each generated point count **all** real neighborhoods containing it. The counts for 0.5, 1.5 and 30 are 2, 2 and 0.
3. Average those counts across the three generated points, then divide by $k=1$.

$$
\operatorname{Density}
=\frac{1}{kM}\sum_{j=1}^{M}\sum_{i=1}^{N}
\mathbf{1}\!\left[d(y_j,x_i)<r_k^X(x_i)\right]
=\frac{2+2+0}{1\cdot3}=\frac43.
$$

**Interpretation.** Density is 1.33, a normalized count. It is not a 133% success rate. Under the independent, matched-distribution, no-ties assumptions, expected Density is 1. A value above 1 can result from repeatedly sampling a region where many real neighborhoods overlap.

**Where it fails.** Move the generated point at 30 to 1. The counts become 2, 2 and 2. Density rises to 2. Precision rises to 1. Coverage remains 0.5. The generator has become more concentrated in the one region it already represented.

## One table connects three of the scores

Place one check mark whenever a generated point falls inside a real neighborhood. Each row below is a real neighborhood and each column is a generated point.

| Real center | 0.5 | 1.5 | 30 |
|---|---:|---:|---:|
| 0 | 1 | 1 | 0 |
| 2 | 1 | 1 | 0 |
| 10 | 0 | 0 | 0 |
| 12 | 0 | 0 | 0 |

- **Precision** asks how many columns contain a 1. Two of three.
- **Coverage** asks how many rows contain a 1. Two of four.
- **Density** adds every 1 and divides by $kM$. Four divided by three.
- **Recall** needs a different table because each distance is compared with the generated point's radius. All four real points pass that test here.

### What happens on the boundary?

Revisit the example where we moved 30 to 1. The three generated positions are now $0.5,1,1.5$. Each one's nearest other neighbor is exactly 0.5 away. For Recall, the real points 0 and 2 land exactly on the outer boundaries of the generated neighborhoods.

- With the authors' strict test $d<r$, neither boundary counts. Recall is $0/4=0$.
- With a closed ball $d\leq r$, both boundaries count. Recall is $2/4=0.5$.

We changed only the boundary convention. This difference matters especially for rounded coordinates, discrete distances and repeated points with radius zero. With too few points to find a $k$-th other neighbor, the corresponding neighborhood is undefined.

[Next lesson on individual samples](02-samples.md) · [Compare whole distributions](03-distributions.md) · [Return to the index](../metrics.md)
