# Evaluating antimicrobial peptide generators

[Open the revised presentation in Canva](https://canva.link/3fn3whuornfz9tx)

## What each group measures

| Metric group | Slides | What we compare |
|---|---|---|
| Validity and diversity | 3–4 | Attempts against sequence rules, then valid outputs against one another |
| Novelty | 5–6 | Each valid output against the full training set |
| Distribution fidelity | 7–10 | Generated and held-out real peptides for the same organism |
| Organism conditioning | 11 | The evaluator’s first choice against the requested target |
| Embedding gain | 12–14 | Candidate and baseline errors within each architecture, across architectures and with reassigned vectors |
| Biological predictions | 15 | Predicted properties for the same sets of outputs |

## Speaker notes

### 1. Evaluating antimicrobial peptide generators

The organism embedding is the input we change. It gives the generator information about the organism we request. A separate peptide encoder converts each output sequence into a vector for evaluation. Keep that encoder fixed so every generator is judged on the same features.

### 2. What each group of metrics measures

Choose the comparison that answers the question. Validity checks each attempt against sequence rules. Diversity compares generated sequences with each other. Novelty compares them with training data. Fidelity compares the generated collection with independent reference data. Embedding gain tells us how much the fidelity score changes.

### 3. Validity rate measures usable output

State the rules for the alphabet, length and modifications before generation. Count all attempts, including malformed sequences and repeated draws. Divide the number of valid outputs by the number of attempts. Report both counts. An evaluator may reject a valid sequence because of its own input restrictions. Report those exclusions separately.

### 4. Sequence diversity within each organism

Compute both measures within each requested organism. Uniqueness is the number of distinct valid sequences divided by the number of valid draws. For internal diversity, calculate the minimum number of single-residue edits for each pair, divide by the length of the longer sequence and average over all unordered pairs. Keep duplicates in the calculation. High uniqueness alongside low internal diversity indicates that many sequences differ only slightly.

### 5. Exact novelty relative to training data

Use the same identity rule across all organisms, including how to treat terminal modifications. Compare every valid draw with the full training set. The exact match rate is the fraction found in training. Its complement is exact novelty. This measures how often the generator returns a new identity. A repeated novel output still counts as novel on every draw.

### 6. Distance to training peptides and near-copy rate

Use the normalized edit distance from slide 4. For each valid output, find the smallest distance to any training sequence. The median describes typical closeness. Lower quantiles reveal whether part of the batch is very similar to training. For the near-copy rate, divide the number of draws at or below the prespecified distance cutoff by all valid draws. Include exact matches and show their rate alongside the result.

### 7. Real vs. generated peptide distributions by organism

**What we measure.** For each target organism, we want to know whether the generator produces the same kinds of peptides in similar proportions to those recorded for that organism. A distribution describes both which peptide features occur and how frequently they occur.

**Which data we compare.** The reference set contains real peptides associated with that target and held out of generator training. The generated set contains valid draws made with that same target requested. Retain repeated draws to preserve their frequency. Apply the same reference eligibility rules across all models and state whether records represent tested peptides or peptides with documented activity.

**How we calculate it.** Convert every sequence into a vector with one fixed peptide encoder. Use the same similarity function for every comparison. Compute squared maximum mean discrepancy (MMD²) between the two collections for each organism. The next slide explains the calculation.

**How to interpret it.** A smaller score means closer agreement on the features the encoder captures. Pooling all organisms first discards the link between each request and its outputs. Keep the individual scores and take their equal-weight average only after comparing the two sets for each organism. Measured potency and safety require separate evidence.

### 8. How MMD² measures distribution difference

A kernel assigns a similarity score to a pair of peptide vectors. Let $R$ be the held-out reference collection and $G$ the generated collection for the same target. Average similarities within each and across the two. This version includes self-pairs.

$$\widehat{\mathrm{MMD}}^2=\overline{k}_{RR}+\overline{k}_{GG}-2\overline{k}_{RG}.$$

Use the same encoder, kernel and kernel settings for all comparisons. Report the score in squared discrepancy units. Comparing independent real samples of comparable sizes helps show the variation expected from sampling.

### 9. Generative precision and density

Use distances between vectors from the fixed peptide encoder. Around each real peptide, define a radius equal to the distance to its $k$-th nearest other real peptide. Count a point as inside when its distance is strictly less than that radius. Precision counts the fraction of generated peptides inside any real neighborhood. Density averages the number of real neighborhoods containing each output, divided by $k$. Repeated outputs in overlapping neighborhoods can raise density even if other regions remain empty.

### 10. Generative recall and coverage

Recall and coverage both use the number of real peptides as their denominator. For recall, build the neighborhoods around generated peptides using distances to other generated peptides. Count how many real peptides fall inside at least one. For coverage, build the neighborhoods around real peptides using distances to other real peptides. Count how many contain a generated peptide. An isolated generated point can have a large radius, so coverage helps interpret a high recall score.

### 11. Target recovery from generated peptides

Give an independent evaluator the peptide sequence alone and ask it to identify the most likely requested organism. Compare its first choice with the request. Report the fraction correct for each organism and the number of scored outputs. Check how reliably the evaluator recognizes labels in held-out real data. A peptide may legitimately have several targets. High recovery can also reflect exaggerated differences between the generated groups.

### 12. Embedding gain for each organism

Fit a learned species ID baseline and the candidate embedding within the same generator architecture. Keep the training split, reference sets, output budget and evaluator fixed. For organism $c$, compute the difference between the two errors.

$$g_c=\mathrm{MMD}^2_{\mathrm{baseline},c}-\mathrm{MMD}^2_{\mathrm{candidate},c}.$$

A positive gain means the candidate has a smaller distribution difference. Show every organism’s gain alongside the mean. Equal weighting gives each organism the same influence even when reference counts differ.

### 13. Embedding gain across architectures

Repeat the same comparison for each architecture. Subtract one architecture’s mean gain from the other’s and state the order. This difference measures how much the effect of switching embeddings depends on the architecture. Keep the final errors visible because an architecture can gain more while still having a larger final error.

### 14. Effect of assigning each vector to the correct organism

A distinct vector can act as an identifier for a familiar organism. To examine whether the correct assignment adds information, reassign the existing vectors among organisms and fit each control separately. Keep each reassignment consistent during training and evaluation. Subtract the correctly assigned model’s macro MMD² from the average macro MMD² of the controls. A positive difference favors the original assignment on this panel.

### 15. Predicted activity, toxicity and hemolysis

Summarize predicted minimum inhibitory concentration (MIC) for each target using comparable units and scales. Show broad toxicity and hemolysis flags separately. For each predictor, state how many outputs it scored and how many it skipped. A broad toxicity flag does not establish cytotoxicity in a particular cell type. Report experimental measurements separately from predictions.

### 16. How to report an embedding comparison

For each architecture, report the real and generated sample counts, the baseline and candidate MMD² values and the gain per organism. Average over the same eligible organisms. State which targets account for the change. Check validity, diversity, training similarity and target recovery before interpreting an improvement. Use separate evidence for any biological claim.

## Further reading in this project

[Evaluation plan](my.md) · [Neighborhood calculations](01-neighborhoods.md) · [Novelty and diversity](02-samples.md) · [Distribution metrics](03-distributions.md) · [Target recovery](04-conditions.md) · [Paired comparisons](06-comparisons.md)
