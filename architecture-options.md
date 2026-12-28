# Which generators can compare organism embeddings?

The project asks whether information about how species are related adds anything beyond a species ID. The most useful comparison is one where **the same generator can accept different target organisms** and the output is a linear peptide sequence. A generator trained separately for each organism answers a different question.

I reviewed the [local paper collection](papers/), the [65-entry bibliography](representations/amp-generation-paper-list.md), the [earlier architecture study](linear-amp-study.md) and the release evidence below. There are 49 local paper PDFs, including two identical copies of M3-CAD, plus the AMPGAN v2 text. The bibliography overlaps this collection. I used it as an index and checked selected primary sources outside the local collection. The release checks concern published files and code. I did not run the external models.

## 1. The two comparisons I would consider

**For a question about organism embeddings, start with a conditional LSTM and a causal Transformer.** Both predict the next amino acid from the sequence so far. The LSTM carries a running memory. The Transformer can look back at earlier positions using attention. Since the prediction task is the same, their scores are easier to interpret together.

**For a question about different ways of generating a sequence, compare a causal Transformer with discrete diffusion.** A causal model builds the sequence from left to right. A diffusion model revises an entire noisy sequence. This changes the learning objective and the sampling process as well as the network. Call the result a comparison of generation methods. A third architecture is optional.

### A worked example of what the first comparison could tell us

Every number below is fictional. Each cell is a macro-average of the per-species distribution discrepancy, MMD². Lower means a closer match to held-out peptide sets in the chosen representation. Each species has equal weight.

| Generator | A · Learned species ID | B · Taxonomy representation | Gain from B, A minus B |
|---|---:|---:|---:|
| Conditional LSTM | 0.30 | 0.20 | 0.10 |
| Causal Transformer | 0.24 | 0.19 | 0.05 |

The Transformer with taxonomy has the lowest error, 0.19. The LSTM gains more from taxonomy, because its error falls by 0.10 instead of 0.05. **The best model and the model that benefited most are different.** This is the distinction the project can investigate.

Treat these as four configurations before repeats. A fixed random code per species adds two useful control configurations. It tests whether an arbitrary stable identifier can do as well as taxonomy. Reassigning the same taxonomy vectors among species tests whether the correct assignment matters. With only familiar species, neither test establishes generalization to a new species.

Keep the split, peptide representation used for scoring, sampling budget and any extra conditions comparable. Check the gain separately by species and across training runs. Compare raw outputs before downstream selection. An optional numerical MIC condition should be the same across both arms of a comparison. See the [metric definitions](metrics/my.md) and [worked comparison](metrics/embedding-comparison.md).

## 2. Which published models actually receive an organism?

| Paper and location | What generates the sequence? | What the target information means |
|---|---|---|
| [BioAMPify, pp. 6–7](papers/conditional/03-BioAMPify.pdf#page=6) | Conditional LSTM | A six-way pathogen identifier is repeated along the sequence. This is the clearest simple precedent. The paper uses ESKAPE labels, including a grouped Enterobacter label. |
| [BioAMPify Transformer notebook](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/transformer.ipynb) | Causal Transformer | A token naming the target precedes the residues. The causal mask restricts attention to the past. This is a second directly relevant model in the same release. |
| [KPPepGen, Fig. 1 and pp. 11–12](papers/conditional/01-KPPepGen.pdf#page=3) | Discrete diffusion over residue categories | A pathogen prompt guides denoising. The paper merges strain annotations into pathogen labels and reports 56 pathogen tasks. The knowledge graph supplies the prompt. It does not describe the peptide's bonds. |
| [AMPGAN v3, pp. 3–5](https://arxiv.org/pdf/2606.17127#page=3) | Conditional generative adversarial network | A learned species embedding is one of several inputs, alongside MIC and length. The preprint covers a broader chemical vocabulary. Restricting the task to standard linear sequences changes that setting. |
| [AMPHORA, Fig. 1 and pp. 13–15](papers/conditional/04-AMPHORA.pdf#page=9) | Flow matching in a learned sequence–structure representation | Stage 3 learns an unconditional flow. Stage 4 introduces class, genome and text context. Class-level results and species-level results answer different questions. |
| [ApexOracle, pp. 2–4 and 10](papers/graph-study/ApexOracle.pdf#page=3) | Masked diffusion over SELFIES molecular tokens | Genome and text describe the strain in a multimodal system with predictor guidance. The output vocabulary represents molecules more broadly than linear residue strings. |

### What is actually available to reuse?

I checked the [BioAMPify release at commit 2344335](https://github.com/HaniaAhmed14/ScanEskBioAMP/tree/2344335f91123b0fe603bc47145e62638dc570b6). The four notebooks do **not** offer four equivalent organism-conditioned models.

| Released file | Observation from the code | Consequence for this project |
|---|---|---|
| [BioAMPify.ipynb](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/BioAMPify.ipynb) | Training derives target indices with a label encoder. Generation lists target names manually in a different order. | Check that a given index means the same organism at both stages. |
| [transformer.ipynb](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/transformer.ipynb) | Training includes the target token. The single code cell calls a sampling function, `sample_sequence`, without defining or importing it. | Useful architecture reference. End-to-end reproduction from this notebook alone is unverified. |
| [VAE.ipynb](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/VAE.ipynb) | The model reconstructs a sequence with no separate organism input. | A species-conditioned version would be an adaptation. |
| [cGAN.ipynb](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/cGAN.ipynb) | The condition column is assigned the constant 1. | The input has no variation from which to distinguish species. |

**A concrete label mismatch in the public example.** I compared the sorted target names in the [released CSV](https://github.com/HaniaAhmed14/ScanEskBioAMP/blob/2344335f91123b0fe603bc47145e62638dc570b6/Cleaned_AMP_ESKAPE.csv) with the LSTM notebook's manual generation list. The two lists contain the same six names after normalizing case and whitespace. Zero of the six positions match. With all six labels, the training order implied by [LabelEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.LabelEncoder.html) would give each position a different meaning at generation time. The notebook leaves the input path blank. This finding concerns the public example and cannot establish which mapping the authors used for their reported results.

One more difference matters. The LSTM sees an organism vector at every position. The Transformer receives it at the beginning. A difference between the two original systems could reflect how the organism is presented. Keep that choice fixed within each architecture and avoid attributing all differences between systems to recurrence versus attention.

**KPPepGen** has [public source code](https://github.com/wyky481l/KPPepGen/tree/7b760b1e9e32da755a02943fbb836c3464d69093). The [release audit](organism_comparison/kppepgen-release.md) found initial text features and pretraining weights, but no final prompt table or trained diffusion checkpoint in the checked release. The [overlap audit](organism_comparison/kppepgen-overlap.md) also matters because peptide–organism associations can contain information about evaluation records. A taxonomy-only comparison would be a separate adaptation.

**AMPHORA** is a strong reference for evaluating conditioning. The [preprint, p. 19](papers/conditional/04-AMPHORA.pdf#page=19) describes a future public release and access by request in the meantime. I could not verify a complete public implementation. I would keep its [paired comparisons, Fig. 2f](papers/conditional/04-AMPHORA.pdf#page=10), independent of the architecture choice.

## 3. What about a VAE, a score network or a flow?

**Conditional variational autoencoder (CVAE).** A VAE learns a compact, noisy code for a peptide and a decoder that turns such a code back into a sequence. In a CVAE the decoder can also receive a condition. [HydrAMP, p. 3](papers/08-HydrAMP.pdf#page=3) and [CVAE-BIO, p. 3](papers/organism-studies/05-CVAE-BIO.pdf#page=3) show useful versions of this idea. Their activity and property labels do not let one freely switch species. A CVAE is a reasonable third model if you want to ask whether a compressed representation changes the value of the organism information.

**Continuous or latent diffusion.** Here the noisy object is a matrix of numbers, which must eventually be converted back into residues. [OmegAMP, pp. 3–5](papers/conditional/02-OmegAMP.pdf#page=3) uses a 1D U-Net over residue features. Its subset conditioning represents a target indirectly through example properties. [AMP-Diffusion](papers/09-AMP-Diffusion.pdf#page=3) uses ESM-2, [ProT-Diff](papers/10-ProT-Diff.pdf#page=2) uses ProtT5, and [PepDiffusion](https://pmc.ncbi.nlm.nih.gov/articles/PMC11797553/) uses a VAE. The [earlier student project](https://github.com/tvani2/AMP_Generation) also uses a VAE and a diffusion model. A change in the decoder can affect results independently of the embedding.

**Noise-conditional score network (NCSN).** A score network estimates how the density of noisy examples changes at different noise levels. This overlaps with diffusion. A score parameterization and a noise-prediction parameterization can describe closely related models. [CpSDE](papers/nonlinear/CpSDE.pdf#page=3) and [DiffPepBuilder](papers/nonlinear/DiffPepBuilder.pdf#page=13) provide structural examples. I did not find an off-the-shelf species-conditioned linear NCSN in this collection.

**Flow matching and normalizing flows.** Flow matching learns a velocity field that moves samples through a continuous space. It can train a continuous normalizing flow. [AMPHORA](papers/conditional/04-AMPHORA.pdf#page=15) and [CFlowAMP](https://pubmed.ncbi.nlm.nih.gov/41941849/) are useful references. CFlowAMP focuses on properties. A conventional stack of invertible layers with exact likelihood on continuous features is a separate design. I did not identify a ready-made species-conditioned example of that kind for linear sequences here. A [GFlowNet](https://proceedings.mlr.press/v162/jain22a.html) is a different family again.

## 4. Remaining papers by role

These papers help interpret the alternatives. Several can contribute a component without serving as a complete comparison model.

| Role | Papers in the collection | What limits direct comparison? |
|---|---|---|
| Recurrent generation and target-specific adaptation | [RNN and transfer learning](papers/g.pdf), [Cutibacterium study](papers/organism-studies/06-Cutibacterium-acnes.pdf#page=3) | Fine-tuning for a target puts information into the model weights. |
| Autoregressive Transformers | [BroadAMP-GPT](papers/04-BroadAMP-GPT.pdf#page=15), [GPepT](papers/14-GPepT.pdf#page=3), [AMP-RL](papers/05-AMP-RL.pdf#page=4) | Broad-spectrum generation, a different monomer vocabulary, or target-specific adapters. Reinforcement learning and LoRA are training choices. |
| Autoencoders and latent search | [PepVAE](papers/07-PepVAE.pdf), [CLaSS](papers/11-Das-CLass-preprint.pdf#page=8), [AMP-Forge](papers/13-AMP-Forge.pdf#page=10), [PepCompass](papers/organism-studies/04-PepCompass.pdf) | A classifier or a search method can select latent codes even when the decoder has no organism input. CLaSS includes a Wasserstein autoencoder. |
| Adversarial generation | [PepGAN](papers/03-PepGAN.pdf), [AMPGAN v2](papers/02-AMPGAN-v2.txt) | Activity feedback and broad microbial groups answer different questions from species identity. |
| Other discrete diffusion | [ARCADIAMP](papers/06-ARCADIAMP.pdf#page=10), [AMPGen using alignments](papers/12-AMPGen.pdf#page=2) | A downstream species scorer or a sequence alignment differs from an organism vector. ARCADIAMP has [published code](https://github.com/IBPA/ARCADIAMP/tree/70448c14a176399640a26095782e870b7204c338/GenerativeModel). |
| Target-specific hybrid | [Zhao et al., pp. 6–8 and 17](papers/graph-study/Pathogen-targeted.pdf#page=17) | CVAE plus latent diffusion. The paper describes two target-specific generative models. The diffusion condition is an activity class. This is a different AMPGen from the alignment paper. |
| Sequence and structure together | [MMCD](papers/15-MMCD.pdf), [M3-CAD](papers/16-M3-CAD.pdf#page=5) | Joint diffusion or a sequence and voxel CVAE changes the data requirements. A second copy of [M3-CAD](papers/conditional/05-M3-CAD.pdf) is identical. |
| Organism representations and prediction | [PathoMIC](papers/organism-studies/07-PathoMIC.pdf#page=4) | The taxonomy GNN encodes the organism for a predictor. It could be compared as an input to several generators. |
| Search over candidates | [MOCOBO](papers/organism-studies/01-MOCOBO.pdf), [PABLO](papers/organism-studies/02-PABLO.pdf), [Lei dissertation](papers/organism-studies/03-Lei-Tufts-Dissertation.pdf) | The main comparison concerns optimization or search. |
| Structural inputs and inverse folding | [GraDe-IF](papers/graph-study/GraDe-IF.pdf), [InversePep](papers/graph-study/InversePep.pdf), [HF-guided design](papers/nonlinear/HFGuidedDesign.pdf) | The model receives structural information beyond the requested organism. |
| Cyclic or geometry-based generation | [CP-Composer](papers/graph-study/CP-Composer.pdf), [APCyc](papers/graph-study/APCyc.pdf), [RFpeptides](papers/nonlinear/RFpeptides.pdf), [CycDiff-DPO](papers/nonlinear/CycDiff-DPO.pdf), [SurfFlow](papers/nonlinear/SurfFlow.pdf) | Geometry, connectivity or a binding surface is part of the task. |
| Broader sequence and molecular vocabularies | [HELM-GPT](papers/nonlinear/HELM-GPT.pdf), [PepINVENT](papers/nonlinear/PepINVENT.pdf), [PepALD](papers/nonlinear/PepALD.pdf) | Autoregression, infilling and hybrid latent diffusion are useful ideas. Their original problems differ from linear species conditioning. |
| Structural design, screening and libraries | [AfCycDesign](papers/nonlinear/AfCycDesign.pdf), [Bhardwaj](papers/nonlinear/Bhardwaj-Constrained.pdf), [Craven](papers/nonlinear/Craven-LspA.pdf), [Bonvin](papers/nonlinear/Bonvin-AMP-macrocycles.pdf), [Bicyclic](papers/graph-study/Bicyclic.pdf), [SynCH](papers/graph-study/SynCH.pdf), [Stapled AMPs](papers/nonlinear/Chen-Stapled-AMPs.pdf) | These studies address different design or evaluation problems. |

## 5. What the local feasibility checks establish

The [OmegAMP notebook](smoke_tests/02_omegamp_diffusion_smoke.ipynb) recorded 9.60 seconds per epoch after warm-up on a T4. It used a reduced setup and did not compare organism embeddings. The [MMCD notebook](smoke_tests/03_mmcd_multimodal_smoke.ipynb) recorded 0.94 seconds per epoch on a much smaller set, with one contrastive objective omitted. The two timings do not measure the relative speed of the full models. Neither establishes a complete project budget.

The [course guide, pp. 4–5](Final%20Project%20Guide.pdf#page=4) requires two open methodological questions and a feasible baseline. It does not require two full published pipelines. The [checklist on p. 13](Final%20Project%20Guide.pdf#page=13) lists rule-bound sequences, while p. 4 uses stricter language about structure. Explain the output rules and check that the proposed linear domain qualifies. A graph used only for the organism input does not change the output domain.

For an example of a broad architecture comparison, see [Generative models for antimicrobial peptide design](https://link.springer.com/article/10.1186/s13040-026-00558-w). Its overall generation results cannot establish which model benefits most from organism information.
