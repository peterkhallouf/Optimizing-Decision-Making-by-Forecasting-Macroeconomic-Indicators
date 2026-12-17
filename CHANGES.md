# Changes for the revised manuscript (December 2026)

All results in the revised manuscript are produced by the files in this repository, run on `data_validated.csv` (IMF World Economic Outlook database, October 2025 edition, actual observations only).

## 1-Forecasting_AHP_TOPSIS.ipynb (replaces the previous version)
1. Model-selection rule: VARMA(1,1) is used only if its optimizer converges and its forecasts are plausible; otherwise VAR(1), estimated by least squares, is used if it is stable and its forecasts are plausible; otherwise the country is not modeled.
2. Accuracy: defined only for series with a positive mean over the evaluation years; the country accuracy is the mean over the indicators for which it is defined.
3. Code comments on the model orders corrected (orders fixed in advance).
4. Axis labels removed from the correlation heatmaps (Figure 5 of the manuscript); no change in values.

## manuscript_figures_3_4.py (new)
Produces Figures 3 and 4 of the manuscript (missing actual observations per indicator; average within-country correlations of the 44 candidate indicators).
Usage: `python manuscript_figures_3_4.py data_validated.csv <output_folder>`

## Unchanged
`spearman_composite_score.ipynb` (composite score P and Table 3) and `data_validated.csv`.

Results were obtained with Python 3.13, statsmodels 0.15, pandas 3.0, NumPy 2.5.
