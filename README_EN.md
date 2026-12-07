> [Versão em português](README.md)

# PNS 2019: difficulty in IADLs among older adults with hypertension and/or diabetes

## Question

Among people aged 60 or older with self-reported hypertension (HTN) and/or diabetes mellitus (DM), do social data and leisure-time exercise help identify current difficulty in at least one Instrumental Activity of Daily Living (IADL)? Does a more complex algorithm improve the result? Does the model fail the same way across groups?

Cross-sectional, predictive, exploratory study. The outcome includes mild difficulty. It is not a diagnosis of dependence, does not predict future decline, and does not support causal inference or a clinical recommendation.

## Main result

- Validated base (Revision 3): **13,252 people** (aged 60 or older, HTN and/or DM, excluding exclusively gestational diagnoses). Weighted prevalence of difficulty in at least 1 IADL: **36.70%** (95% CI: 35.35%–38.06%).
- Split by PSU, with no overlap: training with 10,602 people (5,023 PSUs), test with 2,650 people (1,299 PSUs). Fixed seed: `SEED = 20261206`.
- Weighted logistic regression, test AUC: **0.709** (Clinical), **0.747** (+ Social), **0.762** (+ Exercise). Thresholds set on the training set only (weighted Youden, OOF): 0.437 / 0.319 / 0.318.
- XGBoost on the full block: AUC **0.766**, vs. 0.762 for logistic regression. Difference 0.004 (exploratory interval −0.001 to 0.010, which includes zero). Brier 0.1861 vs. 0.1865. Logistic regression stayed as the reference model, for its interpretability and calibration (slope 0.974 vs. 1.086 for XGBoost; target 1.0).
- **Subgroup audit (same threshold for all):** the largest contrast was by age. Sensitivity 41.0% (60–69 years) and 98.8% (80 years or older), a difference of 57.8 p.p. (exploratory interval 48.1 to 66.2 p.p.). Specificity 77.5% and 7.4%, respectively. That is performance at the same threshold. It does not show that age caused the difference. I do not report estimates for Amarela (n = 26) and Indigenous (n = 17), under the project's precision criteria.
- **Calibration by group:** the Parda group had a mean deviation of **−5.9 p.p.** (exploratory interval −10.0 to −1.8 p.p.). The mean predicted value was 5.9 p.p. below the observed prevalence in that group. Exploratory finding, at the same single threshold.

![Weighted ROC curve](resultados/roc_ponderada.png)

![Confusion matrices](resultados/matrizes_confusao.png)

![Calibration — Logistic and XGBoost](resultados/calibracao_comparacao.png)

![Subgroup audit](resultados/erros_por_subgrupo.png)

![Forest plot — odds ratios of the full block](resultados/forest_plot_odds_ratios.png)

![Weighted prevalences by group — EDA](resultados/grafico_prevalencias_aivd_pos_estratificacao.png)

Group prevalences (Schooling, Race/color, Leisure-time exercise) use the post-stratified tables from notebook 01. Higher prevalence with no schooling / incomplete primary education (44.9%) and among those who do not exercise in their leisure time (43.7%). Lower with complete secondary education or higher (18.2%) and among those who exercise (20.1%). The intervals are 95% with post-stratification. Groups with small n and high CV (Amarela, Indigenous) have wide intervals and call for caution.

The odds ratios are adjusted odds ratios in training, with weights. They are not prevalence ratios. Because the outcome is common, an OR does not translate into "% less probability". The `odds_ratios_treino.csv` table carries no inferential intervals from the sampling design, so the forest plot has no interval bars. Leisure-time exercise (yes vs. no) had an adjusted OR of 0.453 in the full block. That describes an association in training. It does not show a protective effect.

## Repository structure

```text
notebooks/
  01_eda_pns2019.ipynb              # Steps 1 and 2 — collection, cleaning, and EDA (Revision 3)
  02_regressao_logistica.ipynb      # Step 3.1 — weighted logistic regression
  03_calibracao_xgboost.ipynb      # Step 3.2 — calibration and XGBoost comparison
  04_auditoria_subgrupos.ipynb     # Step 3.3 — subgroup audit
  gerar_tabelas_post_python.py      # Post-stratified tables from R (01, cell 12) reproduced in Python
  gerar_figura_eda.py               # EDA figure (01, cell 14) from those tables
resultados/
  *.csv                             # aggregated results only
  *.png                             # figures, 300 dpi
README.md
.gitignore
requirements.txt
```

## How to run

Open the notebooks in step order. Always run with the repository root as the working directory. The `dados_pns/`, `resultados/` and `resultados_etapa31/32/33/` paths are relative to the root. Opening a notebook from inside `notebooks/` (or with another working directory in Colab) makes the code fail to find the validated base and fall back to a full rebuild from the public IBGE microdata. Install dependencies with `pip install -r requirements.txt`. When the validated CSV is not available, the steps that need it rebuild the base from the public IBGE sources. Keep the PSU split. Do not tune the model on the test set or reuse it as if it were a new independent validation.

This repository **contains no microdata, partition identifiers, or individual-level predictions**. The `.gitignore` blocks `dados_pns/`, `df_clean_pns2019.csv`, `particao_upas_local.csv` and individual prediction files.

## Notes

- The confusion-matrix titles carry each block's OOF threshold: Clinical 0.437, + Social 0.319, + Exercise 0.318. The sensitivity/specificity flip between blocks comes from the change in cutoff.
- `max_depth = 1` in all three XGBoost blocks means strictly additive trees, with no relevant interactions that logistic regression missed.
- In XGBoost I used raw weights. Dividing the weights by their mean (~1.561) changed the effective regularization: `reg_lambda` became ~1.561 and `min_child_weight` ~15.6, instead of 1 and 10. I tested both ways. With raw weights the search still picked depth 1 with 300 trees, the AUC was 0.7662 (before 0.7658) and the ΔAUC 0.0039 (before 0.0036). Nothing relevant changed.
- The base's SHA-256 is checked by assert on every run (`5e1d136b…`). Notebook 04's threshold is recalculated on the training folds and checked against the original value (0.3181034962487719).
- Schooling went into the measures, the plots, and the contrasts in step 3.3. `desvio_medio` went into `contrastes_exploratorios.csv`.
- The EDA figure uses the post-stratified tables from R (`survey` 4.5, R 4.5.3, installed via conda-forge/Miniforge). I ran cell 12 of notebook 01 and checked: prevalence 36.70% (CI 35.35%–38.06%), matching Revision 3. Without R, the tables can be reproduced in Python with the same method (`gerar_tabelas_post_python.py`) and the figure generated with `gerar_figura_eda.py` — the point estimates are the same, the CIs differ by at most ~0.10 p.p. One detail: R needs to run with a UTF-8 locale (`LC_ALL=C.UTF-8`); without it, accented labels come out truncated in the CSVs.

## Methodological limitations and scope

Cross-sectional and internal study. AUC measures discrimination and does not prove clinical utility, future performance, or causality. Weighted metrics are not full inference from the sampling design. The PSU-bootstrap intervals are exploratory. If the question is to predict future decline, it needs another design and temporal or external validation. I do not present the subgroup analysis as proof of causal discrimination or of equity, nor do I propose group-specific thresholds on the basis of this test.

Sources: [IBGE PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) and [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378).
