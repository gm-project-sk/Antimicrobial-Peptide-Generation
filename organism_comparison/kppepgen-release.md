# What KPPepGen published for Figure 1c

**The authors published the initial text embeddings and a checkpoint with both peptide and organism weights.** The final pathogen prompt table is absent from both Zenodo archives and the GitHub tree checked here. For project planning, treat reproduction of those prompts as unverified. The checkpoint differs from the published code in two important ways.

## Reading the figure from left to right

Open [Figure 1b–c, page 3](../papers/conditional/01-KPPepGen.pdf#page=3). The snowflake and flame indicate which components changed during training. They say nothing about which files the authors distributed.

| Part of the drawing | What the release contains | What is missing or uncertain |
|---|---|---|
| Peptide and class nodes, graph edges | Sequence files, GO definitions, pathogen descriptions and the GO–GO, peptide–GO and peptide–pathogen tables. The pathogen description table also records parent groups. | No table of final embeddings for every graph node. |
| Frozen text encoder | The code identifies PubMedBERT. Zenodo v2 includes its precomputed text features in `go_prefeature.pkl` and `pathogen_prefeature.pkl`. | PubMedBERT itself is an external model. Its weights are separate from the KPPepGen checkpoint. |
| Trainable sequence encoder | The checkpoint contains the peptide input layer, Transformer and peptide projector. | No separate snapshot of the peptide encoder immediately after GO training. |
| GO subgraph | GitHub has code for GO–GO and peptide–GO training. Zenodo includes the inputs for both. | Neither stage has its own released checkpoint. The v2 model state has no `goTermProjector` or `relationProjector` group. No final GO vector table was found. |
| Pathogen subgraph | Zenodo v2 includes one pretraining checkpoint, with an organism projector called `strainTermProjector`. | Its name differs from the current code. The sequence side also has a size mismatch. |
| Triple augmentation and scoring | GitHub includes the training logic. | These operations do not constitute a separate embedding table. |
| Colored bars labeled *Pathogen prompts* | The [authors’ code](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/models/KgTripleModel.py#L354-L392) names the output `pathogen_KG_prefeature.pkl`. | That file is absent. The similarly named `pathogen_prefeature.pkl` is an earlier input. |

Panel d is a later model. GitHub includes [diffusion code](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/models/CPDiffusionModel.py). Neither archive nor the repository contains a separate trained diffusion checkpoint.

## What the single checkpoint actually contains

The model state in [Zenodo v2](https://zenodo.org/records/15660801), `source data/pep_pathogen_Triple-pretraining.ckpt`, lists **134 weight and bias tensors**. A tensor here is one array of saved numbers. These counts do not count organisms or graph nodes.

| Exact group in the checkpoint | What it represents | Tensors |
|---|---|---:|
| `input_layer` | Input layer for peptide features | 2 |
| `seqTransformer` | Peptide sequence encoder | 116 |
| `seqTermProjector` | Peptide-side projection into the shared space | 8 |
| `strainTermProjector` | Organism-side projection, using the earlier terminology | 8 |

Two differences matter when interpreting this checkpoint.

1. **The organism projector has a different name.** [The current class](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/models/KgTripleModel.py#L229-L276) expects `pathogenTermProjector`. The archive records `strainTermProjector`. All eight shapes agree with the [current organism projector definition](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/modules/triple/encode.py#L161-L181). This supports the interpretation of its role. Shapes alone cannot establish identical outputs.
2. **The peptide input layer has a different size.** The archived `input_layer.weight` has shape `[128, 121]`. The [published prompt export function](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/models/KgTripleModel.py#L371-L380) creates the model with its default shape of `[512, 121]`. The two models disagree even on a tensor with the same name.

The [open GitHub issue about these weights](https://github.com/wyky481l/KPPepGen/issues/1) raises a similar concern. It had no replies when checked on 26 December 2026. The findings above come from inspecting the files directly.

## Which initial embeddings are included?

The [GO text features](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/util/embedding/go_terms.py#L11-L39) contain **47,637 GO IDs** and 47,637 vectors of width 768. All 42,837 IDs in `go_go_triple.csv` and all 7,266 IDs in `peptide_go_triple.csv` appear in the text feature file. Eight IDs occur only in the peptide annotation table, bringing the union to **42,845 distinct IDs**. The feature file has 4,792 additional IDs. These counts establish input coverage. They cannot tell us which terms contributed to the trained weights.

The [pathogen text features](https://github.com/wyky481l/KPPepGen/blob/7b760b1e9e32da755a02943fbb836c3464d69093/util/embedding/pathogen.py#L11-L43) contain all **60 description labels** and 60 vectors of width 768. The 56 targets account for the count used in the paper. Three groups and one root make up the remaining four entries.

## Does the word *strain* imply strain-level resolution?

The [v1 archive](https://zenodo.org/records/14035605) calls its description table `strain_description.csv`. [Version 2](https://zenodo.org/records/15660801) calls it `pathogen_description.csv`. The 56 target rows have identical names, groups and descriptions across versions. Both tables also contain three group rows and a root. The root changed from *Strain* to *Pathogen*. The word *strain* in a parameter name therefore does not establish strain-level resolution.

## Evidence and limits

I checked the [paper](https://doi.org/10.1002/advs.202507457), [GitHub tree at commit 7b760b1](https://github.com/wyky481l/KPPepGen/tree/7b760b1e9e32da755a02943fbb836c3464d69093), [GitHub releases](https://github.com/wyky481l/KPPepGen/releases) and both Zenodo archive directories. The first archive has no checkpoint. The second has one.

I verified the checksums of the two feature files, the GO tables and the two description tables. I also checked the full 57,278-byte checkpoint metadata record against its stored CRC-32 (`f975c3c0`) and counted the entries in the model state separately from optimizer and training metadata. This was a static inspection. I did not run the model or verify numerical agreement with the paper.

For a separate question about how much of the project dataset also appears in the authors’ annotations, see the [DBAASP overlap audit](kppepgen-overlap.md).
