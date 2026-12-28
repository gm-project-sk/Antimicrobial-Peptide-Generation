# Who trained the activity predictor?

**18 of 23 AMP generation studies** in this reading set report fitting or refitting an antimicrobial activity classifier or a minimum inhibitory concentration (MIC) predictor. Four used existing activity scorers, and one reported experimental selection without a separate activity model. This is a count of studies in this folder, not a field-wide estimate.

I counted whether a paper trained a predictor anywhere in the study. That includes predictors for guidance, filtering and evaluation. Several papers used additional external tools. The count excludes real-versus-generated GAN discriminators, toxicity-only models and classifiers that assign an organism label without predicting inhibition. PDF pages refer to the local files, counting from 1.

## Trained or retrained a predictor

| Study | Evidence and role | Where to check |
|---|---|---|
| [PepGAN](../papers/03-PepGAN.pdf) | Trained a GRU activity predictor for guidance and also used CAMP for ranking. | pp. 1–2 |
| [BroadAMP-GPT](../papers/04-BroadAMP-GPT.pdf) | Trained separate Linformer MIC models for two species. | pp. 2–3 |
| [AMP-RL](../papers/05-AMP-RL.pdf) | Used LLAMP and reported a separate model retrained on 45 species for the unseen-species evaluation. Counted as retraining. | pp. 4, 8 |
| [ARCADIAMP](../papers/06-ARCADIAMP.pdf) | Trained two stages of ESM-2 antibacterial classification. | pp. 2, 10 |
| [PepVAE](../papers/07-PepVAE.pdf) | Trained MIC regressors to assign predicted activity to peptides. | pp. 3, 5–6 |
| [HydrAMP](../papers/08-HydrAMP.pdf) | Trained general AMP and E. coli activity classifiers. Also used external checks. | pp. 3–4, 17 |
| [ProT-Diff](../papers/10-ProT-Diff.pdf) | Trained an AMP classifier and MIC predictor alongside the generator. | pp. 3–4 |
| [Das et al., CLaSS](../papers/11-Das-CLass-preprint.pdf) | Trained latent-space attribute classifiers and sequence-level classifiers. | pp. 8, 28 |
| [AMPGen](../papers/12-AMPGen.pdf) | XGBoost for AMP classification and LSTM regression for species-level MIC. | pp. 1–2 |
| [AMP-Forge](../papers/13-AMP-Forge.pdf) | Developed AMP-Hunter for classification and MIC regression. | pp. 8, 22 |
| [M3-CAD](../papers/16-M3-CAD.pdf) | Trained a multimodal multilabel classifier including antimicrobial activity. | pp. 5–6 |
| [Capecchi et al.](../papers/g.pdf) | Trained an RNN activity classifier alongside a hemolysis classifier. | pp. 1–2 |
| [KPPepGen](../papers/conditional/01-KPPepGen.pdf) | Pretrained encoder plus a five-layer MLP per pathogen for screening. Missing associations were treated as negatives. | [Supplement §2.2, p. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12591163.1/ADVS-12-e07457-s001.pdf) |
| [OmegAMP](../papers/conditional/02-OmegAMP.pdf) | Trained general, species- and strain-specific XGBoost classifiers. | pp. 5–6 and Appendix D |
| [BioAMPify](../papers/conditional/03-BioAMPify.pdf) | Trained ScanAMP and EskAMP. The paper reports separate generation metrics. I could not verify that these classifiers scored the generated sequences. | pp. 2–8 |
| [Zhao et al.](../papers/graph-study/Pathogen-targeted.pdf) | Trained a supervised MIC predictor for evaluation. | pp. 4, 7 |
| [CVAE-BIO](../papers/organism-studies/05-CVAE-BIO.pdf) | Trained a random forest on biochemical descriptors. | p. 3 |
| [C. acnes study](../papers/organism-studies/06-Cutibacterium-acnes.pdf) | Trained separate activity and hemolysis classifiers. | p. 2 |

## Other approaches

| Study | Activity assessment | Where to check |
|---|---|---|
| [AMPGAN v2](../papers/02-AMPGAN-v2.txt) | Four existing CAMPR3 models. | Estimated Antimicrobial Activity |
| [AMP-Diffusion](../papers/09-AMP-Diffusion.pdf) | Reused APEX from earlier work. | p. 13 |
| [MMCD](../papers/15-MMCD.pdf) | Used CAMP for its antimicrobial score. | [Appendix, Antimicrobial score](https://github.com/wyky481l/MMCD/blob/main/appendix.pdf) |
| [AMPHORA](../papers/conditional/04-AMPHORA.pdf) | Used released APEX 1.1 weights for activity and k-nearest neighbours for target assignment. A retrained AVP-IFT model was used only for corpus construction. | pp. 14–18 |
| [GPepT](../papers/14-GPepT.pdf) | Reports selection based on availability and synthesis feasibility followed by experimental testing. No separate activity scorer identified. | pp. 3–4 |

## Scope

The count includes the 16 studies directly under `papers/`, four additional studies in `conditional/` after deduplicating M3-CAD, Zhao et al. in `graph-study/`, and two additional AMP generator studies in `organism-studies/`. I excluded the dissertation, general molecular and scaffold design, and broader optimization benchmarks. Including [MOCOBO](../papers/organism-studies/01-MOCOBO.pdf#page=7), [PABLO](../papers/organism-studies/02-PABLO.pdf#page=6) and [PepCompass](../papers/organism-studies/04-PepCompass.pdf#page=6), which use existing APEX scores in AMP optimization, gives **18 of 26**.

For an organism-embedding comparison, distinguish predictor training from independent evaluation. An activity predictor used to select outputs can favor a generator that optimizes its score. Compare all generators with the same fixed evaluator, and report how well it predicts measured activity on held-out peptide families.

## Did the generator and predictor see the same data?

This review uses the methods sections and supplements. I did not compare the underlying sequence files or reproduce the splits. A shared source establishes less than a shared peptide list. Even a shared list can be divided differently for two tasks. Page references use the files linked above.

### Explicit reuse of a dataset or a subset

| Study | What the authors report |
|---|---|
| PepVAE, p. 6 | The VAE and MIC regressor used the same E. coli dataset. The authors also measured selected peptides experimentally. |
| PepGAN, p. 2 | The activity predictor used both classes. The generator used the positive subset. The predictor contributed to the reward, and CAMP provided a further ranking. |
| ARCADIAMP, pp. 8–9 | The generator used 13,950 AMPs. The activity models used an 8,496-peptide subset. The predictor test included 195 CAMPR4 AMPs absent from training. This checks predictor performance on unseen positives. |
| BroadAMP-GPT, p. 14 | The authors excluded E. coli MIC sequences from generator pretraining, then used the E. coli MIC dataset for generator fine-tuning. The MIC model had an 80/20 split. The paper does not establish a shared holdout across both stages. |
| AMP-RL, pp. 6, 8, 12 | The evaluation random forest used the AMP pretraining dataset. The authors also acknowledge that the reward and evaluation MIC models used identical training data for the main comparison. For the unseen-species experiment, p. 8 says the evaluation model included all 45 species, in tension with the statement on p. 12 that neither predictor saw those species. |
| C. acnes study, p. 3 | The initial generator used all active peptides from the collection that also supplied the activity classifier’s positive class. |
| Capecchi et al., pp. 3, 8 | Both tasks drew on 4,774 active examples. The generator training procedure used performance on sets called test sets to decide when to stop. Those sets functioned as validation data for that decision. This is separate from the later experimental tests. |

### Shared sources or related datasets with uncertain exact overlap

| Study | Evidence and limit |
|---|---|
| KPPepGen, [supplement §2.2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12591163.1/ADVS-12-e07457-s001.pdf) | The classifiers drew labels from the project’s AMP collection, used its pretrained encoder and had a random 80/10/10 split. The supplement does not establish that classifier test peptides were excluded from encoder pretraining. |
| BioAMPify, pp. 2–6 | Shared sources include DBAASP, CAMP, CAMPR4 and DRAMP. Classifiers and generator have different reported split procedures. |
| Zhao et al., pp. 5, 7–8 | Both diffusion fine-tuning and MIC training used GRAMPA. The MIC predictor was reserved for evaluation. |
| ProT-Diff, pp. 2–4, 10 | The generator pool includes data from the same sources used for AMP classification and GRAMPA MIC regression. |
| CVAE-BIO, pp. 9–10 | Both components draw on APD3. A held-out 20% is described for the classifier. Using all peptides as generation inputs is a separate step from training. |
| M3-CAD, pp. 2–6, 13 | The pipeline uses QLAPD. Classifier cross-validation does not by itself establish that the generator had the same folds. |
| Das et al., pp. 8, 28, 48 | The generative model uses labeled and unlabeled sequences and the classifiers use labeled examples. The supplement describes train, held-out and test partitions. |
| HydrAMP, pp. 4, 17–18 | The framework uses AMP labels and a smaller set of MIC labels. The classifiers participate in training and computational evaluation. The paper separately reports held-out prototypes and experimental results. |

### Different sources or training arrangements

| Study | Evidence and limit |
|---|---|
| OmegAMP, pp. 18–19 | The generator used AMPScanner, dbAMP, DRAMP and Peptipedia. The classifiers used experimentally measured DBAASP data plus other negatives. Different database names cannot rule out duplicate peptides. |
| AMPGen, pp. 2–3, 8–10 | The generator uses a pretrained protein model and AMP conditioning examples. XGBoost uses a filtered AMP collection, and the MIC scorer uses separate labeled data. Conditioning examples are distinct from generator training records. |
| AMP-Forge, p. 14 | The paper describes separate dataset constructions for AMP-Hunter and AMP-Forge. The counts alone cannot establish disjoint sequences. |
| AMPGAN v2, AMP-Diffusion, MMCD and AMPHORA | The activity scorers were reused. Their training data may still contain generator training or evaluation peptides. GPepT had no separate activity scorer identified. |

### What counts as leakage?

Training two models on the same development data is compatible with a valid test. Leakage occurs when information reserved for the final test influences model fitting or selection. A related problem is circular evaluation. If a predictor helps choose the outputs and also gives the final score, a high score can reflect optimization for that predictor. Two different architectures trained on the same labels can also share errors.

For the organism-representation comparison, split peptide families across all organisms before fitting any data-dependent component, including embeddings derived from peptide–organism activity. Keep the final test separate from model selection. Check the scorer against measured activity on held-out families, and describe scores on newly generated sequences as predictions. Direct biological validation requires experimental measurements.
