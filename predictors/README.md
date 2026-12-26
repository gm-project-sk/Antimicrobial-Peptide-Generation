# Frozen AMP evaluators

Eight models are stored locally with upstream code and documentation. [The reliability review](reliability.md) includes an evaluation of frozen LLAMP on its published test split. The other seven models have not been run here. The four download folders are ignored by Git. The model files stay on this machine when you push the repository.

| Task | Model and source | Local weights | Local entry point |
|---|---|---|---|
| Species MIC | [LLAMP](https://github.com/GIST-CSBL/LLAMP/tree/ca836f7ebe386c347e9462d04f46ce66a92aef47) | [Checkpoint and peptide encoder](activity/LLAMP/model_weight/) | [Inference notebook](activity/LLAMP/Inference.ipynb) |
| Species activity classification | [triAMPh](https://github.com/BirolLab/triAMPh/tree/bf49522d5327b77b0d51cbe49b4479597a6badc5) | [Authors' selected checkpoint](activity/triAMPh/data/weights_selected/) | [Graph input requirements](activity/triAMPh/README.md) |
| Strain MIC | [APEX-Pathogen](https://gitlab.com/machine-biology-group-public/apex-pathogen/-/tree/417a4441a1e6ef8b10d2352e1c059622d5259f3a) | [Eight ensemble members](activity/APEX-Pathogen/APEX_pathogen_models/) | [APEX_predict.py](activity/APEX-Pathogen/APEX_predict.py) |
| Species MIC | [ANIA](https://github.com/SilverGojo4/ANIA/tree/7bde436e0b5df8e44f9a598e312bd1944006cb3d) | [EC, PA and SA](activity/ANIA/weights/) | [Local inference guide](activity/ANIA/README.md) |
| Hemolysis and HC50 | [HemoPI2 1.3](https://pypi.org/project/hemopi2/1.3/) | [Wheel model directory](hemolysis/HemoPI2/package/hemopi2/Model/) | [Packaged scripts](hemolysis/HemoPI2/package/hemopi2/python_scripts/) |
| AMP classification and hemolysis | [Macrel 1.6.1](https://github.com/BigDataBiology/macrel/tree/d2b35eb0e8aa9f57027408b6b72722a9e36f6d5e) | [Two ONNX models](amp_and_hemolysis/Macrel/macrel/data/models/) | [Macrel README](amp_and_hemolysis/Macrel/README.md) |
| Toxicity | [ToxinPred3](https://github.com/raghavagps/toxinpred3/tree/dcdba833cd48cc8a2090ac90f3319fd9bcb87a1c) | [Unpacked classifier and original ZIP](toxicity/ToxinPred3/model/) | [toxinpred3.py](toxicity/ToxinPred3/toxinpred3.py) |
| Toxicity | [ToxiPep](https://github.com/GGCL7/ToxiPep/tree/18e5e52dfbaf4274317624b6988aa9ee173fdc21) | [Both checkpoints](toxicity/ToxiPep/Code/) | [predict.py](toxicity/ToxiPep/Code/predict.py) |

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

Repository files were checked against upstream Git file identifiers. The HemoPI2 wheel and LLAMP encoder were checked against published SHA-256 digests. The LLAMP Google Drive checkpoint was checked for transfer size and PyTorch format. Its SHA-256 was recorded locally. To recheck the weight files from the project root, run the following command.

```sh
(cd predictors && sha256sum -c SHA256SUMS)
```

[Evaluation notes and model limitations](../frozen-amp-predictors.md)
