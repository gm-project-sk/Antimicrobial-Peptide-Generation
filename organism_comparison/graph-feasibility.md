# Can the DBAASP project use a knowledge graph for organism representation?

**Yes for a species-level taxonomy.** Use DBAASP to identify the organisms in scope and [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/datasets/taxonomy/) for their relationships. This comparison does not depend on KPPepGen weights, a Gene Ontology graph, genome downloads or a second assay database. Whether taxonomic information helps on the project’s actual task remains an empirical question.

**Proposed research question** — For species already represented in the study, does their real position in the taxonomy add information beyond a species identifier and a broad taxonomic group? Does any difference survive when similar sequences are kept together?

## One graph and four comparisons

Use a fixed, versioned roster of the **601 bacterial species** matched across the local DBAASP target names. This roster is known in advance. Connect each taxon to its closest available parent among the retained ranks. From leaf to root these are species, genus, family, order, class, phylum and Bacteria. A link means taxonomic membership. A missing rank skips a level. Each link counts as one step, so distance is a classification distance and has no units of evolutionary time.

The resulting tree has **985 nodes and 984 edges**. Only 332 species have measurements passing the project's current linear-peptide screen. The other species supply taxonomic context only. If restricted to the 332, the same rule gives 614 nodes and 613 edges. Both counts include the root. No measurement, activity value, peptide, assay count or paper identifier is a feature of either tree.

| Comparison | What it tests |
|---|---|
| Species ID alone | How much can a unique label explain? |
| ID plus phylum | Is a broad group sufficient? |
| ID plus the real hierarchy | Does the finer structure help beyond the broad group? |
| ID plus a hierarchy shuffled within each phylum | Would an arbitrary assignment of the same extra features do as well? Keep the ID fixed and permute whole species profiles. |

Keep the records, evaluation splits, representation width and comparison budget matched. Give the ID control an equally sized uninformative input where required to match parameter counts. Repeat the shuffle. Comparing the real and shuffled hierarchies is the most informative test because both encode equally many distinct labels. Keeping identity explicit also matters because 47 species in one coverage screen have only 28 distinct ancestor paths once the species itself is removed.

**Choose one primary way to represent the graph.** For an interpretable first comparison, use a compact representation of the taxonomic distance profiles. A profile is a row of distances from a species to the other species in the fixed roster. Principal component analysis (PCA) summarizes the variation across those rows. The audit checked the achievable compression from the singular values, without saving organism vectors. A separate, learned alternative is a taxonomy-only node2vec embedding, as in [DeepToA, section 2.2.2](https://doi.org/10.1093/bioinformatics/btac584). It learns which nodes occur near one another on the tree. This would be a method comparison on the same graph. Neither approach requires assay labels to define the representation.

## What the data support

The [local snapshot](../dbaasp_download/run_summary.json) has 25,542 records. Species counts are name-based estimates, with strains pooled. An eligible identity uses the [existing linear-peptide and numeric MIC screen](target-taxonomy.md). The count includes terminal state. The existence of a measurement says nothing about its strength. Restricting the name matcher to omit the historical-name fallback changed 332 to 325, 47 to 46 and left 25 unchanged.

| Bacterial subset, before any split | Genera | Genera with multiple species | Same-genus pairs | Extended tree nodes |
|---|---:|---:|---:|---:|
| Original four | 4 | 0 | 0 | 20 |
| Original nine | 8 | 1 | 1 | 33 |
| 25 species with at least 100 identities | 17 | 6 | 10 | 69 |
| 47 species with at least 50 identities | 28 | 9 | 37 | 112 |
| All 332 eligible species | 149 | 48 | 987 | 614 |

The four-species panel has six pairs, all equally distant if the tree stops at family. Higher ranks give three distances, with just one pair in each of the two closer categories. Four species are useful for a software check. They give little evidence about fine taxonomic structure.

On the fixed 601-species roster, 16 principal components account for **96.50% of distance-profile variance**. In a separate diagnostic after removing each phylum’s mean profile, 16 account for 89.66% of the remaining variation. These are in-sample summaries of tree structure. A permutation of row labels has the same spectrum. Neither number measures biological performance or proves that the labels are informative.

## Leakage and coverage

For the nine-species panel, an independent 80/20 split of distinct sequence–species pairs would give an estimated **89.65%** chance that a randomly selected test pair shares its exact sequence with training under some other species. For a sequence measured against `d` species, that probability is `1 − 0.2^(d − 1)`. The audit averages over pairs. This is an analytical expectation for one hypothetical split, not an observation about a trained model.

The second check grouped all 8,288 eligible bacterial sequence strings before evaluating panel coverage. The existing [similarity check](../data_preprocessing/audit_scaffolds.py) connects sequences at 80% normalized edit similarity and keeps connected components together across organisms. It found 3,253 components, with 512 sequences in the largest. Components are conservative duplicate controls. Chaining can connect distant sequences, and distinct components can remain biologically related.

For 100 random assignments of components to five buckets, the following counts give the number of species with at least five distinct components in **every** bucket. Five is a stress-test threshold, not a power calculation. The subsets here are fixed on the full snapshot for diagnosis only.

| Fixed subset | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Original nine | 9 | 9 | 9 |
| 25 with at least 100 identities | 22 | 25 | 25 |
| 47 with at least 50 identities | 31 | 35 | 38 |
| All 332 | 34 | 38 | 44 |

### What I would actually commit to

**Start with a provisional threshold of 100 distinct identities per species in the training partition.** Keep the 50-identity comparison as a sensitivity check. This is a planning choice based on observed coverage. It has no biological interpretation. Declare the rule before comparing models. Do not remove a species based on its test results.

I repeated the screen with each of the five buckets held out in turn, counting eligible identities from the other four only. These 500 overlapping folds are repeated checks of one dataset. Each cell shows **minimum / median / maximum** across folds.

| Training threshold | Qualifying species | Genera with multiple qualifying species | Qualifying species with ≥5 test groups | Qualifying species with no test data |
|---|---:|---:|---:|---:|
| 100 identities | 17 / 19 / 22 | 4 / 4 / 5 | 17 / 19 / 22 | 0 / 0 / 0 |
| 50 identities | 35 / 42 / 47 | 6 / 9 / 9 | 31 / 38 / 43 | 0 / 0 / 2 |

**Plan for about 19 well-covered species per fold.** All four representation comparisons must see the same species and identical splits. A sensible primary contrast is the equal-weight average across species of the real versus shuffled difference on the predeclared project metric. Inspect the contribution of each genus. With only four or five genera containing multiple species in the primary screen, a claim about transfer to new relatives would be exploratory.

These folds test data availability. They do not establish how many matched assays, suitable paired comparisons or independently confirmed outcomes remain. If the final task requires those, audit that narrower denominator before promising an effect size. The counts apply to the four training buckets together. An additional validation holdout reduces the effective training set.

## What could invalidate the comparison?

| Decision | Why it matters |
|---|---|
| Declare the target roster and taxonomy version before scoring. Keep the claim about known organisms. | The roster contains test species. That is a transductive design, meaning that the species are known up front even though the test observations are withheld. It cannot establish transfer to a species absent from the graph. |
| Keep related sequences in one partition across all species. Check exact sequence and component overlap separately. | A changed species label does not make a peptide new. A sequence split alone also does not separate publications. The current audit has no publication-disjoint result. |
| Exclude assay information from the primary organism graph. | Even an edge that only says *measured against* can encode which species a lab chose to study. Missing edges are unknown. Neither recording a measurement nor failing to record one establishes activity. |
| Treat a graph of experimental associations as a different, supervised comparison. | Any test association, reverse edge, outcome-derived similarity or whole-dataset aggregate can expose the held-out answer. A graph that has already seen the evaluation evidence cannot serve as an independent baseline. |
| Keep KPPepGen outside the critical path. | The [release audit](kppepgen-release.md) found a checkpoint mismatch. The [overlap audit](kppepgen-overlap.md) found 76.6% of the nine-species pairs in the released annotations. The overlap alone cannot identify which observations trained the checkpoint. |
| Report uncertainty across species and sequence groups. | A large collection of rows can contain only a few independent taxonomic branches. A result driven by one genus or one large sequence group needs a narrower claim. |

## Evidence from earlier work

- [PathoMIC, pp. 2, 4–5 and 7–8](https://arxiv.org/pdf/2608.26228#page=4) is the closest precedent I found. This preprint includes DBAASP among several sources. Its NCBI graph has 709 nodes and 707 edges. Its 366 target names map to 364 species nodes. It compares a taxonomy graph neural network with a control using random node features. The authors report weaker gains on entirely unseen species than on species with some examples. They study MIC prediction. This leaves the value of the same information for generation unresolved.
- [DeepPhylo, section 2.1](https://doi.org/10.1002/advs.202404277) uses PCA on phylogenetic distances for microbial representation. The audit here counts taxonomy edges. It does not assume measured evolutionary branch lengths.
- [KPPepGen, Figure 1](../papers/conditional/01-KPPepGen.pdf#page=3) includes peptide associations in its knowledge graph. That is a different source of information from organism ancestry alone. [KG-Microbe](https://pmc.ncbi.nlm.nih.gov/articles/PMC13536490/) illustrates richer typed knowledge such as ecological annotations. I have not verified independent feature coverage for this roster, so a richer external graph is optional.
- [DataSAIL](https://www.nature.com/articles/s41467-025-58606-8) discusses similarity leakage in biological datasets. [Dettmers et al.](https://arxiv.org/abs/1707.01476) demonstrate why reverse links can leak graph evaluation answers.

## Before committing

1. **Verify the output requirement.** The [student guide, pp. 4–5](../docs/Final%20Project%20Guide.pdf#page=4) lists symbolic sequences in its scope but also specifies non-grid or non-token output in its screening table. An input graph alone does not establish that a linear sequence output meets that criterion. Resolve this interpretation before committing to the project topic. The [DBAASP terms](https://dbaasp.org/terms-and-conditions) require source acknowledgement.
2. **Treat this as a data audit.** The [course smoke test, p. 7](../docs/Final%20Project%20Guide.pdf#page=7) also requires a validity check, timing and memory evidence on the chosen platform. This audit establishes neither downstream performance nor full platform readiness.
3. **Agree on interpretation before scoring.** If the true hierarchy ties the shuffled one, report no evidence for the fine taxonomy under this comparison. If both beat ID but neither beats the broad group, the extra structure has not earned the credit. A gain over both controls supports a contribution from taxonomic information within the declared cohort. It does not establish experimental activity.

## Reproducing the audit

The [audit script](../data_preprocessing/audit_graph_feasibility.py) uses the project snapshot and the [same NCBI taxdump and matching rules](target-taxonomy.md#audit-and-sensitivity). I ran it with Python 3.9 and NumPy 1.26.4. The grouped check uses 100 draws with seed 20261226. The outputs are aggregate statistics only. From the project root, supply the directory containing `names.dmp` and `nodes.dmp`.

```sh
python3 -B data_preprocessing/audit_graph_feasibility.py /path/to/taxdump --redundancy
python3 -B data_preprocessing/audit_graph_feasibility.py /path/to/taxdump --exact-only
```
