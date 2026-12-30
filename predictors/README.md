# Frozen AMP evaluators

From the repository root, run this command with Python 3.9+ and `curl` to restore all 12 predictor packages (about 10 GiB).

```sh
python3 predictors/download_models.py
```

The script downloads pinned source snapshots and weights, skips existing files and checks the 107 entries in `SHA256SUMS`. If a checksum fails, move the affected file aside and rerun the command. Model-specific Python environments are separate.

The local model folders include upstream code and documentation. [The reliability review](reliability.md) includes an evaluation of frozen LLAMP on its published test split. The other models have not been run here. The four download folders are ignored by Git. The model files stay on this machine when you push the repository.

| Task | Model and source | Local weights | Local entry point |
|---|---|---|---|
| Species MIC | [LLAMP](https://github.com/GIST-CSBL/LLAMP/tree/ca836f7ebe386c347e9462d04f46ce66a92aef47) | [Checkpoint and peptide encoder](activity/LLAMP/model_weight/) | [Inference notebook](activity/LLAMP/Inference.ipynb) |
| Species activity classification | [triAMPh](https://github.com/BirolLab/triAMPh/tree/bf49522d5327b77b0d51cbe49b4479597a6badc5) | [Authors' selected checkpoint](activity/triAMPh/data/weights_selected/) | [Graph input requirements](activity/triAMPh/README.md) |
| AMP classification, species activity and strain MIC | [tsAMP](https://github.com/YangLab-BUPT/tsAMP/tree/625f89f7e9ea65438a9a5bd386040804728946ac) | [12 checkpoints across three modules](activity/tsAMP/model/) | [Authors' README](activity/tsAMP/README.md) |
| Strain MIC | [APEX-Pathogen](https://gitlab.com/machine-biology-group-public/apex-pathogen/-/tree/417a4441a1e6ef8b10d2352e1c059622d5259f3a) | [Eight ensemble members](activity/APEX-Pathogen/APEX_pathogen_models/) | [APEX_predict.py](activity/APEX-Pathogen/APEX_predict.py) |
| Species MIC | [ANIA](https://github.com/SilverGojo4/ANIA/tree/7bde436e0b5df8e44f9a598e312bd1944006cb3d) | [EC, PA and SA](activity/ANIA/weights/) | [Local inference guide](activity/ANIA/README.md) |
| Hemolysis and HC50 | [HemoPI2 1.3](https://pypi.org/project/hemopi2/1.3/) | [Wheel model directory](hemolysis/HemoPI2/package/hemopi2/Model/) | [Packaged scripts](hemolysis/HemoPI2/package/hemopi2/python_scripts/) |
| AMP classification and hemolysis | [Macrel 1.6.1](https://github.com/BigDataBiology/macrel/tree/d2b35eb0e8aa9f57027408b6b72722a9e36f6d5e) | [Two ONNX models](amp_and_hemolysis/Macrel/macrel/data/models/) | [Macrel README](amp_and_hemolysis/Macrel/README.md) |
| Toxicity | [ToxinPred3](https://github.com/raghavagps/toxinpred3/tree/dcdba833cd48cc8a2090ac90f3319fd9bcb87a1c) | [Unpacked classifier and original ZIP](toxicity/ToxinPred3/model/) | [toxinpred3.py](toxicity/ToxinPred3/toxinpred3.py) |
| Toxicity | [ToxiPep](https://github.com/GGCL7/ToxiPep/tree/18e5e52dfbaf4274317624b6988aa9ee173fdc21) | [Both checkpoints](toxicity/ToxiPep/Code/) | [predict.py](toxicity/ToxiPep/Code/predict.py) |

## tsAMP release

The snapshot contains one [tsAMP-I](activity/tsAMP/model/tsAMP-I/) checkpoint, one [tsAMP-C](activity/tsAMP/model/tsAMP-C/) checkpoint for *Candida albicans* and ten [tsAMP-CS](activity/tsAMP/model/tsAMP-CS/strain/) checkpoints. The downloader does not run upstream training or inference scripts.

The [original ZIP](activity/tsAMP-625f89f7e9ea65438a9a5bd386040804728946ac.zip) contains the complete release. On case-insensitive filesystems, the downloader leaves `data/AMPesm1v/` in that archive because 248 pairs of distinct feature files have names differing only in capitalization. All model checkpoints are extracted on either filesystem.

The separate [ESM-1v encoder](https://github.com/YangLab-BUPT/tsAMP/blob/625f89f7e9ea65438a9a5bd386040804728946ac/README.md#3-feature-extraction-with-esm-1v) is downloaded on first use by the authors' feature extractor. Allow an additional 7.3 GiB for that model.

## Additional specialist models

These versions follow the [BATTLE-AMP benchmark's pinned repositories](https://github.com/szczurek-lab/battleamp-snakemake/tree/8c659c0cc3d69a260b1865984dbea9d1199f651d/models). The length ranges below are the filters in those versions. Keep track of how many sequences each evaluator skips.

| Model and source | Endpoint | Residues | Local files |
|---|---|---:|---|
| [HydrAMP-MIC](https://github.com/szczurek-lab/BattleAMP-hydramp-mic-classifier/tree/af01113a0e3f8240a95ef3f3b820a77ddd37666d) | Binary low-MIC classifier for *E. coli* | 1–25 | [Classifier weights](activity/HydrAMP-MIC/models/mic_classifier/) · [Guide](activity/HydrAMP-MIC/README.md) |
| [MBC-Attention](https://github.com/szczurek-lab/BattleAMP-mbc-attention/tree/df9e03fbc47714a4cf99dac5cd5fe0c572158a4f) | Predicted MIC for *E. coli* | 5–60 | [TensorFlow SavedModel](activity/MBC-Attention/model/whole_train.mdl/) · [Guide](activity/MBC-Attention/README.md) |
| [SenseXAMP](https://github.com/szczurek-lab/BattleAMP-senseXAMP/tree/e09c8e0d327e4b1ff71aa007daa4e61b02bd0aed) | Separate MIC regressors for *E. coli* and *S. aureus*, plus the general classifier used by the wrapper | 6–25 | [Weights](activity/SenseXAMP/weights/) · [Guide](activity/SenseXAMP/README.md) |

HydrAMP-MIC outputs a class probability based on its own training cutoff. It does not provide a continuous MIC. SenseXAMP and MBC-Attention output regression estimates. Their scores should not be averaged with the classifier probabilities. None of these three adds a new species to the seven-target panel.

SenseXAMP's [upstream wrapper](activity/SenseXAMP/inference.sh) uses three checkpoints and a shared ESM-1b encoder. The encoder cache is local to the project. To let Torch find the cache and avoid a second download, set this environment variable from the project root before launching SenseXAMP.

```sh
export TORCH_HOME="$PWD/predictors/activity/SenseXAMP/torch-cache"
```

The three repositories include their own environment specifications. Their setup scripts can install packages and download training data. Those scripts have not been run here.

## ESKAPEE coverage

The local [LLAMP features](activity/LLAMP/data/Genomic_featrues/) and [triAMPh embeddings](activity/triAMPh/data/genomic_embs/) both include *Enterococcus faecium*, *Staphylococcus aureus*, *Klebsiella pneumoniae*, *Acinetobacter baumannii*, *Pseudomonas aeruginosa*, *Enterobacter cloacae* and *Escherichia coli*. The Enterobacter result applies to *E. cloacae* specifically. APEX covers the other six.

- LLAMP includes the [authors' checkpoint](https://drive.google.com/file/d/1hmfL7uRZsHo4pn0o0nqaqPcntxGJIhE7/view) and the [peptide-tuned ESM-2 encoder](https://huggingface.co/Daehun/peptide_tuned_ESM-2/tree/16b0dddc26541a33740a1bf084a7030b373622d5). A relative link under `activity/LLAMP/Daehun/` lets the notebook find the encoder locally when its working directory is `activity/LLAMP/`. The authors specify noncommercial use in their [code license](activity/LLAMP/LICENSE).
- triAMPh includes the authors' graph files and 244 example peptide embeddings. The reference graph in `data/split/msg_positive_edges.csv` alone contains 5,338 distinct peptide IDs. The full evaluation workflow requires additional peptide embeddings, including embeddings for new peptides. The supplied test script evaluates labeled graph edges.

## Local details

- APEX skips peptides longer than 50 residues. It reports MIC in µM. ANIA reports log MIC. Keep the two output scales separate.
- ANIA includes its pinned iFeature and Logging-Toolkit submodules.
- HemoPI2 includes the [original wheel](hemolysis/HemoPI2/hemopi2-1.3-py3-none-any.whl) and its extracted contents. Use the packaged scripts with the bundled weights. The separate [GitHub source snapshot](https://github.com/raghavagps/hemopi2/tree/2b67a5c85422b25ae847100ebaa81ad586950928) under `source/` omits the model files.
- Macrel's `--keep-negatives` option retains all input sequences in its results.
- ToxiPep loads `best_model_0.9.pth` by default from its working directory. The last column gives confidence in the predicted class. Interpret it together with the class label.

## File verification

Repository files were checked against upstream Git file identifiers. The HemoPI2 wheel and LLAMP encoder were checked against published SHA-256 digests. The LLAMP and SenseXAMP downloads were checked for transfer size and PyTorch format. The SenseXAMP checkpoint ZIP integrity checks passed. SHA-256 digests for the Drive checkpoints and Meta encoder files were recorded locally. To recheck the weight files from the project root, run the following command.

```sh
(cd predictors && shasum -a 256 -c SHA256SUMS)
```

[Evaluation notes and model limitations](../docs/frozen-amp-predictors.md)
