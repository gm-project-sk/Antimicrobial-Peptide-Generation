# Does an AMP generator use the requested organism?

**Recommendation for the four-week implementation window** — Compare a small autoregressive Transformer and a masked discrete diffusion Transformer on linear peptides. Use *Escherichia coli* and *Staphylococcus aureus* as the two target species. Test whether each generator can distinguish the **observed assignment of two MIC measurements to those species from the swapped assignment** on unseen peptide families. This gives the project a test with real labels even if no new assays are possible.

**If graph learning is the priority**, run the same organism test on disulfide-linked peptides. Compare the same message-passing denoiser with and without access to disulfide edges. Give both models the positions of bonded residues. This isolates what the connections add. Run one of these studies as the main project.

## Why this species pair and structural domain?

I ran [the coverage audit](../data_preprocessing/audit_coverage.py) on the 25,542 local raw [DBAASP](https://dbaasp.org/) records. Reproduce from the repository root with `python3 data_preprocessing/audit_coverage.py`. The figures below count **distinct represented peptide identities** before family splitting. A record with ten assay rows can contribute just one identity per cell.

| Coverage | Open path | Path + 1 disulfide | Path + ≥2 disulfides | Head-to-tail ring |
|---|---:|---:|---:|---:|
| Meets structural filters | 13,262 | 1,154 | 752 | 285 |
| Numeric MIC for E. coli | 6,419 | 729 | 206 | 68 |
| Numeric MIC for S. aureus | 5,515 | 618 | 256 | 57 |
| Both species measured | 4,447 | 535 | 149 | 50 |
| Both in a shared reported context | 4,324 | 531 | 142 | 45 |
| At least one such context with ≥4-fold difference | 1,413 | 184 | 97 | 11 |
| Lower MIC for E. coli only among ≥4-fold contrasts | 795 | 82 | 83 | 1 |
| Lower MIC for S. aureus only among ≥4-fold contrasts | 606 | 101 | 14 | 10 |

The last two rows exclude identities with large differences in both directions across contexts. That leaves **1,401 linear and 280 disulfide-linked** examples for a preliminary directional test, before further quality controls. The comparable linear counts for E. coli versus P. aeruginosa are 918 and 187, and for S. aureus versus P. aeruginosa they are 718 and 342. The recommended pair has more support in the less common direction. With multiple bridges alone, just 14 examples favor S. aureus. Report that subgroup descriptively.

### What the audit counted

- My proposed scope is one chain of 5–50 uppercase standard residues with matching reported length, no unusual residues, coordination or interchain bonds, an unmodified N terminus and either a free or amidated C terminus. Absence of a cap annotation is treated as unmodified. Keep the terminal state as part of identity. These are project choices and discard some data, particularly cyclic peptides.
- Start with raw JSON to reproduce this audit. The [preprocessing notebook](../data_preprocessing/00_preprocess_dbaasp.ipynb) now preserves [DBAASP's residue case](https://pmc.ncbi.nlm.nih.gov/articles/PMC4702840/) and accepts both cases of the 20 standard amino acid letters. Its `linear_backbone_candidate` flag allows rings and intrachain crosslinks. This audit requires uppercase residues, excludes bonds with nonempty notes and checks bond types and endpoints. It has not verified the molecular structures against every original paper.
- Count exact positive numeric minimum inhibitory concentrations (MICs) where both the group and individual endpoint say MIC. Read the reported `concentration` and `unit`. The screen omits inequalities and ranges, which can bias the sample toward measurable activity. Keep these separate for a sensitivity analysis. Untested species are missing. A tested peptide can have weak activity.
- Species are the first two words of the target name for these three binomials. A shared context requires the same raw record, nonempty reference field, named medium and unit (µM or µg/ml). Take medians within species and context. A mass-based ratio equals the molar ratio for the same peptide. Never pool absolute measurements across units. The screen pools strains and can include composite references. Before freezing labels, check strain names, references, inoculum and other assay metadata. Repeat the test on a consistent strain pair if coverage allows.
- Fourfold is a proposed contrast for evaluation, equivalent to two twofold dilution steps. It is neither a clinical breakpoint nor proof of specificity. Show results at alternative contrasts and report the denominators. A lower MIC for one species can coexist with poor activity against both.

## Shared organism-conditioned experiment

Represent a training observation as `(peptide, target species, MIC band, unit, length, terminal state)`. Use a shared model across species with a learned species embedding. For example, define bands by rounding log2 of the reported MIC within its unit. Keep unit explicit. Attach the condition during generation in **every** main arm. Unknown activity is never a negative label.

Use measured observations from either species for training, including those without a partner. Aggregate replicates in context, then weight observations so extensively tested peptides do not dominate. Reserve paired observations for evaluation within the held-out groups. Fix length and terminal state across paired draws using the same training-derived distribution. This prevents different length or amidation frequencies from explaining the result. Do not infer generalization to unseen species.

### The central test

For a held-out peptide x with distinct MIC bands a and b, let S(x, species, band) be the model's compatibility score, higher being better. Keep the unit, length, terminal state and any supplied graph fixed. Compare

```
observed = S(x, E. coli, a) + S(x, S. aureus, b)
swapped  = S(x, E. coli, b) + S(x, S. aureus, a)
```

If the model ignores the species or only learns separate additive species and MIC effects, the sums tie. Use mean teacher-forced log probability per residue for autoregression and negative average masked-residue cross-entropy over a fixed noise schedule for diffusion. Use identical masks and time steps for all four scores. Compare **win rates**, since the score scales differ. Count ties as half. Average across eligible contexts per identity, then macro-average across the two directions of lower MIC. Report family-bootstrap intervals, directional counts and multiple training seeds.

A model can also exploit species-specific MIC distributions. Compare with a training-only frequency baseline for species by MIC band and unit. In a stricter check, balance directions within identical unordered band pairs, units and comparable lengths where supported. Repeat training after randomly exchanging the species assignments within paired records while keeping each peptide's two measurements intact. Apply that control on a paired-only subset with a correspondingly trained unshuffled model. A global renaming of the two species would leave the information intact.

This test measures conditional fit to known measurements. **Check generation separately.** For the same length, unit, MIC band and random seed, change the requested species. Report how often outputs change, and whether their residue composition and sequence similarities move toward the corresponding held-out group. Compare those shifts to ordinary variation across seeds. A separate activity predictor is optional. Validate it on held-out paired families first, keep it independent of generation and report its outputs as estimates. A change of sequence alone provides no evidence of activity.

## A. Linear peptide generation

**Question** — Does bidirectional denoising recover more organism-dependent information than left-to-right generation at comparable model size and sampling budget?

The output is an ordered, directed path of residue nodes with peptide bonds from i to i+1 and an explicit C-terminal state. No extra edges. A checker should reconstruct the capped or uncapped molecular graph, confirm allowed valences and round-trip identity, and reject unintended closures. A token-alphabet check alone is weak for the [guide's structural criterion](Final%20Project%20Guide.pdf). The graph option is the safer choice if the course applies its non-token requirement strictly.

| Arm | Model and adaptation | What it tests |
|---|---|---|
| A1 | Small causal Transformer with species, MIC band, unit, length and cap prefix. Generate residues left to right. | A simple conditional baseline with a tractable score. |
| A2 | Similar-size bidirectional Transformer with the same conditions. Mask a varying fraction of residues during training, then iteratively unmask from a fully masked path. | Whether access to both flanks during denoising helps conditional fit and diversity. |
| A3, optional | Conditional VAE with a small sequence encoder and the A1 decoder. Feed the condition to both, sample from the prior at evaluation and check whether the decoder uses the latent variable. | Whether a global latent variable increases within-condition diversity at comparable fidelity. |

Keep positional encoding, alphabet, data, tuning effort and number of generated samples comparable. Report sampling time separately. Compare A1 and A2 first. For a smaller implementation, compare A1 with A3, sharing the decoder design. Use a common generation evaluation for A3 and avoid comparing reconstruction from a known peptide with de novo samples.

The [GPepT study](https://doi.org/10.1021/acsmedchemlett.5c00375) illustrates autoregressive monomer modeling with E. coli fine-tuning. [HydrAMP](https://doi.org/10.1038/s41467-023-36994-z) supplies the cVAE precedent with E. coli MIC labels. [ProT-Diff](https://doi.org/10.1002/advs.202406305) uses protein-language-model representations. A2 is a proposed lighter [masked discrete diffusion](https://arxiv.org/abs/2406.07524) adaptation. These are architectural inspirations, not replication claims.

## B. Non-linear peptide generation

**Question** — Given an organism and a covalent scaffold, does a message-passing network benefit from knowing which residues are bonded?

Use a directed path plus a **nonempty matching of cysteine sites**. This is a non-linear covalent graph with a linear backbone. One bridge gives one independent cycle, and k bridges give k independent cycles. There is no tree or 3D contact map here.

```
position     1 → 2 → 3 → 4 → 5 → 6 → 7 → 8
                 └───────────────┘
backbone     directed peptide edges i → i+1
bridge       undirected disulfide edge {2,6}
```

Each node has a residue label. A bridge joins two distinct cysteine side chains, each used at most once. Free cysteines are allowed. Retain bond types even between adjacent positions. In DBAASP accept only DSB / SSB / CST for these extra edges. Do not use spatial proximity as a surrogate for covalent connectivity. Formal graph validity cannot certify folding or disulfide formation.

### Recommended graph experiment

1. Supply length, bridge positions and pairing, cap and organism/MIC conditions. For de novo sequence draws, choose a scaffold from a training-only library and mask all non-endpoint residues. Lock bridge endpoints to cysteine. The generator produces the remaining residue labels on the scaffold. Novel sequences on known topologies are the intended output.
2. **B1** uses a message-passing denoiser with separate forward and backward backbone relations, position features and a bonded-site flag. **B2** adds a separate relation for messages along the true disulfides in both directions. Use the same masks, site flags, model width and training budget. Score only the unfixed positions. A sequence Transformer with the site flags is an optional reference.
3. Test on held-out families. Separate familiar scaffolds from unseen scaffolds, using (length, sorted bridge pairs) as the scaffold key. For unseen scaffolds provide only that key and the generation conditions. Report residue recovery near bridge endpoints and elsewhere alongside the organism test. On multi-bridge examples, compare true pairing with a random alternative matching of the same endpoints as a diagnostic of pairing information.
4. For small training sets, share the backbone weights with the organism-conditioned linear task, then fine-tune both arms identically. Keep the family split global across topologies. If coverage after splitting is too low, report the graph comparison as exploratory.

**Why supply the scaffold?** Of 531 matched one-bridge identities, 523 have exactly two cysteines. Given the sequence and bridge count, there is only one possible pair in those cases. A high edge accuracy would be misleading. A bridge can still shorten the information path between distant regions. The multi-bridge subgroup is essential for testing pairing itself.

**If the model must generate connectivity too**, factor generation into a scaffold distribution over (length, bridge count, endpoint positions, matching) and conditional residue generation. A simple first baseline resamples complete training scaffolds. An extension predicts pairs one at a time, masking used positions and canonicalizing pair order. Lock those endpoints before generating remaining labels. Evaluate unseen scaffold frequency, bridge span distributions, matching validity and sequence novelty separately. This is substantially harder with only 121 single-bridge and 63 multi-bridge scaffold keys in the matched sample. [Disulfide matching](https://pubmed.ncbi.nlm.nih.gov/11673241/) motivates the constraint. [GraphMAE](https://arxiv.org/abs/2205.10803) motivates masked node features, and [DiGress](https://arxiv.org/abs/2209.14734) is a general node-and-edge alternative. None establishes this specific organism-conditioned method.

**If the backbone itself must be non-linear**, restrict to a directed head-to-tail ring with one terminal amide closure and no other links. Every node has one incoming and one outgoing backbone bond. Rotations represent the same molecule, reversal generally does not. Compare random-rotation sequence training with a directed cyclic GNN without an absolute origin. Only 45 identities pass the paired screen, including 11 large contrasts. Defer this branch unless more compatible assay data are secured. A branched tree would require verified branch attachment sites and bond types. The notebook's combined multichain category cannot supply that definition.

## Evidence, controls and deliverables

- **Prior work.** [KPPepGen](https://doi.org/10.1002/advs.202507457) uses knowledge-derived pathogen prompts. [OmegAMP](https://arxiv.org/abs/2504.17247) includes conditioning through example subsets. The [AMPHORA preprint](../papers/conditional/04-AMPHORA.pdf) tests shuffled conditions and same-noise swaps. Existing work already addresses species control. The contribution proposed here is a controlled comparison with paired measurements, family holdout and a check for trivial graph tasks.
- **Leakage.** Group all records of the same sequence, including cap and bridge variants, before splitting. Cluster close analogues globally, for example using connected components at ≥80% normalized edit similarity, defined as one minus edit distance divided by longer length. Inspect large clusters and remaining cross-split similarities. Add a publication-held-out sensitivity test. Split groups before fitting priors, evaluators or scaffold libraries. Record effective sample sizes after splitting.
- **Novelty.** Report validity, uniqueness, exact training matches and the full nearest-training edit-distance distribution per condition. Compare against held-out real peptides. For bridges also compare canonical edge lists and aligned bridge endpoints. Distinguish a new sequence, a new pairing and a cap-only change. Report validity before any rejection and separate constraints guaranteed by the decoder.
- **Decision rule.** Favor the simpler model unless the extension improves paired balanced accuracy over the baseline and label controls across seeds without increasing near-copy rates. Report uncertainty. If neither exceeds the controls, report the lack of demonstrated organism dependence.
- **Data.** Begin with [DBAASP v3](https://doi.org/10.1093/nar/gkaa991). Its [usage policy](https://www.dbaasp.org/terms-and-conditions) requires attribution. Extra unlabeled sequences cannot substitute for paired assays. Only merge external measurements after resolving overlapping publications, identity, topology, strain, endpoint and units.
- **Schedule.** Before committing, time the validator on 100+ samples and run the guide's 50-step or one-epoch GPU smoke test. Week 16 freezes the dataset and splits. Week 17 trains the baseline. Week 18 audits validity, novelty and paired scores. Week 19 adds the comparison and W&B report. Log all runs and complete the guide's human source checks and AI disclosure. This note provides a coverage audit and study design. Training, hardware tests, chemical validation and the full paper audit remain outstanding.
