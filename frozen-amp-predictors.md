# Frozen predictors for linear AMPs

This shortlist assumes unmodified linear peptides written with the 20 standard amino-acid letters. It prioritizes a comparison of *E. coli* and *P. aeruginosa*. Check the target list again before extending the study. The links point to model files, release pages or pinned directories. I inspected the public listings and documentation. I did not load the models, reproduce performance or test the inference environments.

## First comparison

Use **APEX-Pathogen** and **ANIA** for organism-specific activity, **HemoPI2** for red blood cell damage and **ToxinPred3** for a broad toxicity flag. Add **Macrel** as a second hemolysis assessment and general AMP check. Keep the models fixed and score the same outputs from every generator, including low-scoring sequences. Record missing predictions.

## Downloadable activity models

| Model | Frozen files | What the model can tell you |
|---|---|---|
| [APEX-Pathogen](https://gitlab.com/machine-biology-group-public/apex-pathogen) | [Eight checkpoints](https://gitlab.com/machine-biology-group-public/apex-pathogen/-/tree/main/APEX_pathogen_models) | The ensemble gives MIC in µM for 11 strains, including three *E. coli* and two *P. aeruginosa* strains. Count it as one evaluator. The [inference script](https://gitlab.com/machine-biology-group-public/apex-pathogen/-/blob/main/APEX_predict.py) skips sequences longer than 50 residues. |
| [ANIA](https://github.com/SilverGojo4/ANIA) | [Three checkpoints](https://github.com/SilverGojo4/ANIA/tree/7bde436e0b5df8e44f9a598e312bd1944006cb3d/weights) | Species-level log MIC for *E. coli*, *P. aeruginosa* and *S. aureus*. The [paper](https://academic.oup.com/bib/article/27/1/bbag023/8470933) describes training on DBAASP, dbAMP and DRAMP. The [inference output](https://github.com/SilverGojo4/ANIA/blob/7bde436e0b5df8e44f9a598e312bd1944006cb3d/src/inference/ania_predictor.py) is a log value. Keep it separate from APEX concentrations. |
| [tsAMP-CS](https://github.com/YangLab-BUPT/tsAMP) | [Ten species checkpoint files](https://github.com/YangLab-BUPT/tsAMP/tree/625f89f7e9ea65438a9a5bd386040804728946ac/model/tsAMP-CS/strain) | Optional strain-specific MIC cross-check. Requires peptide and strain features. The documented shell workflow includes training, so use the inference component alone. The [paper](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2026.1842380/full) describes the species and strain tasks. The separate [tsAMP-C directory](https://github.com/YangLab-BUPT/tsAMP/tree/625f89f7e9ea65438a9a5bd386040804728946ac/model/tsAMP-C) only contained a *Candida albicans* checkpoint at review. |
| [AMPGen MIC scorer](https://github.com/xiyanxiongnico/AMPGen) | [Two checkpoints and scalers](https://github.com/xiyanxiongnico/AMPGen/tree/222e8e25dfc7ce61692276d4dea9a5fc2f45dd3b/MIC_scorer/Scorer_model) | Alternative for *E. coli* and *S. aureus* only. The [authors explain the target coverage](https://github.com/xiyanxiongnico/AMPGen/issues/1). |

## Hemolysis and toxicity

| Model | Frozen files | Interpretation |
|---|---|---|
| [HemoPI2](https://github.com/raghavagps/hemopi2) | [Official model download](https://webs.iiitd.edu.in/raghava/hemopi2/download.html) | Mammalian red blood cell hemolysis classification and predicted HC50 in µM. A higher HC50 means more peptide is needed for 50% hemolysis. The model download is separate from the GitHub source. |
| [Macrel](https://github.com/BigDataBiology/macrel) | [AMP and Hemo ONNX models](https://github.com/BigDataBiology/macrel/tree/d2b35eb0e8aa9f57027408b6b72722a9e36f6d5e/macrel/data/models) | Binary hemolysis and general AMP scores. The [usage guide](https://macrel.readthedocs.io/en/latest/usage/) documents `--keep-negatives` to retain all sequences. Report any missing hemolysis calls separately. |
| [HEPAD](https://github.com/csh07/HEPAD) | [Fitted classifiers](https://github.com/csh07/HEPAD/tree/7ce447f448f822d6033927dec947317e9686c987/data/finalModel) | Additional hemolysis classifiers. Keep the corresponding feature and scaler files. Select one dataset configuration before comparing generators. |
| [ToxinPred3](https://github.com/raghavagps/toxinpred3) | [Compressed model](https://github.com/raghavagps/toxinpred3/tree/dcdba833cd48cc8a2090ac90f3319fd9bcb87a1c/model) | Broad toxic/non-toxic peptide classification. Neither dose nor cell type is specified by this label. |
| [ToxiPep](https://github.com/GGCL7/ToxiPep) | [Two checkpoints](https://github.com/GGCL7/ToxiPep/tree/18e5e52dfbaf4274317624b6988aa9ee173fdc21/Code) | Sequence and graph-based toxicity classifier. Treat variants as one model family. [Paper](https://doi.org/10.1016/j.csbj.2025.05.039) |
| [tAMPer](https://github.com/BirolLab/tAMPer) | [Trained checkpoints](https://github.com/BirolLab/tAMPer/tree/28d43acfb2239a69611e22ed9f250e70e923a74e/checkpoints/trained) | Optional structure-based check. Requires ColabFold structures. [Validation includes hemolysis](https://onlinelibrary.wiley.com/doi/full/10.1002/pro.5076), so its evidence partly overlaps the hemolysis panel. |

None of these safety screens establishes tolerability in a particular human cell type. If that is the research question, the relevant endpoint is a cell-specific measurement such as CC50. Leave it unmeasured if no suitable data are available.

## Optional general AMP checks

Macrel already provides this score. [AMPlify weights](https://github.com/BirolLab/AMPlify/tree/3a07713c25b8a21ef66d31d10e121989d26d9320/models) and [tsAMP-I weights](https://github.com/YangLab-BUPT/tsAMP/tree/625f89f7e9ea65438a9a5bd386040804728946ac/model/tsAMP-I) are alternatives. These scores cannot establish which organism is more susceptible.

## What to report

1. **Activity.** Report each evaluator's median and interquartile range for the requested species. Include the fraction of sequences scored. Preserve individual strain predictions. If using a species summary for APEX, predefine a rule such as the median across its strains for that species.
2. **Organism preference.** Score each peptide against both species. For APEX, report the distribution of log2(comparator MIC / requested MIC) with the same units and strain summary. Positive values favor the requested organism. For ANIA subtract the requested log MIC from the comparator log MIC in its native scale. Report each generation direction separately. Compare the changes when the requested organism switches, since one organism may be easier for the predictor across all peptides.
3. **Reliability.** Before interpreting preference, check predicted direction against peptides measured against both species. Use examples outside predictor training when available. Report balanced accuracy for direction on clear measured differences and describe possible training overlap. A DBAASP check can be informative even when independence is unknown, but label it accordingly.
4. **Safety signals.** Report predicted HC50 distributions and the percentage flagged by each classifier. Keep toxicity and hemolysis separate. An optional predicted red-cell selectivity ratio is HC50 / MIC when both estimates use µM. Do not divide HC50 by a log MIC.
5. **Sequence quality.** Track validity, uniqueness, exact training matches, nearest training-sequence similarity and within-batch diversity. Include a comparison restricted to novel outputs.

Use fixed evaluator versions. Report agreement and disagreement for comparable endpoints separately. Shared datasets can give different models correlated errors. Keep generation, model selection and final evaluation separate. These predictions prioritize hypotheses for experimental testing.
