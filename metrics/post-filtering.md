# Evaluating AMP generators before and after predictor screening

**Research question.** Does changing the organism embedding change how well the generated peptides match the requested species? Does any advantage remain after the same screening rules are applied?

These are secondary outcomes alongside the fidelity, novelty and conditioning metrics in [the main evaluation notes](my.md). All scores below are computational predictions unless a measured label is explicitly mentioned. The numerical examples are hypothetical. Results from papers are labeled separately.

## 1. Should we evaluate each organism separately?

Yes. Keep one group per **requested species**, embedding strategy, architecture and training run. Use the same number of generation attempts for each comparison. Compute each metric within the group first.

| What the predictor takes as input | What to report for peptides generated for species A |
|---|---|
| Peptide and target, or a peptide with separate output columns for each target | Report the result for A. For a conditioning check, also compare with predictions for the other species. |
| Peptide alone | Score each distinct peptide once and summarize the results within the group generated for A. Repeated draws keep their original weight for per-draw rates. |

For example, a peptide generated for two species has one HemoPI2 prediction. Both groups inherit it. If the groups have different hemolysis rates, the two requests led to different collections of peptides.

Keep a copy of the **original draws**, the **subset with full scores** for each analysis, and the **retained set**. Record why any draw was excluded. If selection itself requires a positive prediction, the same rule will give 100% positives among survivors. Use the original pool to assess how often that rule was met.

## 2. What did the generator produce before filtering?

### 2.1. How much of the output could the predictors score?

Let $N$ be the number of attempted draws, $V$ the valid draws and $E$ the valid draws with comparable, full-sequence scores for every endpoint in the particular analysis. The symbols here denote counts.

$$\text{Scoring coverage}=\frac{E}{V},\qquad \text{Fraction of all attempts scored}=\frac{E}{N}$$

If 1,000 draws yield 950 valid sequences and 800 full scores, scoring coverage is 84.2% of valid draws and 80% of all attempts. Missing scores stay unknown. Compute coverage separately for each predictor and for their intersection. This is different from the neighborhood coverage metric used for fidelity.

[AMPHORA, Methods, pp. 17–18](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1) reports 41,180 APEX-scored outputs from 42,000 draws. Length restrictions explain the difference.

### 2.2. How often is activity predicted for the requested organism?

For each requested species $c$, count positives among the $E_c$ draws with a target score. Choose a common activity definition before comparing embeddings. For a MIC regressor, $\tau$ denotes the declared concentration cutoff in the same units as the prediction.

$$p_c=\frac{1}{E_c}\sum_{i=1}^{E_c}\mathbf{1}\{\widehat{\mathrm{MIC}}(x_i,c)\leq\tau\}$$

If 360 of 900 scored draws meet the criterion, the predicted active fraction is 40%. A general AMP classifier answers a separate question about AMP-like sequences, even when the results are grouped by species.

Also report the **median predicted MIC and interquartile range**, the middle half of the values. Lower predicted MIC indicates less predicted concentration needed to inhibit growth. Two collections can have the same positive fraction while their typical MICs differ. A plot of the fraction below each MIC value shows how much the comparison depends on the cutoff.

For embedding strategies A and B, a continuous comparison is

$$\Delta_c=\operatorname{median}_{x\sim A_c}\log_{10}\widehat{\mathrm{MIC}}(x,c)-\operatorname{median}_{x\sim B_c}\log_{10}\widehat{\mathrm{MIC}}(x,c)$$

A positive value favors B on this measure. For example, a gain of 0.30 corresponds to approximately a twofold difference in typical predicted concentration. Use the same units and predictor throughout. These metrics also work when the generator receives only the species and no numerical MIC request.

[AMPHORA, Fig. 3b–c](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1) compares species-level positive fractions and shifts in predicted log MIC under different conditioning settings. The median comparison above is an adaptation. [OmegAMP, Fig. 2a](https://arxiv.org/pdf/2504.17247#page=9) compares conditioned with unconditional generation.

### 2.3. How often do the other predictors raise a flag?

Report the fraction flagged for hemolysis and the fraction flagged for broad toxicity separately. Use the full-score denominator for the relevant endpoint. Report the median and interquartile range of predicted HC50 if available. HC50 is the concentration associated with 50% red-cell lysis. Higher values correspond to less predicted hemolytic activity on that scale.

[BioAMPify, Fig. 8 and Table S9](https://doi.org/10.1007/s12602-026-11022-w) compares ToxinPred3 label proportions across generators. [Zhao et al., Tables 6–7](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1013833) report predicted activity, hemolysis and toxicity on a selected subset. Broad toxicity labels do not establish safety in any specific cell type.

**Optional red-cell selectivity index.** When full-length, positive, quantitative HC50 and MIC estimates are comparable and in the same concentration units, compute a ratio for each peptide and summarize the distribution.

$$\widehat{\mathrm{SI}}(x,c)=\frac{\widehat{\mathrm{HC50}}(x)}{\widehat{\mathrm{MIC}}(x,c)}$$

This describes the predicted separation between two concentration endpoints. It says nothing about preference between bacterial species. Never divide by a log MIC or substitute a class probability. Keep the underlying endpoints visible. The ratio compounds errors in both predictions. [An experimental example of the ratio](https://pmc.ncbi.nlm.nih.gov/articles/PMC7582905/) uses measured endpoints. [QMAP, Fig. 4c](https://www.nature.com/articles/s41598-026-56004-8) found weak HC50 prediction for its baseline, so I would treat this ratio as exploratory.

## 3. Did the requested species actually matter?

### Can two embeddings tie on target activity and behave differently?

Yes. The following **matched-request advantage** is a proposed project metric inspired by the conditioning comparisons in AMPHORA and OmegAMP. Calculate it on the unfiltered pool before any target-specific selection.

Rows are the species requested from the generator. Columns are the species evaluated by the predictor. Every cell $P_{ij}$ is a predicted-positive fraction. Within each row, use the same draws across columns. Use comparable definitions in each column across rows and models.

| Embedding | Requested species | Evaluated on species 1 | Evaluated on species 2 |
|---|---|---:|---:|
| A | 1 | **90%** | 60% |
| A | 2 | 90% | **60%** |
| B | 1 | **80%** | 40% |
| B | 2 | 60% | **70%** |

Both embeddings average 75% on their requested species. Under A, the evaluator favors species 1 equally often whichever species was requested. Under B, requesting species 1 improves its own column by 20 percentage points. Requesting species 2 improves its column by 30 points.

For each evaluated species $j$, compare the matching request with all other requests for that same column. Then average equally over the $C$ species.

$$G_j=P_{jj}-\frac{1}{C-1}\sum_{i\ne j}P_{ij},\qquad G=\frac{1}{C}\sum_{j=1}^{C}G_j$$

The average is **0 percentage points for A** and **25 points for B**. For seven species, compare each matched cell with the other six cells in its column. Display the full matrix next to the summary. This comparison controls for a predictor that systematically gives one species higher scores across all requests.

Report the average diagonal rate alongside the gap. Broadly predicted activity can give a high diagonal rate and a gap near zero. A larger gap can also come entirely from lower off-diagonal rates. Neither pattern proves biological selectivity. Compare $G_B-G_A$ across training runs. If the gap appears only after filtering, selection could explain it.

The [local LLAMP review](../predictors/reliability.md#which-organism-was-more-susceptible) illustrates why this matters. On a selected two-species benchmark, always choosing the more frequent direction scored 80.5% accuracy. LLAMP scored 86.7%, with 70.5% balanced accuracy. Those figures concern labeled records, separate from generated peptides.

## 4. What survives the same screen?

### 4.1. How often do the same peptides satisfy several criteria?

For each requested species, let $E$ count the draws with every required prediction. Let $F$ count the draws among them that satisfy all declared criteria. For example, count how many meet the target activity criterion and have no hemolysis flag. Report a third criterion such as a broad toxicity flag separately if it is included.

$$\text{Joint pass rate}=\frac{F}{E},\qquad \text{Passes per attempt}=\frac{F}{N}$$

The first number describes the fully scored pool. The second describes the result of the entire process, including any loss from invalid or unscored draws. Count the intersection directly. Multiplying the separate pass rates assumes independence.

[NHAMP](https://pubmed.ncbi.nlm.nih.gov/43053137/) reports 83.8% predicted AMP-positive, 71.4% predicted non-hemolytic and 64.7% meeting both in its final benchmark library. Multiplying the separate percentages would give about 59.8%. The paper used general AMP predictions. Substituting a species-specific activity endpoint is our proposed extension.

For several filters, report counts after each step along with the percentage remaining from the preceding step and from the original pool. The order can change how much loss is attributed to each filter. [AMPGen, Fig. 2a](https://www.nature.com/articles/s42003-025-08282-7) illustrates successive screening stages across generators.

### 4.2. How many different sequences survive the same generation budget?

Let $U$ be the number of distinct sequences among the $F$ passing draws. Count each sequence once within the requested species and run. As a further check, count only distinct passes absent from the generator's training data.

$$\text{Distinct passes per 1,000 attempts}=1{,}000\frac{U}{N}$$

| Example for one requested species | Embedding A | Embedding B |
|---|---:|---:|
| Generation attempts | 1,000 | 1,000 |
| Fully scored draws | 900 | 800 |
| Passing draws | 270 | 300 |
| Joint pass rate among fully scored draws | 30% | 37.5% |
| Passes per attempt | 27% | 30% |
| Distinct sequences passing | **210** | **140** |
| Distinct passing sequences absent from training | 180 | 110 |

B passes more often. A produces 70 additional distinct passing sequences for the same budget. Equalize the original number of attempts because duplication can increase as the sample grows. This is a proposed summary for this study.

If a fixed number of survivors is imposed by design, their count cannot distinguish generators. Compare their distinctness and scores from a second evaluator instead.

### 4.3. Does another evaluator also see an improvement after filtering?

Use an evaluator that played no role in training, checkpoint selection, filtering or choosing the screening rules. For each species, restrict the comparison to the original pool with scores from both systems. Let $q_{\mathrm{all}}$ be the second evaluator's positive fraction in that pool and $q_{\mathrm{kept}}$ its positive fraction among the retained members.

$$\text{Change in positive fraction}=q_{\mathrm{kept}}-q_{\mathrm{all}},\qquad \text{Enrichment ratio}=\frac{q_{\mathrm{kept}}}{q_{\mathrm{all}}}$$

For example, a second evaluator labels 200 of 1,000 original draws positive and 60 of the 100 retained draws positive. The fraction rises from 20% to 60%, a gain of 40 percentage points and a threefold enrichment. Report the original and final fractions and counts. A high ratio can start from a tiny baseline. The ratio is undefined if the original fraction is zero. If no draws survive, the retained fraction is undefined.

This measures agreement with another predictor. Shared training data can still make their errors similar. [OmegAMP, Table 2](https://arxiv.org/pdf/2504.17247#page=7) reports 33.8% and 10.5% positives for the same generation setting under two classifiers. [A separate comparison, Table 4](https://link.springer.com/article/10.1186/s13040-026-00558-w) reports multiple AMP classifiers and their consensus.

With measured outcomes, [BATTLE-AMP, Fig. 2c–d](https://academic.oup.com/bib/article/27/6/bbag649/9121306) examines precision among the top 100 and positive likelihood ratios. [Activity-specific benchmarking](https://pmc.ncbi.nlm.nih.gov/articles/PMC13811159/) evaluates early enrichment. Using a second predictor in place of measured labels is a proxy. Reserve precision, experimental hit rate, AUROC, F1 and MIC prediction error for data with appropriate labels.

### 4.4. Did the screen change which kinds of sequences remain?

Compare the length distribution, nearest-training distance and internal diversity in the retained set with equally sized random subsets of the eligible pre-filter pool. For example, if average pairwise edit distance is 0.42 in matched random subsets and 0.30 after screening on the same normalized scale, the difference is $-0.12$. Report the change alongside the pass rate. A large decline indicates that screening concentrated the outputs in a smaller sequence region.

[M3-CAD, Fig. S4](https://doi.org/10.1002/advs.202515835) compares sequence lengths before and after activity filtering. Extending that comparison to novelty and diversity is a proposal for this project.

### 4.5. Did screening change which embedding looks better?

Use a score $s$ for which larger values are preferable, such as the second evaluator's positive fraction. Compare the embedding advantage at both stages.

$$\Delta_{\mathrm{screen}}=(s_{B,\mathrm{kept}}-s_{A,\mathrm{kept}})-(s_{B,\mathrm{all}}-s_{A,\mathrm{all}})$$

If A and B start at 30% and 40%, B leads by 10 points. If they finish at 65% and 60%, B trails by 5 points. The advantage changed by $-15$ percentage points. This describes a reversal under the chosen screen. Report retained counts because the groups may have shrunk by different amounts. The comparison alone cannot establish why the ranking reversed.

## 5. Which local predictors fit these comparisons?

The [local predictor inventory](../predictors/README.md) documents the downloaded checkpoints and [the reliability review](../predictors/reliability.md) describes the existing LLAMP check. Downloaded weights alone do not establish performance on generated peptides.

| Local models | What they can tell us |
|---|---|
| LLAMP | Species-level MIC for all seven planned species. Use one consistent evaluator for the main matrix. The raw model output is log base 10 of MIC in µM. The notebook also prints the converted value. |
| APEX-Pathogen, ANIA | Secondary activity comparisons on six and three of the seven species, respectively. APEX gives strain outputs in µM. ANIA gives base-10 log MIC. Keep strain results visible. [AMPHORA](https://www.biorxiv.org/content/10.64898/2026.07.01.735178v1) averaged log MIC across strains assigned to a species. Its panel includes *E. faecalis* where ours includes *E. cloacae*. |
| tsAMP-I, Macrel | General AMP classification. Group the outputs by requested species. These scores alone cannot show species conditioning. |
| tsAMP-C, tsAMP-CS | The local C checkpoint covers *Candida albicans*. CS checkpoints cover particular strains. Neither supplies a second complete seven-species panel. |
| triAMPh | Species association predictions. The local graph workflow needs additional peptide embeddings before testing new sequences. |
| HydrAMP-MIC, MBC-Attention, SenseXAMP | Additional checks on a limited set of species and lengths. HydrAMP-MIC is a binary classifier. The other two predict MIC for supported targets. |
| HemoPI2, Macrel | Hemolysis flags. HemoPI2 also supplies a quantitative HC50 regression output. |
| ToxinPred3, ToxiPep | Broad toxicity flags. The [local audit](../predictors/reliability.md) found substantial overlap in their training sets. Agreement is correlated evidence. |

Three local details can change a denominator or interpretation.

- [Macrel](../predictors/amp_and_hemolysis/Macrel/macrel/AMP_predict.py#L45-L62) drops AMP-negative rows by default, including their hemolysis results. Keep negatives for whole-pool reporting.
- [HemoPI2 regression](../predictors/hemolysis/HemoPI2/package/hemopi2/python_scripts/hemopi2_regression.py#L47-L60) uses only the first 40 residues of longer sequences in its standard prediction path. Report partial inputs separately. APEX skips sequences longer than 50 residues.
- [ToxiPep](../predictors/toxicity/ToxiPep/Code/predict.py#L117-L123) reports confidence in the assigned class. A high confidence can accompany either class.

## 6. What belongs in the final results?

For every metric $m$, compute a paired difference between B and A within each requested species and training run. For rates, a positive difference means B has a higher rate. A higher adverse flag rate is worse. State the direction for each metric.

$$\Delta_{\mathrm{macro}}=\frac{1}{C}\sum_{c=1}^{C}(m_{B,c}-m_{A,c})$$

Keep all seven species visible and average equally. Repeat across training runs and show the run-to-run spread of the paired differences. If a metric is undefined for any species, report why and label any reduced comparison with its actual species count. Follow the [QMAP common-task principle](https://www.nature.com/articles/s41598-026-56004-8) when comparing predictors. For example, compare LLAMP and ANIA on their shared three species and the same eligible sequences within each generated collection.

For a short presentation I would use three displays.

1. **Before screening** — the request-by-species heatmap for each embedding, with the average matched rate and matched-request advantage.
2. **Through screening** — a per-species table with attempted draws, fully scored draws, activity and adverse flag rates, joint passes and distinct passes per 1,000.
3. **After screening** — a before-and-after plot for a withheld evaluator, with retained counts and the change in diversity. If no comparable withheld evaluator exists, label that result unavailable.

[KPPepGen, Fig. 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC12591163/) illustrates the final distinction. Nine of ten selected peptides met the paper's experimental activity definition. That 90% describes the tested subset. The activity of the full set of 4,000 generated outputs remains unknown.
