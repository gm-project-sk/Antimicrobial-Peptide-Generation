# Evaluating AMP generators

[Open the 16 slides in Canva](https://canva.link/32qmpjxv22gcu9n)

All values in the slides are teaching examples. The four-digit strings stand in for peptide sequences so the audience can check the arithmetic by eye.

## Where the original 13 items fit

| Group | Original items | Slides | What to compare |
|---|---|---|---|
| Validity and diversity | 2, 4, 6 | 3–4 | Attempts against format rules, then valid outputs against one another |
| Novelty | 3, 7, 8 | 5–6 | Each valid output against the full training set |
| Distribution fidelity | 1, 9, 10, 11, plus coverage | 7–10 | Generated and held-out real sets for the same organism |
| Organism conditioning | 13 | 11 | An evaluator’s guess against the requested organism |
| Embedding gain | 5 and 12 | 12–14 | The same score for A and B, first within each architecture and then across architectures |

This numbering follows the original chat list. The later file added coverage as item 13 and moved target recovery to 12. Both versions are covered. Items 5 and 12 in the original list were identical. Item 4 names the goal of diversity, and item 6 gives a way to measure it.

## Speaker notes

### 1. Evaluating AMP generators

An organism embedding is the numerical representation that tells the generator which organism was requested. A peptide representation describes the output we evaluate. We change the first and keep the second fixed. Otherwise the evaluation itself changes between models.

### 2. Which comparisons answer which questions?

Start by asking what a peptide is being compared with. Two identical outputs can both be new to training. That makes them novel, but the second adds no variety. A separate reference set of real peptides held out of training lets us ask whether the generated collection resembles the examples for each organism.

### 3. How many attempts produce usable sequences?

Define which symbols and lengths the project accepts before counting. Four of five attempts pass the toy rule. Keeping the failure in the denominator gives 80% validity. If we discarded it first, every model would appear to have 100% validity.

### 4. How different are the valid outputs?

Uniqueness asks how many different strings we saw. Internal diversity asks how far apart they are. For each pair, count the minimum number of insertions, deletions and substitutions, then divide by the longer length. Keep repeats. Four valid draws give six pairs.

$$D_{\mathrm{int}}=(0.25+0.25+1+0+1+1)/6\approx0.583.$$

If we removed 9999, the remaining three pairs would average just $0.167$. One unusual output accounts for much of the apparent variety.

### 5. How many outputs are new to training?

Check the entire training collection, including peptides recorded for other organisms. Here one of four valid draws occurs in training. The other three count as novel, including both copies of 1112. If we counted distinct identities instead, two of three would be new. State which denominator you use.

### 6. How close are the near copies?

For each valid draw, keep the smallest normalized edit distance to any training example. For 1112, the distances to 1111 and 3333 are 0.25 and 1. Its nearest distance is 0.25.

At the example cutoff of 0.25, one draw is an exact match and two more are close. That gives 75% including exact matches, or 50% excluding them. The apparent paradox is that both copies of 1112 count toward exact novelty and toward the near-copy rate.

### 7. Can a perfect overall match hide a mistake?

Imagine 100 peptides per organism. The real collection has 80 short peptides for X and 20 for Y. The generator reverses these counts. Both collections have 100 short peptides out of 200, yet the model misses the short fraction by 60 percentage points for each organism. This example uses one feature to illustrate the risk of pooling.

### 8. How far apart are the two distributions?

MMD² compares average similarities within and between two sets. A kernel is the rule used to assign similarity to a pair of peptides. Keep that rule and the peptide representation fixed. The example uses the empirical version that counts each point as similar to itself.

$$\widehat{\mathrm{MMD}}^2=\overline{k}_{\mathrm{real,real}}+\overline{k}_{\mathrm{generated,generated}}-2\overline{k}_{\mathrm{real,generated}}.$$

The result 0.30 is in squared discrepancy units. Compute it per organism and average the scores equally. Comparing two equally sized samples of real data helps show how much difference arises from sampling alone.

### 9. Do generated outputs land near real examples?

Each dot represents one peptide in a simplified one-dimensional space. The radius around a real point is its distance to its $k$-th nearest other real point. With $k=1$, the four real radii are all 2. The outputs at 0.5 and 1.5 each land inside two real neighborhoods. The output at 30 lands in none.

Precision counts each qualifying output once, giving $2/3$. Density counts all four overlaps, then divides by the number of outputs and by $k$, giving $4/(3\times1)=1.33$. Density can exceed one.

### 10. How much of the real set do we reach?

Recall asks whether each real point lies inside any generated neighborhood. The output at 30 has its nearest generated neighbor at 1.5, so its radius is 28.5. It reaches the distant real cluster at 10 and 12. Coverage asks whether each real point’s own neighborhood contains a generated point. Those two neighborhoods are empty. This explains the 100% recall and 50% coverage.

### 11. Can an evaluator recover the requested organism?

The evaluator sees only a peptide and makes one guess. Top-1 recovery is the fraction of requests it guesses correctly. A length rule gets 80% on the original pattern. Removing the minority length group from each organism raises recovery to 100% while making both distributions less faithful. A peptide may also be active against several organisms, so recovering the request cannot establish selectivity.

### 12. Which organisms benefit from embedding B?

Subtract B’s MMD² from A’s for the same organism. Positive gains favor B because lower discrepancy is better. X gains 0.08 and Y loses 0.02, giving a mean gain of 0.03. This is a comparison of two fidelity scores. Keep both rows visible so the audience can see the loss for Y.

### 13. Does the architecture change the gain?

The LSTM gains 0.03 from changing embeddings. The Transformer gains 0.01. The difference in gains is 0.02. The architecture benefiting most from the switch and the setup with the lowest final error can differ. Both embeddings must be evaluated in both architectures to separate those questions.

### 14. Does the gain repeat across training runs?

A seed sets the starting state for random choices such as weight initialization and data shuffling. Retrain A and B using comparable runs, then calculate one paired gain per run. The three gains have a mean of 0.03 and a sample standard deviation of 0.02. The shaded band shows one standard deviation around the mean.

For a separate 95% interval over evaluation families, repeatedly draw held-out peptide families with replacement. Use the same sampled families for both models, recompute the full gain each time and take the 2.5th and 97.5th percentiles. Keeping the fitted models fixed leaves retraining uncertainty outside this interval.

### 15. What do the biological predictors add?

MIC stands for minimum inhibitory concentration. Report predicted MIC for each organism using comparable units. Keep broad toxicity flags, red blood cell damage and cytotoxicity in a named cell type separate. Report the number scored and the number skipped by each predictor. These scores describe model predictions. Experimental claims require measured outcomes.

### 16. What can we conclude about embedding B?

In this example, B improves average distribution fit in both architectures. The LSTM improves more, and one organism loses ground. Before making a claim about real models, show the gains across runs, check for repeated or copied outputs and report the biological evidence separately.

## Further reading in this project

[Project evaluation plan](my.md) · [Neighborhood calculations](01-neighborhoods.md) · [Novelty and diversity](02-samples.md) · [Distribution metrics](03-distributions.md) · [Target recovery](04-conditions.md) · [Paired comparisons](06-comparisons.md)
