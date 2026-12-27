[All lessons](../metrics.md)

# Comparing distributions

Imagine two sets of dots on a number line. One set has a dot at $0$ and another at $2$. The other puts both dots at $1$. Their average position is identical. If you only saw the average, you would miss that one set has collapsed to a single point.

A **distribution** tells us how often each value occurs. For the first set, half the probability sits at $0$ and half at $2$. For the second, all the probability sits at $1$. The four comparisons below capture different aspects of this difference. Smaller values mean closer agreement throughout, but the scales differ.

## Kernel maximum mean discrepancy (MMD and MMD²)

**Do points from different sets resemble each other as much as points from the same set do?** Comparing average positions missed the collapse. MMD compares averages of features that can capture much more than position.

**Inputs.** Take two collections of numbers or vectors measured in the same coordinates. Choose a **kernel**, a function that gives the similarity between two points by taking a dot product in a feature space. You can calculate the similarity directly, without writing out those features.

For the dots above, let $X=(0,2)$ and $Y=(1,1)$. Use a Gaussian kernel with a convenient scale, $k(a,b)=2^{-(a-b)^2}$. Identical positions score $1$, points one unit apart score $1/2$, and points two units apart score $1/16$.

1. **Average similarities within $X$.** Include each point paired with itself and count both orders of each pair. For $(0,0),(0,2),(2,0),(2,2)$, the average is $(1+1/16+1/16+1)/4=17/32$.
2. **Average similarities within $Y$.** All four pairs have identical positions, so the average is $1$.
3. **Average similarities across sets.** Every point in $X$ is one unit from every point in $Y$. The average is $1/2$.
4. **Combine the averages.** The squared discrepancy is $17/32+1-2(1/2)=17/32\approx 0.531$. Take the square root to get $\mathrm{MMD}\approx 0.729$.

**Where does “maximum” come from?** Imagine projecting the two mean feature vectors onto a line. The largest possible gap between their projections occurs when the line runs through the two means. That gap is their distance, the MMD.

**Why subtract twice?** Squaring this distance gives an expression like $(a-b)^2=a^2+b^2-2ab$. The two within-set averages play the roles of $a^2$ and $b^2$. The cross-set average plays the role of $ab$. For $m$ points in $X$ and $n$ in $Y$, the version above is

$$
\begin{aligned}
\widehat{\mathrm{MMD}}^2
&= \frac{1}{m^2}\sum_{i,j=1}^{m} k(x_i,x_j)
 + \frac{1}{n^2}\sum_{i,j=1}^{n} k(y_i,y_j)\\
&\quad - \frac{2}{mn}\sum_{i=1}^{m}\sum_{j=1}^{n} k(x_i,y_j).
\end{aligned}
$$

**Range and limits.** With this Gaussian kernel, the squared score lies in $[0,2]$ and its square root in $[0,\sqrt{2}]$. A zero population score means the distributions coincide. A very broad kernel can make nearly every pair look similar. Compare results under the same kernel and scale.

The calculation above includes self-pairs. It tends to overestimate the population squared discrepancy for small samples. The unbiased estimator excludes self-pairs and adjusts the denominators. It can give a negative estimate from finite data, so taking its square root can fail. [Gretton et al. explain the estimators in *A Kernel Two-Sample Test*](https://www.jmlr.org/papers/v13/gretton12a.html).

## Fréchet distance between Gaussian approximations

**How different are the centers and spreads of two point clouds?** Two clouds can share a center while one is much wider. A Gaussian approximation summarizes each cloud by its center and spread. In one dimension, think of fitting a bell curve to the dots.

**Inputs.** Use two collections of numbers or vectors with the same features and units. In one dimension, each fitted curve has a mean $\mu$ and a standard deviation $\sigma$, the root mean squared distance from its mean.

Take $X=(0,2)$ and $Y=(0,4)$. Treat each pair as a complete distribution with two equally likely points.

1. **Find the centers.** The means are $\mu_X=1$ and $\mu_Y=2$.
2. **Find the spreads.** Both points in $X$ lie one unit from their mean, so $\sigma_X=1$. Both in $Y$ lie two units from theirs, so $\sigma_Y=2$.
3. **Add the squared differences.** The center contributes $(1-2)^2=1$ and the spread contributes $(1-2)^2=1$. The squared distance is $2$. The distance is $\sqrt{2}\approx1.414$.

The one-dimensional formula is

$$
D^2=(\mu_X-\mu_Y)^2+(\sigma_X-\sigma_Y)^2.
$$

For vectors, a **covariance matrix** $\Sigma$ records how widely each coordinate varies and how coordinates vary together. For instance, a cloud of rectangle measurements can show that wider rectangles tend to be taller. The corresponding formula is

$$
D^2=\|\mu_X-\mu_Y\|_2^2+
\operatorname{tr}\left(\Sigma_X+\Sigma_Y-
2\left(\Sigma_X^{1/2}\Sigma_Y\Sigma_X^{1/2}\right)^{1/2}\right).
$$

The first term is the squared straight-line distance between centers. The trace $\operatorname{tr}$ sums diagonal entries. A matrix square root here is a symmetric, positive semidefinite matrix whose product with itself gives the original matrix.

**Range and limits.** Both $D$ and $D^2$ range from zero upward with no fixed ceiling. A zero score means the fitted Gaussians agree. For example, $(0,3,3)$ and $(1,1,4)$ both have mean $2$ and variance $2$. Their fitted distance is zero even though they share no positions.

[Dowson and Landau derive the Gaussian distance](https://www.sciencedirect.com/science/article/pii/0047259X8290077X). The [Fréchet Inception Distance (FID) introduced by Heusel et al.](https://arxiv.org/abs/1706.08500) reports the **squared** quantity on features from an Inception image model. Check which convention a reported value uses.

## One-dimensional Wasserstein-1 distance

**How far must the dots move, on average, to turn one distribution into the other?** The previous comparison gave zero to two sets with matching means and variances. Wasserstein-1 uses the positions of the dots themselves.

**Inputs.** Use observations on a common number line. Give each set total probability one. For equally sized sets of equally weighted dots, the cheapest matching pairs them in sorted order. Crossing two matches can only increase the total distance or leave it unchanged.

1. **Sort each set.** Reuse $X=(0,3,3)$ and $Y=(1,1,4)$.
2. **Pair by rank.** The first dot travels from $0$ to $1$, the second from $3$ to $1$, and the third from $3$ to $4$. Their distances are $1$, $2$, and $1$.
3. **Average the distances.** $W_1=(1+2+1)/3=4/3\approx1.333$ units. Both leftward and rightward movements count.

Write $x_{(i)}$ for the $i$th smallest value. With $n$ dots per set,

$$
W_1(X,Y)=\frac{1}{n}\sum_{i=1}^{n}|x_{(i)}-y_{(i)}|.
$$

For unequal sizes or weights, let $F_X(t)$ be the fraction of total probability at or to the left of $t$. This is the **cumulative distribution function**. The area between the two cumulative curves gives the same distance.

$$
W_1(X,Y)=\int_{-\infty}^{\infty}|F_X(t)-F_Y(t)|\,dt.
$$

**Range and limits.** Zero means identical distributions. There is no fixed upper bound on an unrestricted line. The score has the same units as the observations, so doubling every coordinate doubles the score. Comparing individual coordinates separately can miss relationships between them. [Vallender proves the one-dimensional area formula](https://epubs.siam.org/doi/10.1137/1118101).

## Jensen–Shannon divergence (JSD)

**If you saw just one shape, how much would it tell you about which collection it came from?** A square and a triangle have no natural distance along a line. Assigning numbers to them would make the result depend on arbitrary spacing. Here only their frequencies matter.

**Inputs.** Use two probability lists $P$ and $Q$ with the same categories in the same order. Assume you choose either collection with equal probability, then draw a shape from it.

1. **Count shapes and divide by the total in each collection.** One collection contains a circle and a square. The other contains a circle and a triangle. In the order circle, square, triangle, $P=(1/2,1/2,0)$ and $Q=(1/2,0,1/2)$.
2. **Average the lists.** The mixture $M=(P+Q)/2=(1/2,1/4,1/4)$ gives the overall chance of each shape.
3. **Compare $P$ with the mixture.** A circle is just as likely under $P$ as under $M$, so its contribution is $(1/2)\log_2(1)=0$. A square is twice as likely, contributing $(1/2)\log_2(2)=1/2$. Skip the triangle because it never occurs in $P$. The sum is $1/2$ bit.
4. **Repeat for $Q$ and average.** The triangle now contributes $1/2$ bit. The average is $(1/2+1/2)/2=0.5$ bits.

This makes sense because a circle tells you nothing about the source, while either other shape identifies it perfectly. Half the draws settle the question.

The sum in step 3 is the **Kullback–Leibler divergence** from a distribution $P$ to the mixture $M$. With $p_i$ and $m_i$ denoting probabilities for category $i$,

$$
\mathrm{KL}(P\|M)=\sum_{i\,:\,p_i>0}p_i\log_2\frac{p_i}{m_i},
\qquad
\mathrm{JSD}(P,Q)=
\frac{\mathrm{KL}(P\|M)+\mathrm{KL}(Q\|M)}{2}.
$$

**Range and limits.** With equal weights and base-two logarithms, JSD ranges from $0$ bits for identical distributions to $1$ bit for distributions sharing no categories. The Jensen–Shannon **distance** is its square root. If numbers are grouped into bins, changing the boundaries can change the score. Moving to an adjacent bin can count just as much as moving ten bins away. [Lin develops the divergence in *Divergence Measures Based on the Shannon Entropy*](https://doi.org/10.1109/18.61115).

[Next lesson on conditional generation](04-conditions.md) · [All lessons](../metrics.md)
