# Organism-conditioned generation on disulfide scaffolds

For direct AMP precedents and the distinction between a target-specific screen and a target-conditioned generator, see [Has anyone already done this?](precedents.md).

## Decision

I recommend a **small study of sequence generation on supplied disulfide graphs** if a graph contribution is central to the project. Treat transfer to unobserved peptide families as an empirical question. If the project must discover the bonds too, or needs a robust comparison of several independently trained generators, choose the [linear study](../../docs/architecture-study.md) with the graph comparison as a separate exploratory result.

**Research question.** For a given target species, reported MIC band and peptide scaffold, does passing information along disulfide bonds improve prediction of unseen residue labels and the model's ability to distinguish measured species–activity assignments?

A scaffold here is a length plus a sorted set of undirected disulfide pairs. The underlying backbone is a directed path from the N to C terminus. Each bridge uses two distinct cysteine sites and each site belongs to at most one bridge. No geometry or spatial contact edges are implied. Preserve terminal state separately. The output is a **new labelling of a supplied graph**. Its sequence can be new even when its topology was seen in training. This scope permits a structural checker but cannot establish actual folding, bridge formation or antimicrobial efficacy.

## Reference architecture and reading order

I found precedents for each component. I could not verify a paper using this exact combination of a 2D bond graph, supplied disulfide pairing, organism and MIC labels. The previous student's [PepDiffusion adaptation](https://github.com/tvani2/AMP_Generation) starts closer to its reference implementation than this proposal does.

| Read | Evidence from the paper | Role and limitation |
|---|---|---|
| 1. [GraDe-IF, NeurIPS 2023](GraDe-IF.pdf) · [proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/file/20888d00c5df685de2c09790040e0327-Paper-Conference.pdf) · [code](https://github.com/ykiiiiii/GraDe_IF) | Figure 1 and the methods describe diffusion over amino-acid node labels on a fixed protein graph. The CATH 4.2 split has 18,024 training, 608 validation and 1,120 test proteins. | **Main architecture reference.** Retain the fixed graph and categorical label-generation task. Its equivariant network uses 3D structure and additional features unavailable here. Using typed 2D covalent edges and a species condition changes its inputs and denoiser substantially. Do not claim to reproduce its published scores. |
| 2. [InversePep, Briefings in Bioinformatics 2026](InversePep.pdf) · [article](https://doi.org/10.1093/bib/bbag277) · [code](https://github.com/drugparadigm/InversePep) | Figure 1 and the data section describe peptide inverse folding with geometric graph features and diffusion. The authors report 38,280 structures from Propedia and SATPdb. | Most direct **peptide** precedent for sequence generation on a supplied backbone. Their inputs include coordinates. Their 38,280 structures do not constitute an organism-labeled AMP training set. |
| 3. [CP-Composer, ICML 2025](CP-Composer.pdf) · [proceedings](https://proceedings.mlr.press/v267/jiang25d.html) · [code](https://github.com/jdp22/CP-Composer_final) | Figure 1 and the constraint definitions distinguish disulfides, head-to-tail closure, staples and bicycles. The model uses geometric constraints and learns from linear peptide data. | Strongest reference here for **specified cyclization constraints**. Its target is a binding pocket. A bacterial species label does not supply pocket geometry. Its results do not establish that linear-to-disulfide transfer works on DBAASP. |
| 4. [Zhao et al., PLOS Computational Biology 2025](Pathogen-targeted.pdf) · [article](https://doi.org/10.1371/journal.pcbi.1013833) · [code](https://github.com/David-WZhao/AMPGen) | Figure 1 describes a conditional VAE and latent diffusion with GRAMPA data for E. coli and S. aureus, plus separate MIC predictors. | Closely related **organism-conditioned AMP** reference and possible linear comparator. Uses sequence representations. Its computational evaluation does not validate new assays. This is a different work from the repository's existing 12-AMPGen PDF. |
| 5. [APCyc, 2026 preprint](APCyc.pdf) · [manuscript](https://arxiv.org/abs/2606.12991) · [code](https://github.com/HKUSTGZ-ML4Health-Lab/APCyc) | The model represents cyclization sites and linkage types and learns where to close a peptide in a protein-pocket setting. | Reference for the **more ambitious task** of generating connectivity. The supervision and target differ substantially. Keep this as future work. |

### Additional references for specific decisions

- [ProteinMPNN, Science 2022](https://doi.org/10.1126/science.add2187) is an autoregressive graph-to-sequence alternative. It also expects backbone coordinates. Comparing two different structural inputs would obscure a comparison of the generation algorithms.
- [GraphMAE, KDD 2022](https://arxiv.org/abs/2205.10803) supports the idea of masked node-feature recovery. It is a representation-learning method. A reconstruction score alone cannot show generation from a scaffold without sequence context.
- [DiGress, ICLR 2023](https://arxiv.org/abs/2209.14734) jointly changes categorical edges and nodes. That additional task is unnecessary when all bonds are given.
- [Fariselli and Casadio, 2001](https://pubmed.ncbi.nlm.nih.gov/11673241/) frame disulfide connectivity as a matching problem. Their task predicts connectivity. A supplied scaffold makes that a validity condition instead.
- For comparisons to existing local papers, [KPPepGen](../conditional/01-KPPepGen.pdf) uses pathogen prompts and [OmegAMP](../conditional/02-OmegAMP.pdf) includes example-subset conditioning. [AMPHORA](../conditional/04-AMPHORA.pdf) illustrates condition shuffling and same-noise swaps.

## What data are actually available?

Computed from the **local 25,542-record DBAASP snapshot**. The [coverage audit](../../data_preprocessing/audit_coverage.py) defines identity and measurement filters. The [scaffold audit](../../data_preprocessing/audit_scaffolds.py) adds redundancy and structure coverage. Run both from the repository root with Python 3.

```sh
python3 -B data_preprocessing/audit_coverage.py
python3 -B data_preprocessing/audit_scaffolds.py
```

The scope is 5–50 standard uppercase residues, a single chain, no unusual residues or N-terminal modification, free or amidated C terminus, and explicit cysteine–cysteine bridge annotations without bond notes. A blank note does not guarantee experimental confirmation. Distinguish sequences from identities, which also retain bonds and cap state. A PDB reference means only that the record links to a PDB entry. It does not verify an exact structure match, exclude other possible sources of coordinates, or count simulated models.

| Disulfide subset | Identities | Sequences | Scaffolds | 80% sequence groups | Identities with PDB reference |
|---|---:|---:|---:|---:|---:|
| All eligible | 1,906 | 1,869 | 643 | 749 | 139 |
| Numeric MIC for at least one target species | 1,125 | 1,102 | 309 | 404 | 64 |
| Numeric MIC for both | 684 | 667 | 188 | 244 | 40 |
| Matched reported context | 673 | 656 | 184 | 237 | 37 |
| Matched, single bridge | 531 | 522 | 121 | 184 | 16 |
| Matched, multiple bridges | 142 | 134 | 63 | 56 | 21 |
| Matched, consistent large-contrast direction | 280 | 272 | 83 | 110 | 22 |

Here the two species are E. coli and S. aureus. Matching requires the same record, reported reference, medium and unit. It pools strains and leaves possible assay differences. Only exact positive numeric MIC observations in µM or µg/ml count. Excluding inequalities may introduce selection bias. Within each context compare species medians. The last row requires at least one fourfold difference without an opposing fourfold contrast elsewhere. This descriptive threshold is not a clinical breakpoint.

**Grouping method.** Across all eligible disulfide sequences, link strings with normalized edit similarity at least 80% and take connected components. Similarity is one minus unit-cost Levenshtein distance divided by longer length. Count components represented in each subset. These are proxies for related sequences, not experimentally established families. Membership can chain through intermediate sequences. At 70%, 80% and 90%, the 673 matched identities span 166, 237 and 347 groups. If linear sequences are used for transfer, recompute groups across the combined pool before splitting.

### Which claims can this sample support?

1. **Generating sequences on a supplied scaffold is a defensible pilot.** Of the 184 matched scaffolds, 123 occur only once, but a few are common. Five account for 260 of 673 identities. For 484 matched identities on 42 scaffolds, that scaffold also occurs in another matched sequence group. Including observations for either species raises this to 509 identities on 53 scaffolds. These are upper bounds on familiar-scaffold test coverage, since one fold can hold out multiple groups.
2. **Learning alternative pairings is weakly supported.** Strip pair assignments from each scaffold, keeping length and the set of bonded positions. Only 1 of 182 such patterns in the matched set, and 15 of 622 in the entire eligible set, has multiple observed pairings. This does not rule out generalization across patterns. It does prevent a substantial comparison of competing pairings at otherwise fixed positions.
3. **Species effects are harder to separate from scaffold effects.** Of 280 large-contrast identities, 165 have lower MIC for E. coli and 115 for S. aureus. Only 12 scaffolds, covering 125 identities, contain examples in both directions. Only 14 multi-bridge examples have lower MIC for S. aureus. Treat this subgroup as exploratory. A model can exploit scaffold frequencies without learning differences between sequences within a scaffold.
4. **The 3D version is a different data project.** Just 37 of the matched identities carry a PDB reference. A coordinate-dependent baseline would require a separate structure audit and would test a much smaller subset. Avoid comparing scores on this subset with a model evaluated on all 673.

## A controlled project that fits these data

Use a single graph denoising architecture inspired by GraDe-IF. Hold the species input, MIC representation, scaffold selection, endpoint flags and train–test groups constant across two variants.

| Comparison | What changes | What a difference would mean |
|---|---|---|
| Backbone-only vs bridge-aware | Add direct messages along the supplied disulfide edges. Both variants see which sites are bonded. | Benefit of the extra message paths. With one bridge, endpoints already determine the edge. |
| True vs shuffled species assignments | Shuffle assignments within paired records on a matched-only control run. | Whether the model benefits from correct species information. |
| True vs alternative pairing on multi-bridge cases | Keep endpoints and change pairing as a diagnostic only. | Sensitivity to the specified edges. Synthetic alternatives do not establish the biological effect of rewiring. |

**Primary structural measure.** Compare held-out masked-residue log loss on non-fixed positions, paired on identical masks and aggregated by sequence group. Report familiar and unseen scaffolds separately. Do not give either model credit for reproducing cysteines fixed by construction.

**Organism measure.** Use the [observed versus swapped MIC assignment test](../../docs/architecture-study.md) on held-out groups. Report both directions, a scaffold-only baseline and a separate result for the 12 scaffolds with both directions, with counts after splitting. Use group-level uncertainty intervals. A win over a backbone-only model can coexist with no demonstrable species effect.

**Generation measure.** Withhold all variable residues, preserve only the supplied scaffold and conditions, and sample full labelings. Report uniqueness, exact matches, nearest training-sequence distance, and validity, identifying rules enforced by construction. Keep reconstruction, generation and real-world activity claims separate.

**Decision before full training.** Inspect grouped folds for support in both directions and coverage of familiar scaffolds. Run the [course guide](../../docs/Final%20Project%20Guide.pdf) smoke test. If results depend on one scaffold or the paired control is uninformative, keep the graph result exploratory and make the organism comparison on the 4,324 matched linear identities primary. The same screen gives only 45 matched head-to-tail rings.

## Other datasets and what they can add

- **[DBAASP](https://doi.org/10.1093/nar/gkaa991)** remains the primary source for positional bonds plus measured target activity. Follow its [attribution terms](https://www.dbaasp.org/terms-and-conditions). The main bottleneck is the intersection of those annotations.
- **[DRAMP 5.0](https://doi.org/10.1093/nar/gkag989)** is the first external source to investigate. It reports 22,298 FASTS annotations and includes disulfide and head-to-tail chemistry. The structures derive from annotations. Only count additions after checking endpoints, target names, assay types, units, publications and overlap. The download page was inaccessible during this review. No extra rows are assumed.
- **[GRAMPA snapshot from the other thesis](https://github.com/tvani2/AMP_Generation/blob/main/data/raw/grampa.csv)** includes a database-of-origin field. I counted 38,310 of 51,345 rows labeled DBAASP and 4,540 DRAMP. The file has no dedicated paired endpoint columns. It cannot serve as an independent external benchmark without deduplication and chemical verification.
- **[DSDBASE 2.0](https://doi.org/10.1093/database/baac005)** separates native and modeled disulfide segments. It may support structural checks. It does not supply the required paired bacterial MIC panel. The Propedia and SATPdb input structures in InversePep have a similar limitation for this question.

These results are from a data audit and literature review. The PDFs were checked for title and readability. No model was trained, and the linked research implementations were not reproduced. The student guide requires independent verification of primary sources and an AI usage log.
