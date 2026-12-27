[All lessons](../metrics.md)

# What can we read from an embedding?

An **embedding** is a list of numbers representing an object. Imagine that six animation studios each have an embedding just one number long. We can draw the entire collection on a line. The letters identify studios and the city names are labels we know independently.

| Studio | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Position | 0 | 1 | 4 | 5 | 8 | 9 |
| City | North | North | South | South | North | North |

Every studio's closest neighbor comes from the same city. Yet the North studios sit at opposite ends of the line. **How well does this embedding capture which city a studio belongs to?** The first two scores give very different answers.

## Nearest-neighbor purity

**If I know the city of the closest other studio, how often can I guess this studio's city?**

The average position is 4.5 for both cities. A comparison of city averages would miss all three close pairs. [Neighborhood hit](https://journals.sagepub.com/doi/abs/10.1177/1473871617713337) checks local agreement. Here we use one neighbor.

1. For each studio, measure the absolute difference between its position and every other position. Exclude the studio itself. A's distances to B through F are 1, 4, 5, 8 and 9.
2. Find the smallest distance. A chooses B, B chooses A, and the remaining pairs are C with D and E with F.
3. Give studio $i$ a score $h_i$ of 1 for a city match and 0 otherwise. Average over all $n$ studios. For a tie, we would average the scores of the tied neighbors.

$$
P=\frac{1}{n}\sum_{i=1}^{n}h_i
=\frac{1+1+1+1+1+1}{6}=1.
$$

Purity ranges from 0 to 1. Higher means more local matches. The chance of a match depends on the city counts. If A picked another studio at random, three of its five choices would match. For C, only one of five would match.

Even **100% purity** leaves open how far A is from the other North studios beyond B.

## Silhouette

**Is a studio closer on average to its own city than to the closest competing city?**

The nearest neighbor decides the entire purity score for A. [Rousseeuw's silhouette](https://doi.org/10.1016/0377-0427(87)90125-7) also gives E and F a say.

1. Let $a_i$ be studio $i$'s mean distance to all *other* studios in its city. For A, the distances to B, E and F give $(1+8+9)/3=6$.
2. Find its mean distance to each other city. Keep the smallest of those means as $b_i$. South is the only alternative for A, so $b_A=(4+5)/2=4.5$.
3. Subtract the within-city mean from the competing mean. Divide by the larger mean so changing the unit of distance leaves the result unchanged.

$$
s_i=\frac{b_i-a_i}{\max(a_i,b_i)},\qquad
s_A=\frac{4.5-6}{6}=-0.25.
$$

The range is −1 to 1. A score near 1 means strong separation. Zero means a tie between the averages, and a score near −1 means the competing city is much closer. By convention a studio alone in its city receives zero. A tie at zero distance also receives zero.

| Studios | $a_i$ | $b_i$ | $s_i$ |
|---|---|---|---|
| A and F | 6 | 4.5 | −0.25 |
| B and E | $16/3$ | 3.5 | −0.34375 |
| C and D | 1 | 4 | 0.75 |

Each row represents two studios. The overall mean is

$$
\bar s=\frac{2(-0.25-0.34375+0.75)}{6}\approx 0.052.
$$

The positive scores for South nearly cancel the negative scores for North. **The closest neighbor always gives the right city, yet North occupies two separate pockets.** Even a high mean can hide a poorly separated minority group.

## Cosine similarity

**Do two arrows point in the same direction, regardless of their lengths?**

Imagine another embedding records counts of circles and squares in a studio's drawings. Compare $x=(1,0)$ with $y=(3,4)$ and $z=(2,0)$. Only $x$ and $z$ contain circles exclusively.

1. Calculate a **dot product** by multiplying matching counts and adding. We get $x\cdot y=3$ and $x\cdot z=2$. The larger collection wins even though its mix differs.
2. Find each arrow's length by taking the square root of the sum of squared entries. The lengths are $\lVert x\rVert=1$, $\lVert y\rVert=\sqrt{9+16}=5$ and $\lVert z\rVert=2$.
3. Divide each dot product by the two lengths. For any nonzero vectors $u$ and $v$ in the same coordinate system,

$$
\cos(u,v)=\frac{u\cdot v}{\lVert u\rVert\lVert v\rVert},
\qquad
\cos(x,y)=\frac{3}{5}=0.6,\quad
\cos(x,z)=\frac{2}{2}=1.
$$

Cosine ranges from −1 for opposite directions through 0 for a right angle to 1 for identical directions. Nonnegative counts only reach 0 through 1. A zero vector has no direction.

The perfect score for $x$ and $z$ conceals a twofold difference in output volume. For learned coordinates, the interpretation of the angle itself can be uncertain, as [Steck and colleagues](https://arxiv.org/pdf/2403.05440) illustrate.

## Rank-based representational similarity analysis (RSA)

**Do two embeddings agree on which pairs are closest and which are farthest apart?**

A single cosine compares two arrows in one coordinate system. What if the second embedding uses entirely different coordinates? [Representational similarity analysis](https://doi.org/10.3389/neuro.06.004.2008) compares the relationships among the same objects. Its rank-based version keeps the order of distances.

1. Take A, B and C at positions $(0,1,4)$ in the original embedding. A second embedding puts them at $(0,3,4)$. List each pair once, in the same order for both.
2. Rank distances within each list from smallest to largest. Tied distances share the average of their ranks.
3. Subtract each list's mean rank, here 2, from every rank. Call the resulting lists $r$ and $q$.

| Pair | First distance | Second distance | First rank | Second rank |
|---|---|---|---|---|
| AB | 1 | 3 | 1 | 2 |
| AC | 4 | 4 | 3 | 3 |
| BC | 3 | 1 | 2 | 1 |

We obtain $r=(-1,1,0)$ and $q=(0,1,-1)$. Spearman's rank correlation is the cosine of these centered ranks.

$$
\rho=\frac{r\cdot q}{\lVert r\rVert\lVert q\rVert}
=\frac{0+1+0}{\sqrt{2}\sqrt{2}}=0.5.
$$

Both maps place AC farthest apart. They disagree about B's closest neighbor. The score ranges from −1 for reversed rankings to 1 for matching rankings. Zero indicates no overall rank correlation. If every distance in one list ties, the correlation is undefined.

Even a score of 1 allows the actual distances to change dramatically. Three pairs sharing just three studios also provide very little independent evidence.

## Linear centered kernel alignment (CKA)

**How similar are the two arrangements when the sizes of the gaps matter too?**

RSA discards gap sizes. [Linear CKA](https://proceedings.mlr.press/v97/kornblith19a.html) compares which studios vary together around the center of each map. One way to picture it is to draw arrows from each map's center and compare the tables of pairwise dot products.

1. Keep the same three studios in the same order. Subtract the mean from each column of each embedding. The two means are $5/3$ and $7/3$.
2. Multiply the centered coordinates by 3 to clear fractions. Uniform rescaling cancels out of CKA. Our two single columns are now $X=(-5,-2,7)^\top$ and $Y=(-7,2,5)^\top$.
3. Take each column's dot product with the other column and with itself. We get $X^\top Y=35-4+35=66$ and $X^\top X=Y^\top Y=78$. Square the first number and divide by the product of the other two.

$$
\mathrm{CKA}(X,Y)=
\frac{\lVert X^\top Y\rVert_F^2}
{\lVert X^\top X\rVert_F\lVert Y^\top Y\rVert_F}
=\frac{66^2}{78^2}\approx0.716.
$$

For several columns, $X^\top Y$ is the table of dot products between every column in $X$ and every column in $Y$. The superscript $\top$ means transpose. The Frobenius norm $\lVert\cdot\rVert_F$ takes the square root of the sum of squared table entries. For one entry it gives the absolute value.

This version ranges from 0 to 1, with larger values indicating greater agreement. It is undefined when either centered table is all zeros. Rotating a whole map leaves CKA unchanged. Even perfect agreement cannot tell us whether either map captures city, since the calculation never saw the city labels.

## Effective rank

**How many independent directions carry most of the variation?**

Counting columns can be misleading. A hundred copies of one column still describe one direction. Ordinary matrix rank counts independent directions, but even a tiny amount of variation in a new direction adds a full unit. [Roy and Vetterli's effective rank](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2007/Papers/a5p-h05.pdf) gives stronger directions more weight.

1. Imagine four studios at $(-3,0)$, $(3,0)$, $(0,-1)$ and $(0,1)$. Both column means are already zero.
2. The **singular values** $\sigma_i$ measure the strengths of perpendicular directions of variation. Here the columns are perpendicular because their dot product is zero. Their lengths give the singular values directly, $\sqrt{18}$ and $\sqrt{2}$.
3. Divide each positive singular value by their sum. The strengths have ratio 3 to 1, giving shares $p_1=0.75$ and $p_2=0.25$.
4. Convert the shares into the equivalent number of equally strong directions. Here $\ln$ is the natural logarithm and $\exp$ reverses it.

$$
p_i=\frac{\sigma_i}{\sum_j\sigma_j},\qquad
r_{\mathrm{eff}}=\exp\left(-\sum_i p_i\ln p_i\right)
$$

$$
r_{\mathrm{eff}}=\exp(-0.75\ln 0.75-0.25\ln 0.25)\approx1.755.
$$

For a nonzero table, effective rank ranges from 1 to ordinary rank. Equal strengths here would give 2. A higher value means the variation is more evenly spread. Random noise can also spread across many directions. If centering leaves only zeros, there is no variation to summarize and the shares are undefined.

## Probe selectivity

**How much easier is it to read a real property from the vectors than an arbitrary label?**

A **probe** is a separate classifier that reads an embedding and guesses a label. High accuracy can be misleading if the same studios recur. Recognizing each studio could be enough to recall any fixed label assigned to it.

1. Suppose we have probe results on six new drawings, one from each familiar studio. The city probe gets five of six correct.
2. A control task gives every studio a random city label that stays the same across its drawings. Suppose the two South labels now belong to B and F. Every drawing from B counts as South, even though B is really in North. A second probe of the same kind gets four of six control labels correct.
3. Subtract control accuracy $A_{\mathrm{control}}$ from real city accuracy $A_{\mathrm{city}}$, following [Hewitt and Liang](https://aclanthology.org/D19-1275/).

$$
S=A_{\mathrm{city}}-A_{\mathrm{control}}
=\frac{5}{6}-\frac{4}{6}=\frac{1}{6}\approx0.167.
$$

Selectivity ranges from −1 to 1. A larger positive value means a bigger advantage for the real property. Here the apparent **16.7 percentage point** advantage amounts to one extra correct drawing. The control score alone could come from guessing North every time.

Even high selectivity leaves two questions open. Can the probe identify the city of an unfamiliar studio? Does the original model actually use the city when making a decision? These scores tell us only what the probes recovered on these drawings.

[Next lesson on comparing models](06-comparisons.md) · [All lessons](../metrics.md)
