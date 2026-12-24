# Has anyone already generated organism-specific, non-linear AMPs?

**The closest papers solve different parts of the problem.** Prior work includes computational redesign on a defensin scaffold, experimental disulfide macrocycle libraries, targeted bicyclic peptide discovery, and strain-guided molecular generation. I could not verify a study demonstrating all three of the following together.

1. A learned model generates new peptides and the requested microbial target influences generation.
2. The authors report explicit covalent connectivity for non-linear outputs, either supplied or generated.
3. The authors evaluate those non-linear outputs separately for the requested target.

Requiring the model to infer the bond pairing itself would be an additional criterion. A supplied pairing is enough for the fixed-scaffold project. Evidence of **selectivity** would also require a comparison with other organisms. A single target assay cannot establish selectivity.

## Read these three first

| Paper | Where to look | What the evidence supports |
|---|---|---|
| [Randall et al., Science Advances 2023](SynCH.pdf) · [article](https://doi.org/10.1126/sciadv.ade0008) | pp. 1–2, 4–5, Figs. 1, 3 and 4 | The SynCH library was designed around a disulfide-constrained hairpin. The authors checked cyclization in a sample and used E. coli W3110 in their assays. The library preceded the ML potency model. Data S2's 196,608 scores are predictions. A useful experimental precedent for a supplied topology, with no selectable organism in a generator. |
| [Chemical space guided discovery of antimicrobial bridged bicyclic peptides, Chemical Science 2017](Bicyclic.pdf) · [article](https://doi.org/10.1039/C7SC01314K) | Introduction and the successive rounds of virtual screening and testing | The authors enumerated bridged bicyclic peptides and used chemical similarity and testing against P. aeruginosa to guide discovery. A single-species design campaign with explicit non-linear chemistry. The search method is not a trained conditional generator. |
| [Leng et al., ApexOracle, 2025 preprint](ApexOracle.pdf) · [manuscript](https://arxiv.org/abs/2507.07862) | Compare Fig. 3 on p. 7 with PepLink on p. 8 | The strain influences molecular generation. PepLink can encode cyclic and bridged input molecules. Fig. 3 reports predicted activity and novelty for generated molecules. I could not verify a breakdown identifying the cyclic or disulfide-containing peptide outputs and their target-specific performance. |

## Other useful boundaries

- [Fung et al., Biophysical Journal 2008](https://pubmed.ncbi.nlm.nih.gov/17827237/) computationally redesigned human beta-defensin-2 with flexible templates while retaining native cysteine sites. This is close to fixed-scaffold sequence design. The host species in the name is the source of the defensin, not a target pathogen.
- [Development of Synthetic Defensins Based on Natural Structures, 2026 conference abstract](https://sciforum.net/paper/38371) describes ProteinMPNN sequence design on natural defensin structures. Correct oxidative folding remained unresolved. This is preliminary evidence for the architecture, with no demonstrated bacterial conditioning.
- [Protegrin-1 variant study](https://doi.org/10.1038/s41551-024-01243-1) uses mutational measurements and supervised prediction. The millions of scored variants are not independent experimental observations of peptides with verified native bridges.
- [Exploring the Sequence Space of Antimicrobial Peptide Dendrimers](https://doi.org/10.1002/ijch.202300096) generates branched analogues by an evolutionary search for chemical similarity to an exemplar. It demonstrates branching, without a bacterial target input.
- [Designing antimicrobials with programmable mechanism and safety](https://pmc.ncbi.nlm.nih.gov/articles/PMC13684454/) describes a post-generation synthesis filter allowing at most one cysteine. That particular selection procedure excludes intramolecular disulfides. It says little about whether the underlying model could learn them.

## Implications for the project

The main uncertainty is whether graph edges add information beyond bonded-site indicators. In the [local audit](README.md), 531 of 673 matched identities have a single bridge. If both endpoints are supplied, the bridge is determined. A performance change can reflect a shorter route for messages. The 142 multi-bridge cases allow examination of pairing information, but provide very little evidence about alternative pairings for the same positions.

For a low-risk comparison, keep the supplied scaffold and species condition constant and test the effect of exposing the bridge edges to the model. Report the single-bridge and multi-bridge results separately. Treat organism dependence and chemical validity as separate outcomes. If the course requires reproducing an existing organism-conditioned non-linear generator before making an extension, this literature search has not established such a baseline.

This was a targeted search of publisher pages, PubMed/PMC, arXiv, conference abstracts and related projects, including defensins, protegrins, beta-hairpins, cyclotides, lantibiotics, polymyxins, bicyclic peptides and dendrimers. It is not an exhaustive systematic review or a priority claim.
