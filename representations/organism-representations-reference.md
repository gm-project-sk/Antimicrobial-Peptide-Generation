# Organism representations in AMP papers | Reference tables

[Read the worked examples first](organism-representations.md) · Literature review, 26 December 2026

**An organism representation is the information the model gets about the organism being studied.** An embedding is a numerical representation of that information. A species name, a graph and a genome are different sources of evidence. Several encoders can turn the same source into a vector.

The target organism is the one against which a peptide was evaluated. The organism that originally produced the peptide is a different entity. A genome used to *find* peptides need not describe their targets.

I reviewed the [local generation bibliography](amp-generation-paper-list.md), the project PDFs and primary sources found through scholarly and web searches. The guide distinguishes organism inputs used in generation from related prediction and microbiome work. It covers the approaches I could substantiate and is not exhaustive. The [companion guide](peptide-representations.md) covers the peptide itself.

**Finding a paper**

- For direct precedents in generation, start with section 1.
- For the difference between taxonomy, phylogeny, co-occurrence and knowledge graphs, read section 2.
- For name, text, DNA, protein, trait and ecological representations, read section 3.
- For examples, supervision, implicit target information and interpretation of controls, read sections 4–6.

## Start with three questions

Imagine that species A and B belong to one genus, and species C belongs to another. A1 and A2 are strains of A.

1. **What can the input distinguish?** A single species ID can distinguish A from B. It collapses A1 and A2. A broad category can collapse A, B and C.
2. **What says that A and B are related?** An identifier supplies no such information on its own. An ancestry graph supplies it explicitly. A text or genome representation might capture it indirectly. A graph of observations can instead say that A and B appear in similar studies.
3. **Where did that information come from?** A taxonomic parent is public metadata. An average over previously associated peptides depends on experimental observations. Both can look like a vector of the same length.

## 1. What has actually appeared in AMP generation?

These are the most direct precedents. The next sections separate additional ideas from AMP prediction and microbial representation research.

| Concept | What the input means | Where to see it |
|---|---|---|
| One-hot species ID | A has its own position in a list. A, B and C are equally distinct before the model learns anything. | [BioAMPify, p. 6](../papers/conditional/03-BioAMPify.pdf#page=6) uses six pathogen IDs. [Article](https://doi.org/10.1007/s12602-026-11022-w) |
| Learned species ID | Each species has a trainable row of numbers. Similarities can emerge from the training task. The lookup table itself contains no explicit family tree. | [AMPGAN v3, model description](https://arxiv.org/html/2606.17127v1) treats species, activity and length as distinct conditions. |
| Broad or multi-label target classes | A class groups targets, such as bacteria or fungi. A multi-hot vector can mark several groups at once. A positive flag describes recorded coverage of a peptide. | [AMPGAN v2, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC8281497/) uses target-group indicators. [AMPHORA, Figure 1](../papers/conditional/04-AMPHORA.pdf#page=9) has a separate broad-class input. |
| Text about the organism | Words describe the organism. The document can carry both factual attributes and clues to its identity. | [AMPHORA, p. 13](../papers/conditional/04-AMPHORA.pdf#page=13) uses standardized strain descriptions. [ApexOracle, pp. 3 and 9](../papers/graph-study/ApexOracle.pdf#page=9) uses model-written descriptions. Both are preprints in the versions reviewed. |
| Genome-derived representation | A numerical summary of DNA supplies information beyond the label. Its resolution depends on which genome was attached to the record. | [AMPHORA](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1) uses a pooled representation of a representative genome. [ApexOracle](https://arxiv.org/abs/2507.07862) retains multiple genome-fragment representations. |
| Learned knowledge-graph prompt | The vector incorporates relationships among organism categories and recorded peptide associations. | [KPPepGen, Figure 1b–c](../papers/conditional/01-KPPepGen.pdf#page=3) distinguishes general biological annotations from pathogen-specific knowledge. [Article](https://doi.org/10.1002/advs.202507457) |
| Example-set representation | A target is described indirectly through properties of an example collection. An organism can correspond to a distribution of conditions rather than one permanent vector. | [OmegAMP, p. 5 and Figure 2](../papers/conditional/02-OmegAMP.pdf#page=5) calls this subset conditioning. [Paper](https://arxiv.org/abs/2504.17247) |
| Multimodal context | The model receives several views of the same target. These views can contain overlapping information. | [AMPHORA, Figures 1–2](../papers/conditional/04-AMPHORA.pdf#page=9) combines class, genome and text. [ApexOracle, Figure 2](../papers/graph-study/ApexOracle.pdf#page=4) studies genome and text alongside molecular information. Its modality comparison concerns prediction. |

**Two distinctions prevent double counting.** A one-hot label followed by an unrestricted linear map selects a learned column, equivalent to an embedding lookup up to bias. A categorical token can do the same thing. A species *name* read as ordinary language can carry extra information because its words and subwords already have meaning to a language model.

**Where to look first.** [PathoMIC, Figure 3](../papers/organism-studies/07-PathoMIC.pdf#page=4) is the clearest picture of text versus taxonomy. [KPPepGen, Figure 1](../papers/conditional/01-KPPepGen.pdf#page=3) shows a different graph. [AMPHORA, Figure 1](../papers/conditional/04-AMPHORA.pdf#page=9) illustrates multiple sources at once.

## 2. Graph variants and the meaning of an edge

Two papers can both use a graph neural network (GNN) and give an edge completely different meanings. Conversely, several kinds of embeddings can describe the same graph. Some of the structures below are simple trees or similarity networks. A knowledge graph in the stricter sense can distinguish multiple named relations.

| Graph type | Meaning of a connection | Precedent and what to watch for |
|---|---|---|
| Ranked taxonomy | Species A belongs to genus G. G belongs to family F. Species A and B share a parent. | **AMP prediction.** [PathoMIC, §3.2](https://arxiv.org/pdf/2608.26228#page=4) uses NCBI lineages. One species-level leaf can stand for several labels below species rank. |
| Phylogenetic tree | Branches represent inferred descent. Branch lengths can quantify evolutionary change. | **Microbiome research.** [DeepPhylo, §2.1](https://doi.org/10.1002/advs.202404277) uses distances along a phylogenetic tree. Counting ranks in a taxonomy gives a different quantity. |
| Functional ontology | A biological term relates to a broader term, or a peptide has a functional annotation. | **AMP generation, upstream pretraining.** [KPPepGen, Figure 1b](../papers/conditional/01-KPPepGen.pdf#page=3) uses Gene Ontology (GO). A GO node describes a biological concept. GO pretraining alone does not provide a vector for each target species. |
| Organism hierarchy with peptide associations | An organism belongs to a group. A peptide has a reported inhibitory association with an organism. | **AMP generation.** [KPPepGen, pp. 11–13](../papers/conditional/01-KPPepGen.pdf#page=11) combines these facts. This gives the representation experimental supervision beyond taxonomy. |
| Bipartite or heterogeneous association network | A bipartite graph links two node types, such as peptides and microbes. A heterogeneous graph can also have other links, such as similarity within each type. | **AMP prediction.** [triAMPh preprint](https://doi.org/10.64898/2026.05.23.727347) combines association and similarity edges. Similarity and tested activity are different claims. |
| Organism label co-occurrence graph | A and B are linked because the same peptide has both target labels. The peptide itself need not be a graph node. | **AMP prediction.** [PepXML, label clustering](https://doi.org/10.1093/bib/bbaf548) embeds and clusters labels. A shared experimental panel can create a connection between distant organisms. |
| Interaction-profile similarity graph | The pattern of recorded links for A resembles the pattern for B. Similarity can be graded rather than a single yes/no overlap. | **Association prediction.** [AEPMA](https://doi.org/10.1093/bib/bbaf334) uses interaction-profile similarities and links between peptides, microbes and diseases. Equal patterns of missing data can also look similar. |
| Trait and environment knowledge graph | A has an annotated trait or appears in a particular environment. The same attribute can connect organisms from different branches. | **External microbial resource.** [KG-Microbe](https://pmc.ncbi.nlm.nih.gov/articles/PMC13536490/) integrates taxonomy, traits, functions and ecology. Coverage and annotation provenance vary. |
| Ecological interaction graph | A and B have an observed interaction in a particular environment. The context can be part of the recorded relationship. | **Microbial ecology.** [Khatbane et al.](https://doi.org/10.1038/s41598-025-27591-9) study interactions among soil bacteria. Co-occurrence in sequencing surveys provides weaker evidence than a measured interaction. |

**One example ties the differences together.** Suppose A and B share a genus. One study reports the same peptide for A and C. In the taxonomy, A and B are close. In a label co-occurrence graph, A and C are neighbors. In the bipartite graph, A and C connect through a peptide node. All three statements can hold simultaneously. They measure different kinds of similarity.

### Different ways to read one tree

| Representation | Intuition | Evidence |
|---|---|---|
| Ancestor indicators | A checklist of the groups each organism belongs to. A and B can have identical checklists if the species itself is omitted. | Transparent reference encoding. The [project audit](../organism_comparison/graph-feasibility.md) illustrates this ambiguity. |
| Distance profile | Describe A by its distance to the other organisms. PCA summarizes the main ways these profiles vary. | [DeepPhylo](https://doi.org/10.1002/advs.202404277) uses phylogenetic distances. The local audit examined taxonomic distances. |
| Random-walk embedding | Nodes frequently visited near each other acquire related representations. A lineage representation can also retain multiple ranks. | [DeepToA, §2.2.2](https://doi.org/10.1093/bioinformatics/btac584) uses node2vec on a taxonomic tree. |
| Graph neural network | A node's representation incorporates features from its neighborhood. A species representation may also include its ancestors explicitly. | [PathoMIC, §4.2](../papers/organism-studies/07-PathoMIC.pdf#page=5) compares text and fixed random initial node features on the same tree. |
| Hyperbolic representation | A geometry with increasing room for branches as one moves away from the center. It can express a hierarchy compactly. | [The Bacterial Kingdom in Hyperbolic Space](https://openreview.net/forum?id=ypn1Xnos3T) studies bacterial genome representations using species and genus structure. This is adjacent work. |

Graph construction answers **what counts as related**. An encoder answers **how that information becomes numbers**. A task metric answers **whether those numbers help**.

## 3. Text, biological measurements and ecological context

### Text has several meanings

| Variant | What the text can reveal | Example |
|---|---|---|
| Scientific name | Words in the name, especially the shared genus, can reveal identity and ancestry. | [AMPBench-MT preprint, Table 4](https://arxiv.org/pdf/2607.25518#page=15) includes a species string in language-model prediction comparisons. |
| Taxon name and rank | A phrase such as “genus G” tells the language model what kind of entity G is. | [PathoMIC, p. 5](../papers/organism-studies/07-PathoMIC.pdf#page=5) uses such labels for higher nodes. |
| Encyclopedia description | A paragraph can mix taxonomy, ecology, history and studied characteristics. | PathoMIC uses Wikipedia descriptions encoded by PubMedBERT. Its SP variant learns a task-specific projection of the text vector. |
| Standardized record | Common fields across descriptions give them a consistent structure. Specificity depends on which fields are actually known. | [AMPHORA, p. 13](../papers/conditional/04-AMPHORA.pdf#page=13) uses curated mappings and standardized strain descriptions. |
| Model-written description | Generated prose can supply context and can also introduce unsupported claims. Removing the explicit name still leaves possible identity clues. | [ApexOracle, p. 9](../papers/graph-study/ApexOracle.pdf#page=9) describes model-written strain text with its explicit strain name replaced. |

The raw text vector and its learned projection are different representations of one source. A **projector** transforms an existing vector. A **frozen encoder** keeps its weights fixed. Frozen text features can still reveal a name or an experimental outcome already present in the source material.

### DNA, proteins and measured traits

| Variant | Intuitive reading | Evidence |
|---|---|---|
| Short DNA word frequencies | A genome has a characteristic distribution of short letter patterns. This summary loses most information about where patterns occur. | **AMP prediction.** [AMP0, §2.2.2](https://arxiv.org/pdf/1911.06106#page=3) and [LLAMP](https://doi.org/10.1093/bib/bbaf343). |
| Similarities to reference genomes or marker genes | A profile describes which reference organisms resemble the query according to a particular sequence comparison. It depends on the references and the marker chosen. | **AMP prediction.** [Vishnepolsky et al.](https://doi.org/10.1093/bib/bbac233) compare genomic composition and similarity descriptors. |
| Marker-sequence embedding | A commonly measured region, such as 16S rRNA, stands in for an organism. A marker can be identical in several distinct organisms. | **Microbiome research.** [16S rRNA sequence embeddings](https://doi.org/10.1371/journal.pcbi.1006721). |
| Genome language model | Learned representations of DNA regions can be pooled into one vector or kept as a collection. A representative genome can be shared by multiple records. | **Generation.** [AMPHORA](https://doi.org/10.64898/2026.07.01.735178) and [ApexOracle](https://arxiv.org/abs/2507.07862). |
| Protein-family inventory | A presence/absence profile describes which protein families are recorded in a genome. | **Adjacent genomics.** [Bacterial proteome foundation model](https://pmc.ncbi.nlm.nih.gov/articles/PMC13042016/) uses family inventories for genome clustering and also studies contextual protein representations. |
| Proteome embedding | A summary of the organism's proteins. Two strains with the same species name may have different protein collections. | **AMP prediction.** [tsAMP](https://doi.org/10.3389/fmicb.2026.1842380) studies a summary of protein embeddings at strain level. |
| Structured traits | A small table of measured or curated characteristics. Individual entries are interpretable, but an unrecorded trait is unknown. | **External data.** [Madin et al.](https://doi.org/10.1038/s41597-020-0497-4) distinguish strain-level records from species aggregates. |
| Ecological co-occurrence | Microbes found in similar sample communities can acquire similar representations, even when they are distant relatives. | **Microbiome research.** [Decoding the language of microbiomes](https://doi.org/10.1371/journal.pcbi.1007859) embeds sequence variants using shared sample context. A sequence variant need not identify a species. |

**Resolution is a property of the underlying evidence.** If records A1 and A2 point to the same reference genome and the same generic description, those two inputs contain no way to tell the strains apart. Calling the input a strain embedding would overstate its resolution.

## 4. Representations learned from earlier observations

These answer a different question from ancestry. They describe the organism through what a dataset already records about it.

| Variant | What is summarized | Example and limitation |
|---|---|---|
| Count or mean | How often the organism was studied or the average recorded response. | [AMPBench-MT, Table 4](https://arxiv.org/pdf/2607.25518#page=15) includes such statistical predictors. Counts can encode research popularity. |
| Prototype | A single average vector of examples associated with the organism. | [KPPepGen, Figure 3c](../papers/conditional/01-KPPepGen.pdf#page=6) compares a training-peptide average with text and learned graph prompts. This is a representation comparison in the paper. An average can hide several distinct subgroups. |
| Distribution of examples | A set of example-derived profiles retains variation a single average might erase. | [OmegAMP, § on subset conditioning](../papers/conditional/02-OmegAMP.pdf#page=5) uses properties of a reference subset. This represents a collection indirectly. |
| Interaction history | Which other entities are associated with the organism, or how similar two such histories are. | [AEPMA](https://doi.org/10.1093/bib/bbaf334), [PepXML](https://doi.org/10.1093/bib/bbaf548) and [KPPepGen](https://doi.org/10.1002/advs.202507457) retain different parts of that history. |

**A measurement can mean three different things.** A database row establishes that an experiment was reported. An activity annotation makes a claim about the result. A missing row establishes neither activity nor inactivity. Treating all three as equivalent would change the meaning of the graph.

## 5. Where is the organism information if there is no organism vector?

| Where specificity lives | Paper | How to interpret the claim |
|---|---|---|
| A fixed activity label | [HydrAMP](https://doi.org/10.1038/s41467-023-36994-z) | One activity condition refers to a particular organism. Switching that condition changes the requested activity class. It does not select among species. |
| Separate target models | [Zhao et al.](https://doi.org/10.1371/journal.pcbi.1013833), [pp. 7–8 and 17](../papers/graph-study/Pathogen-targeted.pdf#page=8) | The authors report two target-specific generators. The bacterial genomic features belong to a separate MIC predictor used for evaluation. |
| Strain-specific parameters | [AMP-RL](https://doi.org/10.1093/bib/bbaf641), [p. 4](../papers/05-AMP-RL.pdf#page=4) | Different adapters carry target information in learned weights. This differs from a single shared table of organism vectors. |
| A later scoring stage | [AMP-Diffusion preprint](https://doi.org/10.1101/2025.01.31.636003), [pp. 2 and 10](../papers/09-AMP-Diffusion.pdf#page=10) | A separate predictor scores generated sequences across targets. A species-specific score alone does not establish that the generator received the species as input. |
| The peptide representation | [STAMP, Figure 1 and methods](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=961979) | In this **prediction** study, the topic representation describes peptide patterns. Species identity has a separate one-hot representation. |

The word *multimodal* can refer to a peptide's sequence and structure, multiple organism inputs, or a combination of peptide and organism data. Ask which object each input describes. A graph of amino-acid contacts encodes a peptide. A tree of taxonomic relationships encodes organisms.

## 6. What the comparisons can establish

The clearest example is [PathoMIC, Table 2](../papers/organism-studies/07-PathoMIC.pdf#page=8). MIC means minimum inhibitory concentration. The paper predicts a numerical measurement. Its comparisons do not establish generation performance.

| Comparison | What changes | What remains unresolved |
|---|---|---|
| Raw versus SP | Whether the model receives the correct description | A useful description may simply identify the organism. |
| SP versus Shuffle | Whether descriptions correspond to the correct training observations | This shuffles observation labels. It does not randomize graph edges. |
| GNN versus GNN-RI | Whether initial node features carry text semantics, with the same taxonomy | Both have a real graph and stable node identities. Both learn from the prediction task. |
| SP versus GNN-RI | Text with an adapter versus a graph with random initial features | Both the input and the architecture change. Similar performance cannot isolate the effect of hierarchy. |

One striking result is the gap between **recovering taxonomy** and **performing well on the final task**. Among 282 names with a same-genus neighbor, the GNN's nearest neighbor was in the same genus 99.65% of the time, compared with 79.79% for SP. Yet SP had lower few-shot prediction error. The purity measurement used the original vectors. The two-dimensional plots are illustrations. See [Appendix A and Figure 5](../papers/organism-studies/07-PathoMIC.pdf#page=11).

For the question behind this project, distinguish **identity**, **shared ancestry**, **independent descriptive information** and **prior experimental evidence**. The missing comparison in PathoMIC is a matched identity control and a hierarchy whose fine relationships are shuffled while the broad grouping stays intact. That contrast is a proposed research question. It is not a published result.

### Three cautions for the DBAASP literature review

- **The comparison population matters.** The [local taxonomy audit](../organism_comparison/target-taxonomy.md) found four different genera and families in the original four-species panel. The nine-species panel contained just one same-genus pair. Fine ancestry has little variation in those subsets.
- **The meaning of “unseen” matters.** A species with a public taxonomy entry but no training measurements is different from a completely absent graph node. Likewise, a peptide observed against another species is already known by sequence. [DataSAIL](https://doi.org/10.1038/s41467-025-58606-8) discusses similarity leakage.
- **The whole history of a vector matters.** A frozen embedding can still contain associations from previous training. The [KPPepGen overlap audit](../organism_comparison/kppepgen-overlap.md) found substantial annotation overlap with this snapshot. That alone does not prove which examples trained the published checkpoint. The [release inventory](../organism_comparison/kppepgen-release.md) separately documents what was published.
