# AMP generator evaluation metrics

**Main question** — Does changing the organism embedding improve how well the generator reproduces differences between organisms?

Compare a learned species ID (A) with another representation (B), such as a taxonomy or genome embedding. Keep the architecture, data split and sample counts fixed within each comparison. The organism embedding is the input we change. The peptide representation is the common space we use to evaluate outputs.

## 1. Realism and distribution coverage

Does each organism's generated peptide distribution resemble its held-out real AMP distribution?

- **Per-organism distribution difference (MMD²)** — squared maximum mean discrepancy between real and generated peptides for the same organism. Lower values mean closer agreement under the chosen similarity measure.
- **Macro-average conditional MMD²** — average the per-organism scores, giving every organism equal weight. This is the primary fidelity score.
- **Frequency-weighted MMD²** — weight each organism’s score by its share of held-out records. Comparing this with the macro average shows whether common organisms change the ranking.
- **Generative precision** — fraction of generated peptides inside real-data neighborhoods.
- **Generative recall** — fraction of real peptides reached by generated neighborhoods.
- **Generative density** — average number of real neighborhoods containing each generated peptide, divided by the neighborhood parameter $k$. Density can exceed 1.
- **Coverage** — fraction of real neighborhoods containing at least one generated peptide. This can reveal missing regions even when recall is high.

Use the same kernel and distance settings across models. The four neighborhood metrics help explain differences in fidelity.

## 2. Validity and diversity

Are outputs usable, and does the model produce varied peptides?

- **Validity rate** — fraction of generation attempts that produce usable peptide sequences.
- **Uniqueness rate** — number of distinct valid sequences divided by the number of valid draws. Repeated copies count once in the numerator.
- **Internal diversity** — average pairwise edit distance among generated peptides. Two sets can both be fully unique while differing greatly in how similar their sequences are.

## 3. Novelty and training-set similarity

Are generated peptides new, or close copies of training peptides?

- **Exact training-match rate** — fraction identical to a training peptide. Exact novelty is one minus this rate.
- **Distance to nearest training example** — for each generated peptide, its distance to the closest training peptide. Report the median and lower quantiles to reveal close matches.
- **Near-copy rate** — fraction whose nearest training distance is within a declared threshold. State whether exact matches count.

## 4. Embedding comparison and organism conditioning

**Overall comparison** — report how much the outputs changed, whether they moved closer to the held-out data and which organisms account for the improvement. Use the controls to check whether the correct organism-to-vector assignment mattered.

### 4.1. Comparing embedding strategies

How much does replacing A with B change the outputs, and does that change improve fidelity?

- **Embedding gain by organism** — subtract B’s MMD² from A’s for the same organism. A positive gain favors B. Report individual gains so the average cannot hide which organisms lost ground.
- **Overall embedding gain** — average the per-organism gains equally. This equals the difference between the two macro scores. A drop from 0.30 to 0.20 gives B a gain of 0.10.
- **Between-embedding distribution shift** — compute MMD² directly between A’s and B’s generated sets for each organism, then average across organisms. A large shift can coexist with zero gain if both models are equally far from the reference.
- **Property-level shift** — compare a specific feature, such as peptide length, using Wasserstein distance. This helps identify what changed between A and B.

### 4.2. Response to the requested organism

Within one model, what changes when we switch the requested organism?

- **Paired change rate** — fraction of output pairs that differ when only the organism changes and the underlying random input stays fixed.
- **Mean paired edit distance** — average number of edits between paired outputs, including unchanged pairs. This distinguishes frequent small changes from occasional large ones.
- **Target-organism recovery** — fraction of outputs for which an independent evaluator’s top label matches the request. Exaggerated differences can raise recovery while reducing fidelity.

### 4.3. Reproducing differences between organisms

Does the model capture the observed pattern, exaggerate it or assign differences to the wrong organisms?

For a feature such as the fraction of short peptides, subtract the across-organism mean separately for real and generated data. Compare the resulting deviations using these three proposed project metrics.

- **Centered agreement ($Q$)** — measures how closely the generated deviations match the real ones. A score of 1 means a perfect match, 0 ties a flat prediction and negative values are worse.
- **Conditioning scale ($a$)** — measures the strength of the generated pattern along the real one. A value of 0.5 indicates half the strength, 2 indicates double and a negative value indicates reversal.
- **Residual error ($b$)** — measures the mismatch that remains after fitting the scale. A large residual means that shrinking or stretching the real pattern alone cannot explain the outputs.

The scores satisfy $Q=1-(a-1)^2-b$. Ignoring differences and doubling them both give $Q=0$ when $b=0$. The scale distinguishes the two cases. These scores are undefined if the real groups have no variation.

See [the worked example and extension to whole distributions](embedding-comparison.md).

### 4.4. What the organism information contributes

Does the embedding help because of the information it contains, or could any unique code work as well?

- **Gain over species ID or random codes** — the overall gain in Section 4.1 already compares B with a learned ID. Repeat the comparison using one fixed random vector per organism. Both controls can identify familiar species.
- **Assignment advantage** — subtract B’s macro error from the average error of controls fitted with the same vectors reassigned among organisms. Keep each reassignment fixed during training and evaluation. A positive result favors the correct assignment.
- **Architecture interaction** — subtract the embedding gain in architecture 2 from the gain in architecture 1. Gains of 0.12 and 0.05 give an interaction of 0.07 in favor of architecture 1. Both architectures must be evaluated with both embeddings.

### 4.5. Organism embedding diagnostics

What information is visible in the organism vectors themselves? These optional diagnostics describe the input representation. Sections 4.1–4.4 assess whether that information affects the outputs.

- **Cosine similarity** — compares the directions of two organism vectors within one representation.
- **Nearest-neighbor purity** — fraction of neighboring organisms that share a known category, such as genus.
- **Silhouette coefficient** — compares the average distance within an organism’s group with its distance to the nearest competing group.
- **Representational similarity analysis (RSA)** — rank correlation between corresponding organism-pair distances in two representations. High values mean the representations agree on which organisms are relatively close.
- **Centered kernel alignment (CKA)** — compares how the same organisms vary together across two centered embedding matrices, even when their dimensions differ.
- **Effective rank** — estimates how many directions carry the variation between organism vectors. A high value alone does not establish useful information.
- **Probe accuracy and selectivity** — measure how well a separate classifier recovers a known property and how much its accuracy exceeds a control task with arbitrary labels.

With seven species from seven different genera, genus purity, genus silhouette and held-out genus prediction have no same-genus peers to compare. Skip them at that level. The 21 species pairs share organisms, so treat RSA and CKA as descriptive. Centered effective rank is at most six.

## 5. Stability of the embedding comparison

Does the apparent improvement persist across runs and across the organisms included in the comparison?

- **Run mean and standard deviation** — repeat each setup from scratch with multiple training seeds and the same data split. Pair comparable A and B runs where possible. Report the average gain and its run-to-run spread.
- **Paired uncertainty interval** — estimate uncertainty in the A–B difference using the same evaluation groups for both models. State whether the interval covers evaluation data, training runs or both.
- **Within-strategy distribution shift** — compute the same MMD² as in Section 4.1 between independent runs of A, then between independent runs of B. This shows how much outputs vary even when the embedding strategy stays fixed.
- **Leave-one-organism-out sensitivity** — omit one organism at a time from the average gain while keeping the fitted models fixed. A sign change means that organism affects which strategy wins. This does not test generalization to unseen species.

## 6. Biological properties

Do the collections differ on biological endpoints as well as distributional scores?

- **Minimum inhibitory concentration (MIC)** — lowest concentration that prevents visible growth of a specified organism under the reported assay conditions. Only a model given a numerical MIC request can be assessed for agreement with that request.
- **Hemolysis** — describes damage to red blood cells. Report the endpoint and units used.
- **Cytotoxicity** — describes harm to a specified cell type. Low hemolysis alone cannot establish low toxicity in other cells.

Report these as secondary outcomes. Keep predictions separate from experimental measurements and state which organisms or samples lack comparable data. A broad toxicity flag cannot substitute for a cell-specific measurement.
