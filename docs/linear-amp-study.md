# What does a linear AMP generator learn about the target organism?

**Recommended thesis question** — Can a conditional peptide generator distinguish two species in the same Gram group on peptide families it has never seen? Does that depend on how the organism is represented or where that information enters the model?

For a four-week implementation, make **one conditional autoregressive model with several controlled comparisons** the core. It has a straightforward likelihood for every held-out peptide. Add a second generation paradigm only after the controls work. This is a research plan based on a literature review and local data audit. No model results are claimed.

## 1. Define the task before choosing the model

A linear peptide here is one ordered chain of residues with explicit terminal state and no extra covalent links. It can still fold in 3D. A sequence encoder, a molecular representation and a generation algorithm are separate choices.

| Question | What must vary or be held out? | What the result means |
|---|---|---|
| Does the model respond to an organism label? | Change only the label during generation | Sensitivity. An arbitrary ID could also cause a change. |
| Does it capture species differences beyond a broad group? | Compare two species in the same Gram group on the same measured peptide | Conditional fit for known species. |
| Can prior knowledge help with little data? | Reduce the training labels available for a species while keeping the test set fixed | Sample efficiency. Include matched random features. |
| Can it generalize to a new organism? | Exclude every assay for that target, including examples used for prototypes and auxiliary models | Transfer to an unseen target. An ID lookup has no learned entry for it. |
| Is it selective? | Compare target and comparator activity for the same peptide | Relative activity in that specific panel. Lower MIC for one species can still mean weak activity against both. |
| Is a newly generated sequence active? | Independent experimental measurement of that sequence | A prediction or a change in sequence alone cannot answer this. |

MIC means minimum inhibitory concentration. In a matched assay, a lower value indicates inhibition at a lower concentration. Distinguish **tested against** from **active against**. Training on every tested sequence with only its species label can learn which research groups tested which peptides. Use the measured response as part of the statistical task.

Choose between de novo generation, completion of partially observed sequences and modification of a supplied parent. These tasks offer different amounts of information. Report them separately. A reconstruction from a known input cannot be compared directly with an unconditional draw from a latent prior.

## 2. Read the literature by experiment

| Reference | Actual contribution | Boundary of the evidence |
|---|---|---|
| [BioAMPify](../papers/conditional/03-BioAMPify.pdf) · [article](https://doi.org/10.1007/s12602-026-11022-w) | Conditional LSTM with the pathogen vector repeated at each position. Compares a VAE, conditional GAN and Transformer on a shared split. | A practical simple baseline. Sequence quality and descriptor agreement do not settle who uses species data best. Check whether conditioning is equivalent across comparators. |
| [KPPepGen](../papers/conditional/01-KPPepGen.pdf) · [Fig. 3c](https://doi.org/10.1002/advs.202507457) | Compares learned knowledge-graph prompts, mean embeddings of associated training peptides, and embeddings of descriptions across 56 pathogens. Uses prompt-guided diffusion. | The representation comparison scores top-1 pathogen assignment. A peptide can have multiple legitimate targets. This is different from a paired MIC experiment. |
| [AMPHORA preprint](../papers/conditional/04-AMPHORA.pdf) · [Fig. 2](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1) | Sequence–structure latent flow with target class, genome and description inputs. Includes partial conditions, shuffled features and same-noise swaps. | Macro F1 rises from 0.335 for class alone to 0.391 with all inputs on a four-class embedding-based assignment task. This is not bacterial species accuracy. |
| [OmegAMP](../papers/conditional/02-OmegAMP.pdf) · [preprint §3.1](https://arxiv.org/abs/2504.17247) | Compares residue feature representations. Subset conditioning draws property vectors from a reference set. | An organism can influence outputs indirectly through the example set. Compare against length- and property-matched references. |
| [AMPGAN v3 preprint](https://arxiv.org/pdf/2606.17127#page=3) | Combines learned species identity, MIC and length with feature-wise modulation and adversarial learning. | Useful precedent for separating organism identity from the numerical measurement and from length. Its chemistry vocabulary is broader than this study. |
| [ApexOracle preprint](../papers/graph-study/ApexOracle.pdf) · [Fig. 2i](https://arxiv.org/pdf/2507.07862#page=4) | Combines molecular, genome and text representations with cross-attention. A predictor provides guidance. | The modality ablation evaluates MIC prediction with a substituted molecular encoder. It cannot rank generative architectures. |
| [HydrAMP](https://doi.org/10.1038/s41467-023-36994-z) and [Zhao et al.](https://doi.org/10.1371/journal.pcbi.1013833) | Conditional VAE for de novo and analogue modes, and a VAE plus latent diffusion framework for two bacterial targets, respectively. | An activity condition built for one species is distinct from being able to change species within a model. |
| [seqme](https://doi.org/10.1093/bioadv/vbag212) and [Auto-encoders and beyond](https://doi.org/10.1186/s13040-026-00558-w) | Compare generative methods on multiple criteria. | Use them for comparison design. A ranking on generic AMP quality need not carry over to an organism-specific task. |

## 3. Organism representations

First decide what the observation refers to. A Gram label groups multiple species. A species groups strains. A strain designation can correspond to a specific isolate. Grouping across strains trades resolution for more observations. A genome belongs to a particular isolate. A reference genome for a species is a proxy and should be labeled accordingly.

| Representation | What the model gets | Best comparison and failure mode |
|---|---|---|
| Separate model for each species | Species is implicit in which parameters are used | Tests the benefit of sharing across species. Equalize total budget and report training data per target. |
| One-hot or learned species ID | An arbitrary unique label | Strong shared-model baseline for seen species. One-hot followed by a trainable linear projection is an embedding lookup up to bias. These are not independent methods. |
| Broad group or taxonomy | Shared membership, possibly at several ranks | Gram-only vs species vs species plus shared group. With exactly one species in each group, group and ID are interchangeable. Compare the real grouping to an equally sized random grouping. |
| Phenotype or structured metadata | Explicit attributes shared across organisms | Interpretable and cheap. Check missingness, annotation source and whether any fields disclose outcomes. |
| Text representation | A vector or set of contextual word vectors | Compare a controlled, name-masked description against a random feature bank. Exclude susceptibility statements, peptide names and assay outcomes. Descriptions can still identify species indirectly. |
| Genome representation | A summary or set of genomic vectors | Most defensible for strain-resolved records. Test whether the correct genome is more useful than a shuffled one. Mapping quality and coverage can dominate results. |
| Training-peptide prototype | Summary of examples associated with a target | Possible few-shot experiment. Build inside each training fold. It summarizes the measured collection and its biases. Using examples from a held-out organism changes a zero-shot claim to few-shot. |
| Knowledge graph | Relations between organisms, annotations and other entities | Compare with a graph that preserves degrees but scrambles links. Exclude test assay edges and derivative annotations before making embeddings. |

**Why random controls matter.** With four organisms, even four random vectors can uniquely encode every species. A flexible model can memorize that mapping. Compare real metadata with random vectors of equal dimension and a learned ID. Evidence of a useful biological prior is strongest under limited labels or held-out targets.

## 4. Peptide representations and modalities

A representation can be the output alphabet, an internal encoding, or extra information available during training. Decide which one is changing.

| Representation | What it preserves | Question it supports |
|---|---|---|
| Residue tokens and separate terminal state | Order and identity at each position | Best default for an open chain. Separate missing padding from a genuine residue. |
| Fixed per-residue descriptor vectors | Designed similarities between residues | Do fixed chemical features help in small data? Compare with learned embeddings and matched random codes. Retain the same residue output alphabet. |
| Contextual protein language model embeddings | Surrounding sequence context | Does external pretraining help? Never supply a masked or future answer through an embedding computed from the complete ground truth. |
| Whole-peptide latent vector | Compact global representation | Can multiple distinct sequences map through a bottleneck without losing coverage? Measure reconstruction separately from new samples. |
| Monomer or modification tokens | Explicit stereochemistry and terminal chemistry | Useful if expanding beyond canonical chains. [GPepT](https://doi.org/10.1021/acsmedchemlett.5c00375) illustrates the approach. Don't compare to a canonical model on different chemistry and call the difference architectural. |
| Composition or global descriptors | Counts, length and summaries, usually without order | Useful as an order-blind reference. A strong result here weakens a claim that residue order explains the effect. |
| Secondary structure, contacts or 3D coordinates | Additional structural information | Test on identical examples with and without the extra view. Predicted structure from sequence is a derived view. Experimental structure has a different provenance and coverage. |

[MMCD](../papers/15-MMCD.pdf) and [M3-CAD](https://doi.org/10.1002/advs.202515835) illustrate sequence–structure modeling. A peptide can have a linear covalent backbone and a complex spatial graph. With limited resources, start with sequence plus organism metadata. Keep the role of each modality explicit. Is it required at inference, used only to teach the encoder, predicted as an auxiliary task, or used only to evaluate samples?

See the existing [representation notes](amp-representations.md) for worked examples.

## 5. Architectures, objectives and where organism information enters

Distinguish the **generator family** from the neural network used inside it. A Transformer can predict the next residue, denoise masked sequences or decode a VAE. Diffusion can operate on residue identities, continuous residue embeddings or a compressed latent. A graph network can encode external organism knowledge even if the output is a linear chain.

| Generation family | What it learns | Primary loss and diagnostic | Literature anchor |
|---|---|---|---|
| Autoregressive GRU, LSTM or causal Transformer | Distribution of the next residue given earlier residues and conditions | Next-token cross-entropy. Compare per-residue log likelihood under changed conditions. Low perplexity alone can coexist with ignoring the organism. | [BioAMPify](../papers/conditional/03-BioAMPify.pdf), [GPepT](../papers/14-GPepT.pdf) |
| Conditional VAE | Distribution of latent codes plus a sequence decoder | Reconstruction plus KL regularization of the posterior toward a prior. Check for posterior collapse, where the decoder ignores the latent variable. Evaluate draws from the prior separately from reconstructions. | [HydrAMP](../papers/08-HydrAMP.pdf) |
| Conditional GAN | A generator and a discriminator trained competitively | Adversarial loss, sometimes with a response regression term. Check mode collapse and coverage. There is usually no tractable sequence likelihood. | [AMPGAN v2](../papers/02-AMPGAN-v2.txt), [v3 preprint](https://arxiv.org/abs/2606.17127) |
| Discrete diffusion | Iterative recovery of categorical residues after masking or substitution | A denoising objective, often weighted cross-entropy or a variational bound. Compare masks and times consistently. A single masked-language-model pass is not a complete diffusion sampler. | [KPPepGen](../papers/conditional/01-KPPepGen.pdf), [ARCADIAMP](../papers/06-ARCADIAMP.pdf) |
| Continuous or latent diffusion | Denoising vectors, with a separate route back to discrete residues | Often noise-prediction MSE. Check encoder–decoder reconstruction first to distinguish compression loss from generation error. | [ProT-Diff](../papers/10-ProT-Diff.pdf), [PepDiffusion](https://pmc.ncbi.nlm.nih.gov/articles/PMC11797553/) |
| Flow matching | A vector field moving samples between distributions | Typically a velocity regression loss. Report numerical sampling cost and decoding failures. | [AMPHORA preprint](../papers/conditional/04-AMPHORA.pdf), [CFlowAMP](https://doi.org/10.1016/j.jmgm.2026.109401) |

Fine-tuning a pretrained model, low-rank adaptation and reinforcement learning are training choices that can be applied to an existing generator. [AMP-RL](../papers/05-AMP-RL.pdf) illustrates this distinction. Optimizing a predictor's reward and then scoring with the same predictor is circular. For the initial study, avoid reward optimization and use a common sampling budget before any filtering.

### Where to inject the condition

- **Prefix or initial state.** Provide the condition once. Measure whether the influence persists across positions. In a causal Transformer, later positions can still attend to the prefix.
- **Repeated concatenation or addition.** Expose the same condition at each position. A practical comparison with initial-state conditioning in a recurrent model.
- **Feature-wise modulation (FiLM).** A condition controls scaling and offsets of hidden features. Compare to a matched-size projection. Additional parameters are a possible explanation for a gain.
- **Cross-attention.** Relevant when there are several pieces of context, such as a set of annotations. With one key and value, the softmax weight is always one. In that case there is no query-dependent selection among items.
- **External guidance or filtering.** A scorer used during sampling affects generation. A scorer applied only after sampling selects outputs. Preserve raw outputs and measure both stages separately. A general generator filtered by species alone falls outside the stated primary task.

### Losses worth comparing independently

| Alternative | Question | Important control |
|---|---|---|
| Average per assay vs per identity | Are frequently tested peptide series dominating? | Same records and folds. Report the estimand, a typical assay or a typical peptide. |
| Categorical MIC bands vs ordinal labels | Does preserving order help when exact values vary? | Common test contrasts and units. Quantiles computed separately by species change the meaning of a label. |
| Numeric-only vs censor-aware treatment | Does discarding bounds distort the learned distribution? | An inequality constrains a range. A censored likelihood belongs to an explicit response model. It cannot simply replace the generator's token loss. |
| Generator alone vs auxiliary measured-response prediction | Does sharing features help the generator use labels? | Exclude the answer from the prediction head's inputs. Improvements on the auxiliary task alone do not demonstrate better generation. |
| Contrastive alignment of views | Can sequence and structure or metadata representations agree on related examples? | Multi-target peptides create false negatives. An untested target is unknown. [MMCD](https://doi.org/10.1609/aaai.v38i1.27749) is a sequence–structure example. |

## 6. What the local data support

I reran the [coverage audit](../data_preprocessing/audit_coverage.py) for the nine species in the [comparison thesis](https://github.com/tvani2/AMP_Generation/blob/main/configs/default.yaml). Reproduce the extended counts with `python3 -B data_preprocessing/audit_linear_panel.py --groups`. Omit `--groups` for a fast overlap check.

From 25,542 raw records the structural screen retained 13,262 linear identities. The nine-species panel has 25,096 distinct identity–species pairs with exact positive numeric MICs, representing 8,068 identities and 7,843 sequences. Only six identities have all nine species measured in a shared reported context. A complete nine-column response table would discard almost all of the data.

**A practical four-species panel** is E. coli and P. aeruginosa (Gram negative), S. aureus and B. subtilis (Gram positive). E. coli and S. aureus alone distinguish just one species per Gram group. The four-species panel makes a species-vs-group question identifiable.

| Panel or matched comparison | Identities | Sequences | 80% groups | Consistent ≥4× contrasts |
|---|---:|---:|---:|---:|
| Any of the four | 7,889 | 7,669 | 2,970 | — |
| All four in one reported context | 999 | 985 | 382 | — |
| E. coli / P. aeruginosa | 3,377 | 3,302 | 1,446 | 1,105 |
| S. aureus / B. subtilis | 1,531 | 1,508 | 597 | 514 |
| E. coli / S. aureus | 4,324 | 4,217 | 1,729 | 1,401 |
| S. aureus / S. epidermidis, optional same-genus test | 1,352 | 1,327 | 549 | 299 |

These rows overlap. The four-species union has 18,001 distinct peptide–species observations. Use the available observations within training folds. Evaluate on held-out matched pairs and repeat on the common four-species subset as a sensitivity check. Comparisons made on different peptide sets can reflect dataset composition.

**Interpretation of the counts.** Follow the [previous structural screen](architecture-study.md) for one chain of 5–50 uppercase standard residues, no extra bonds or unusual residues, an unmodified N terminus and free or amidated C terminus. Identity includes cap state. The raw [DBAASP convention](https://pmc.ncbi.nlm.nih.gov/articles/PMC4702840/) uses case for stereochemistry. Do not uppercase sequences before eligibility checks. Absence of a modification annotation is assumed to mean unmodified.

Species use the first two words of the assay target. The audit pools strains. Matching requires the same raw record, reference field, reported medium and unit (µM or µg/ml). Reference fields can be composite and other assay details may differ. Aggregate within context by median per species. Absolute values in different units remain separate. The fourfold contrast is a proposed evaluation subset, two twofold steps, with at least one such difference and no opposing one of that size. It is not a breakpoint. Use all suitable held-out comparisons as well. Numeric-only screening omits censored and range-valued measurements. Audit those omissions and aliases before final training.

Groups are connected components at normalized edit similarity ≥80% across the nine-species union. Similarity is one minus Levenshtein distance divided by longer length. A component can include distant members through chaining. Counts indicate groups represented before splitting, not independent biological families. Repeat the analysis at another threshold and inspect the largest groups. See [QMAP](https://doi.org/10.1038/s41598-026-56004-8) for a related homology-aware prediction benchmark.

## 7. A study that can answer the question

**Proposed title** — *Beyond Gram class: measuring species conditioning in linear antimicrobial peptide generators*

**Main hypothesis.** Giving the generator species identity improves agreement with held-out paired activity measurements even within a Gram group. The null result is informative if the model reacts to the condition but fails to recover the observed differences.

Use a shared conditional next-residue model, such as the conditional LSTM in BioAMPify. Keep length, terminal state, measurement unit and a common activity band explicit and identical where required. A band means the same reported concentration interval for all species within a unit. Define any data-dependent cutoffs on training data only. The activity measurement is supplied to the generator, never as input to a predictor being evaluated on that same measurement.

| Run | Variable under test | Interpretation |
|---|---|---|
| A | Gram group only | Broad reference control. Within a Gram group the two target inputs are identical, so the paired score must tie. |
| B | Learned species ID only | Main species-conditioned baseline. Tests information beyond the group. |
| C | Species ID plus shared Gram-group features | Tests whether sharing helps. Gram group is determined by species, so this adds an inductive bias, not new information. |
| D | Species ID plus an alternative balanced grouping | Controls for extra parameters. With four species there are just two other balanced partitions up to label swapping. Report both. |
| E | Species ID in the initial state vs at every position | Optional injection ablation. Change only where B receives the information. |

All primary generators receive a species condition. A is a deliberate diagnostic. For another negative control randomly exchange species assignments independently within matched pairs on a paired-only training subset and compare to an otherwise identical correct-label run on that same subset. Globally renaming species only renames the lookup table.

**If architecture comparison is the priority**, replace C–E with a second generator. Compare a causal Transformer with a discrete denoising Transformer, crossing both with the same two organism representations. Use common data, effective capacity, selection budget and sampled counts. Compare observed-vs-swapped decisions and sample metrics across families. Raw autoregressive likelihood, diffusion loss and VAE reconstruction loss are not commensurate. For the cleanest architecture-only contrast, an LSTM vs causal Transformer retains the same likelihood objective.

**If multimodality is the priority**, replace C–E with ID plus controlled organism descriptions vs ID plus shuffled descriptions vs ID plus matched random features. Add a low-label condition for the same targets. With only four text vectors, claims about semantic generalization should remain modest. Hold out entire species and use broader coverage before claiming transfer. A single pooled genome per species does not support conclusions about strains.

## 8. Decide what counts as success

**1. Conditional fit on measured peptides.** For a held-out identity x with measured bands a for species A and b for species B, compute a score S for each possible combination. Keep unit, length, cap and other context fixed.

```
observed = S(x | A, a) + S(x | B, b)
swapped  = S(x | A, b) + S(x | B, a)
```

For a causal model, S is mean teacher-forced log probability per residue. For a denoising model, a model-specific proxy is negative mean masked-position loss at the same masks and noise levels across all four evaluations. The latter is a diagnostic, not an exact sequence likelihood. Ties earn half a point. Exclude identical bands from the directional analysis and report how often they occur. For repeated contexts collapse to one identity-level contribution per direction, and report discordant identities separately.

A model using only additive species and activity effects ties. A model relying only on species-specific MIC frequencies can still appear successful. Compare against a frequency-only score using train-fold counts for each species, band and unit, plus a length/cap/composition-only baseline. Also compare observations balanced by unordered band pair and unit when supported. A trivial direction guess gets 50% balanced accuracy. For the two within-group contrasts the lower-MIC directions split 918 vs 187 and 120 vs 394 before splitting. This is why overall accuracy alone is misleading.

**2. Generation.** Change only the named organism and compare generated distributions at the same length, terminal state, activity band, unit and sampling budget. For a fixed model, pair random seeds when feasible and compare the shift with variation across seeds. Check whether the generated pools move toward the corresponding held-out reference pools in a common feature space. Use disjoint or explicitly overlapping reference sets and report their sizes. A separate held-out response model can be used as a proxy only if it predicts the paired differences better than simple baselines. Report results before rejection or reranking.

**3. Validity, diversity and memorization.** Report parse success, allowed chemistry, reconstructed molecular graph consistency, terminal-state round trip, exact training hits, nearest-neighbour edit distance, within-sample diversity and held-out distribution coverage. Compute novelty globally across organisms, then per target. Report raw and deduplicated results. Validity guaranteed by construction is a software check. An order-blind comparator is motivated by [BATTLE-AMP](https://doi.org/10.1093/bib/bbag649). Avoid treating absent measurements as known negatives, as [negative sampling can dominate AMP benchmarks](https://pubmed.ncbi.nlm.nih.gov/35988923/).

**4. Uncertainty and leakage.** Split groups before fitting priors, prototypes, auxiliary scorers or normalizers. Keep repeated identities, cap variants and near analogues together. Repeat key tests by publication where possible. Record the pretraining corpus and any overlap. Macro-average the two directions within each species pair, then the two within-group pairs, showing individual results. Use the same held-out groups and multiple seeds. Bootstrap groups for paired differences between models. Report training and sampling time, sample counts and uncertainty separately. If the ranking changes by pair or uncertainty is large, state that there is no clear winner.

**Implementation order.** The [course guide](Final%20Project%20Guide.pdf) calls for a timed checker, a student-GPU smoke test, tracked runs, an exact and near-copy audit and a comparative extension. Week 16 freezes the manifest and group split, week 17 establishes A/B and trivial controls, week 18 evaluates generated outputs and leakage, week 19 completes the selected ablation and report. Keep the chemistry checker explicit given the guide's non-token structural criterion. Verify citations and record AI assistance in the course log.
