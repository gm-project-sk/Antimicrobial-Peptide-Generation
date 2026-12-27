# AMP project handoff for a new chat

**Snapshot on 27 December 2026** · Repository `Antimicrobial-Peptide-Generation` · Local Git revision `061c5794` plus uncommitted work

This is a self-contained summary of the project conversation. The relative links open supporting material in the repository. It records research questions, evidence, proposals and unresolved choices. The teaching examples below are fictional.

## Paste this into a new chat

> We are planning a university final project on organism-conditioned antimicrobial peptide (AMP) generation. We are currently focused on linear peptides and on understanding what different organism embeddings contribute beyond a species identifier. I care about **why** representations behave differently, whether the model actually uses them, and whether the apparent gain survives fair evaluation. We have read AMPHORA, KPPepGen, PathoMIC and other papers. Our intended primary database is DBAASP. We are open to established pretrained encoders. The exact architectures, label resolution, MIC conditioning and evaluation shortlist are still open. Please read this handoff and the relevant local files before treating a proposal as decided. Continue from my next question. Explain technical ideas with motivation, inputs, numbered steps, a small worked example, the formula, interpretation and failure cases. Cite exact paper figures or tables and tell me when something is uncertain.

## Where we left off

The latest topic was **how to evaluate two trained generators that use different organism embeddings**. The most recent request was about teaching style. I supplied a detailed explanation of Coverage as my preferred example. The reply used Density and showed how Precision, Recall, Density and Coverage disagree. The resulting [metrics index](metrics.md) links six new lessons. They are available to study. We have not selected a winning embedding or completed a full comparison.

One natural continuation, if I have not specified something else, is to walk through an evaluation metric with me using a small numerical example, then explain what its value could establish in a paper. I already have a large list of metrics. My current priority is understanding them.

## How I prefer to learn

- Give an honest assessment of feasibility and scientific value. Distinguish my requirements, past suggestions, actual project results and results reported in papers.
- Avoid compressing each method into a single sentence or a jargon-heavy comparison table. Use tables for calculations or quick reference after explaining the concept.
- Explain the problem first. What mistake could an apparently sensible metric make? How does the new metric address it?
- State what is given, what changes, what stays fixed, and what comes out. Define unfamiliar terms and every mathematical symbol. Walk through the arithmetic with small numbers.
- Include the range, units, whether higher is better, what a high score could hide, and when a score is undefined. Say which quantities are measured, predicted or inferred.
- In diagrams, guide me panel by panel. Explain axes, colors, individual points and denominators. For neural networks, distinguish pretraining, training and inference, along with frozen versus trainable components.
- For paper releases, distinguish architecture descriptions, actual files, checkpoints, raw features, projectors and final exported embeddings. If anything has not been verified, say so explicitly.
- I like Markdown study notes in the repository. I also appreciate a worked example directly in the chat.

## Project direction and decision status

**Firm constraint.** The target organism must be part of the research question. Generic AMP generation alone does not meet our aim. The target is the organism against which a peptide was evaluated, which may differ from the organism that produced it.

**Current direction.** We first considered nonlinear peptides, including cyclic or disulfide-linked structures and GNNs. I wanted a precise structural output domain and a meaningful interpretation for every edge. We later shifted our attention to linear AMP generation. A graph describing organisms is different from a graph describing peptide bonds. A linear sequence can still have a 3D structure. The earlier nonlinear work remains available in [the graph review](papers/graph-study/README.md) and [the architecture notes](architecture-study.md).

**Working research question.** When does a representation convey useful information beyond organism identity, what evidence explains that difference, and how much does the answer depend on architecture? I prefer this over a leaderboard of model scores. A carefully supported negative result could be valuable.

**Proposals, still open.** We discussed autoregressive models, VAEs, flows, score-based models, diffusion, graph approaches, conditioning mechanisms, multimodal information, different losses and evaluation. The [linear study](linear-amp-study.md) proposes a narrower core with architecture dependence as a possible extension. A [separate pilot note](linear-amp-pilot.md) describes a narrower two-label question. These documents are alternatives at different scopes. An earlier project at [tvani2/AMP_Generation](https://github.com/tvani2/AMP_Generation) was a comparison point for scope and contributions. It is not our specification.

**Organism resolution.** Species-level analysis has been the main working assumption. Strain-level conclusions require evidence that the records and input features distinguish strains. Two records pointing to the same representative genome and description can be indistinguishable to an encoder. The final roster and level of aggregation remain open.

**MIC.** Minimum inhibitory concentration can appear in the data, be supplied as a requested numerical condition, or be an outcome used for evaluation. These roles differ. Both an organism-only model and an organism-plus-MIC model are organism-conditioned. A numerical adherence error requires a request and a comparable outcome. A predictor gives a proxy. Similarity to database records, recoverable labels and input sensitivity cannot establish experimentally measured activity or selectivity.

**Pretraining.** I expect to reuse established pretrained general embedding models where possible. Training our own downstream model and keeping a pretrained encoder fixed are compatible. No particular checkpoint or fine-tuning policy has been finalized. The cost of obtaining the original features, storing the vectors and repeating complete training runs are separate budget items.

## The central conceptual distinctions

1. **Information source versus encoding algorithm.** Taxonomy, text, sequence, protein collections, traits, ecological context and earlier observations describe different things. Ancestor indicators, distance profiles, PCA, random walks and GNNs can all describe one tree. Several algorithms on the same tree do not supply independent biological evidence.
2. **Identity versus meaning.** A one-hot code followed by a free linear map can implement a lookup. A stable random vector can still identify a familiar organism. A comparison to arbitrary IDs helps interpret claims about semantic information.
3. **Available information versus actual use.** A probe or a nearest-neighbor score asks whether something can be read from a representation. A sensitivity analysis asks whether output changes. Conditional fidelity asks whether its distribution changes in the appropriate direction.
4. **Architecture versus representation.** If both factors change between two systems, the result compares the complete systems. Attribution to an embedding requires a comparison within an architecture. Architecture dependence is the difference between the within-architecture gains.
5. **Conditioning versus later selection.** A downstream evaluator can change which outputs are retained even when the generator never saw the label. Raw and selected collections support different conclusions.
6. **Descriptive metadata versus prior outcomes.** A taxonomy edge records membership. A graph of reported associations may already contain the answer being evaluated. Frozen representations can retain information from pretraining. A missing measurement is unknown. Overlapping source records raise a concern but do not prove checkpoint leakage.

## Paper findings we keep referring to

### AMPHORA

The [local preprint](papers/conditional/04-AMPHORA.pdf#page=9) and [diagram walkthrough](reading-amphora-kppepgen.md) explain the four stages. Stage 1 aligns representations, Stage 2 learns a compact sequence representation and decoder, Stage 3 learns an unconditional flow over the compact representation, and Stage 4 introduces organism context. A projector maps existing features into another coordinate system. Equal vector widths alone do not guarantee alignment.

- [Figure 2c–e](papers/conditional/04-AMPHORA.pdf#page=10) scores four **broad classes**. Macro F1 was 0.335 for class alone, 0.373 with genome, 0.379 with text, 0.391 with both and 0.270 after global shuffling. These values cannot be read as species accuracy.
- Figure 2f uses paired input changes. The two genome comparisons changed 36 and 26 of 130 outputs, while the text comparisons changed 113 and 115. Those 130 rows came from 26 pairs and five sampling seeds. They are not 130 independent model fits. Panels g–i concern internal influence.
- [Figure 3a](papers/conditional/04-AMPHORA.pdf#page=11) is the separate 12-species analysis. The reported mean matched-to-alternative ratio was 1.075 and the mean probability difference 0.00613. These are representation-space assignments against reference sets including training and validation examples. A ratio of 1.075 does not mean a measured 7.5% biological improvement.

### KPPepGen

[Figure 1b–c](papers/conditional/01-KPPepGen.pdf#page=3) distinguishes a Gene Ontology graph of concepts and annotations from a pathogen graph with organism categories and recorded associations. The paper's pathogen prompts are derived from the latter. [Figure 3c–d](papers/conditional/01-KPPepGen.pdf#page=6) concerns top-1 prompt retrieval and peptide embedding separation. The published description leaves some uncertainty around the query split, multiple labels and the space in which silhouette was computed.

The [release audit](organism_comparison/kppepgen-release.md) found initial text features and one checkpoint with both peptide and organism-side weights. It did not locate a final prompt table in the audited release. A projector name and an input shape differed from the checked code. Reproduction remains unverified. The [overlap audit](organism_comparison/kppepgen-overlap.md) found substantial shared annotations with local records. The checkpoint's exact exposure remains uncertain.

### PathoMIC

[PathoMIC](papers/organism-studies/07-PathoMIC.pdf#page=4) is a prediction benchmark. SP uses text and a learned adapter. GNN uses text, taxonomy and an explicit readout of species, genus and family. GNN-RI retains the taxonomy and stable random node identities. Shuffle permutes training observation labels once while leaving validation and test labels correct. It does not shuffle the tree.

[Figure 5](papers/organism-studies/07-PathoMIC.pdf#page=11) and [Table 2](papers/organism-studies/07-PathoMIC.pdf#page=8) illustrate why representation quality and downstream performance can disagree. The adapted text model had 79.79% genus purity and 0.1528 few-shot MSE. The graph models had 99.65% and 97.87% purity and 0.1675 and 0.1677 MSE. The zero-shot ranking differed. The purity calculation used the original normalized vectors and the 282 names with a same-genus peer. The GNN comparison cannot isolate the contribution of topology alone.

### Additional papers

[The evaluation paper guide](evaluation-paper-guide.md) covers OmegAMP, AMPGAN v2, BioAMPify, M3CAD, ApexOracle, seqme and general ML evaluation work. OmegAMP illustrates numerical control and reference-dependent novelty. AMPGAN v2 illustrates collapse despite satisfying a condition. BioAMPify illustrates how output formatting can dominate validity. M3CAD illustrates high novelty alongside low diversity. ApexOracle compares molecular fingerprints, which differ from string edits. [The generation bibliography](representations/amp-generation-paper-list.md) and [organism representation reference](representations/organism-representations-reference.md) collect sources.

## Data and feasibility evidence

- [DBAASP snapshot](dbaasp_download/run_summary.json) recorded 25,542 entries. This is a snapshot count, not a count of independent measurements, unique sequences or species. DBAASP is the intended primary source. [DRAMP comparison](organism_comparison/README.md) and [GRAMPA comparison](dbaasp_grampa_comparison/README.md) are preliminary name and coverage audits. A name match cannot establish strain identity or dataset independence.
- [Taxonomy audit](organism_comparison/graph-feasibility.md) recorded 601 matched bacterial species, 332 with records passing one linear screen and a larger tree with 985 nodes. Counts depend on filtering and name mapping. In the original four-label panel there were zero same-genus pairs. In the nine-label panel there was one. A within-panel same-genus diagnostic has almost no evidence there.
- [Predictor audit](amp-predictor-audit.md), [frozen evaluator notes](frozen-amp-predictors.md) and [reliability notes](predictors/reliability.md) are separate workspace resources. A retrospective evaluator check is different from validating generated outputs.
- [OmegAMP timing notebook](smoke_tests/02_omegamp_diffusion_smoke.ipynb) recorded five epochs on a Tesla T4. It averaged 9.60 seconds after warm-up and extrapolated about four GPU-hours for the much longer run. It used a smaller parameter count than the paper's table, a constant dataset label and an incomplete evaluation workload. [MMCD timing notebook](smoke_tests/03_mmcd_multimodal_smoke.ipynb) is a separate short training and validation check. Neither timing test establishes the budget for all comparisons, model convergence or a scientific winner.
- The [Final Project Guide](Final%20Project%20Guide.pdf) describes 60% proposal and qualification, 40% execution, an 8–10 page report, a four-week execution period, verification of primary sources, an AI usage log, automated validity and memorization checks, resource accounting and W&B tracking. Its free-tier four-hour figure is an example. The page 4 structure requirement and the rule-bound sequence example on page 13 deserve careful reconciliation. Dataset terms, full feasibility and formal qualification should be confirmed before describing them as settled.

## Evaluation lessons and current example

The [A/B walkthrough](evaluation-walkthrough.md) asks which model reproduces the distribution associated with each recorded label. Its proposed headline measure is mean per-label discrepancy with equal label weights, accompanied by coverage, validity, copying, individual results and uncertainty. This is a proposal. Pooled fidelity, label recovery, sensitivity and representation geometry each answer a different question. A classifier may recognize a caricature more easily than it recognizes the real data.

1. [PRDC neighborhoods](metrics/01-neighborhoods.md). Four real points at 0, 2, 10 and 12, three generated points at 0.5, 1.5 and 30, and one nearest neighbor. Precision is 2/3, Recall is 1, Density is 4/3 and Coverage is 1/2. The generated outlier at 30 has radius 28.5 and inflates Recall. Coverage fixes that particular failure by using real radii. It remains sensitive to sample counts, choice of neighbors and rare groups. The published implementation uses a strict boundary.
2. [Sample-level scores](metrics/02-samples.md). Validity, uniqueness, training overlap, exact novelty, internal diversity, nearest training distance, near-copy rates and Vendi score.
3. [Distribution comparisons](metrics/03-distributions.md). MMD and MMD², Gaussian Fréchet distance, Wasserstein-1 and Jensen–Shannon divergence.
4. [Conditioning](metrics/04-conditions.md). Conditional fidelity, label recovery, confusion matrices, balanced accuracy, macro F1, paired changes, enrichment, ratios and numerical request errors.
5. [Embedding diagnostics](metrics/05-representations.md). Nearest-neighbor purity, silhouette, cosine similarity, RSA, CKA, effective rank and probe selectivity.
6. [Comparisons and uncertainty](metrics/06-comparisons.md). Gains against controls, architecture interactions, variation across training runs and paired confidence intervals.

For embeddings, [start with the worked examples](representations/organism-representations.md), then read [graphs](representations/organism-graphs.md) and [other sources of evidence](representations/organism-evidence.md). The local examples in `work/` illustrate AMPHORA, ApexOracle, conditional fidelity and label recovery. These are teaching aids.

## Open decisions to preserve

The exact scientific claim, label resolution, data scope, inclusion of a numerical condition, final architecture and embedding choices, evaluation shortlist, evidence for generalization, and total resource budget remain open. The evidence so far supports a worthwhile course research question. A claim of unique publication novelty or experimentally established activity would go beyond the discussion.

**Workspace continuity.** At the time of this handoff, `metrics.md` had local changes. The six lesson files, both evaluation guides, four organism representation guides, the latest interactive example and this handoff were untracked. A fresh clone may omit them. Open the same working folder in the new chat if possible. This file contains the context needed to resume the conversation independently of the local links.
