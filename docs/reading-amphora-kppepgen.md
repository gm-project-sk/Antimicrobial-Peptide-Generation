# Reading the AMPHORA and KPPepGen diagrams

Open [AMPHORA, Figure 1, PDF page 9](../papers/conditional/04-AMPHORA.pdf#page=9) and [KPPepGen, Figure 1, PDF page 3](../papers/conditional/01-KPPepGen.pdf#page=3). Page numbers refer to the copies in this repository.

| Question | AMPHORA | KPPepGen |
|---|---|---|
| What represents the organism? | Separate class, genome and description inputs | A learned vector called a pathogen prompt |
| What changes during generation? | Continuous hidden representations of sequence and predicted structure | An ordered sequence of categorical symbols |
| What does the model learn to predict? | A direction of movement in a continuous space | Information needed to recover plausible symbol identities from a corrupted sequence |
| Where do the final letters come from? | A sequence decoder | The clean end of the reverse diffusion process |

## How to read the symbols

- **Training** changes model parameters using examples. **Inference** uses learned parameters. During generation the changing object is a sample.
- An **encoder** reads an object and represents it as numbers. An **embedding** is a vector of such numbers. A **decoder** translates a hidden representation into a readable output.
- A **condition** is extra information supplied to a model. A **latent** is an internal numerical representation. One describes the context, the other can represent the object under construction.
- A **residue** means one amino acid at one position. **L** is the number of positions. A grid marked **L × d** holds a vector of width **d** for each position.
- The flame indicates trainable parameters, the snowflake indicates frozen parameters, and KPPepGen's slider icon indicates fine-tuning. A frozen encoder still processes inputs. Its weights stay fixed during the illustrated stage.

## AMPHORA · Figure 1

**Panel a is a component map. Panel b is the learning history.** The lower row of panel b runs from Stage 3 on the right to Stage 4 on the left.

| Where to look | What the authors are trying to learn |
|---|---|
| Left, smORFLLM | How to represent short sequences in context. A small open reading frame (smORF) is a short stretch of genetic material that could encode a peptide. The figure shows its translated amino-acid sequence. Biophysical priors are predefined features supplied alongside the learned representation. |
| Stage 1, colored dots | Can different kinds of records be compared? Each encoder has a different numerical language. Projection blocks map them into a common space. Contrastive alignment encourages related representations to have greater similarity. |
| Stage 2, two output heads | Can compression keep both the original letters and the richer information in the encoder? The sequence decoder checks the letters. The preservation head checks the original hidden vectors. |
| Stage 3, blue and purple rows | Can the generator model sequences and their predicted spatial context jointly? Blue represents sequence, purple represents information derived from OmegaFold. The square map concerns relationships between residue positions. It does not specify chemical bonds. |
| Stage 4, colored condition slots | How does the generator respond to different sources of context? The slots keep the sources distinguishable. Their separate depiction does not establish that they contain statistically independent information. |

**Generation.** In panel a, look at the central flow model and follow its arrow back toward the decoder. Flow matching teaches a model which direction to move at intermediate points in a continuous space. The evolving hidden representation eventually becomes readable through the decoder. The known sequence on the left illustrates how representations are learned. A new generation does not require a completed example to copy.

**A subtlety.** In Figure 1b the pretraining block and Stage 1 have separate roles. The snowflake is a simplified picture. The methods on page 14 describe limited adaptation of the peptide encoder during alignment.

## KPPepGen · Figure 1

**Panels a–c explain where the prompt comes from. Panel d explains the generator.**

The [Figure 1c release inventory](../organism_comparison/kppepgen-release.md) maps each block to the authors’ published files. The checkpoint contains peptide and organism weights. The colored prompt vectors on the right have no separate export in the release.

| Where to look | What the drawing means |
|---|---|
| a, three charts | Dataset composition. The charts have no trainable parameters. |
| b, the two graphs | GO means Gene Ontology, a vocabulary of biological concepts. Blue nodes represent categories and peach nodes represent entire peptides. Edges express annotations or relationships between categories. |
| c, text and sequence encoders | Descriptions and sequences have different encoders. A graph triple is a statement with a subject, relation and object. The small inset contrasts original and altered statements. The colored bars on the right are learned numerical prompts. |
| d, horizontal arrows | A clean sequence is on the left and noise is on the right. Read left to right for corruption and right to left for generation. The superscript on S labels a noise step. |
| d, lower box | A magnified view of a denoising decision. The adapter connects the prompt to the sequence model. The two rows show predictions under specific and general context. The merging arrows depict classifier-free guidance. |
| e, separate branch | The authors examine variation of an existing input. This is a different evaluation setting from generating a new example. |

**Training versus generation.** During training the original symbols are available, giving the model a reference for learning how to undo corruption. During generation the original is unknown. The reverse process works with probabilities over possible symbols. The curved arrangement of letters is a drawing of an ordered sequence, not a physical folding trajectory.

## A memory aid from outside biology

Imagine a music model. A knowledge graph might connect a song to a genre and the genre to a broader category. A prompt is a vector representing that genre. Discrete diffusion resembles recovering notes in a corrupted musical score. Latent flow resembles moving through continuous sound representations before a decoder writes out the notes. Both models can respond to the same genre label while working on very different internal objects.

## What the figures establish about embeddings

- [AMPHORA, Figure 2, page 10](../papers/conditional/04-AMPHORA.pdf#page=10) compares unconditional backbones first, then investigates the context inputs on one selected backbone. Panel c concerns broad target-class assignment. Panel f concerns sensitivity to changed context.
- [KPPepGen, Figure 3c, page 6](../papers/conditional/01-KPPepGen.pdf#page=6) compares three prompt representations through top-1 label recovery. The question is whether the recorded label ranks first in embedding space.
- A change in output shows sensitivity. Recovering a label shows that label information is detectable. Establishing biological activity for a new sequence requires independent measurements.

Primary papers and background reading — [AMPHORA preprint](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1), [KPPepGen](https://pmc.ncbi.nlm.nih.gov/articles/PMC12591163/), [Flow Matching for Generative Modeling](https://arxiv.org/abs/2210.02747), [Structured Denoising Diffusion Models in Discrete State-Spaces](https://proceedings.neurips.cc/paper_files/paper/2021/hash/958c530554f78bcd8e97125b70e6973d-Abstract.html).
