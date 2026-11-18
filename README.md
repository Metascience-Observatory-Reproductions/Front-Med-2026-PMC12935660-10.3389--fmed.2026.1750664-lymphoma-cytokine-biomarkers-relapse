# Reproducing data in "Dynamic changes in serum IL-6, TNF-α, and β₂-microglobulin as early predictors of post-treatment relapse in lymphoma: a prospective cohort study" with a random number generator

**Summary**

- The paper's supplementary spreadsheet `Table_2.XLSX` (260 patients, 27 columns) is reproduced exactly by one NumPy program with seed 2025: **6,500 of 6,500 cells** in 25 columns (everything except `id` and `relapse`).
- The recipe draws, in this order, five normal columns, six 0/1 columns, one more normal column, the pathology category, nine biomarker columns (normal), and the time to event (uniform). The relapse group (rows 1–78) is drawn before the non-relapse group (rows 79–260) in every column.
- The `(mean, SD)` and proportion parameters are the numbers printed in the paper's **Table 1** and **Table 2**. The spreadsheet's own group means and SDs do not equal those printed numbers (0 of 30).
- The paper presents the data as measured serum levels from a prospective cohort and does not say they were simulated. The spreadsheet contains 8 negative concentrations or counts, and non-whole numbers of chemotherapy cycles in 256 of 260 rows.

## Paper

Ma Y., Song J., Song C., Zhang X. "Dynamic changes in serum IL-6, TNF-α, and β₂-microglobulin as early predictors of post-treatment relapse in lymphoma: a prospective cohort study." *Frontiers in Medicine* 2026; 13: 1750664, published 12 February 2026.
[doi:10.3389/fmed.2026.1750664](https://doi.org/10.3389/fmed.2026.1750664) · [Europe PMC](https://europepmc.org/article/PMC/PMC12935660).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

`Table_2.XLSX` (Sheet1) is the paper's only supplementary spreadsheet. It has one row per patient: outcome (`relapse`, `time_to_event_months`), 13 baseline and treatment covariates, the nine serum levels (IL-6, TNF-α and β₂-MG at T1–T3) and two difference columns, `delta_IL6_T2_T1` and `delta_B2MG_T2_T1`. Rows 1–78 are the relapse group, rows 79–260 the non-relapse group. `Front-Med-2026-PMC12935660-10.3389--fmed.2026.1750664-lymphoma-cytokine-biomarkers-relapse.csv` is a verbatim transcription of the sheet (checked cell by cell in `checks.py`, item 1).

What the paper says:

- Methods: "A total of 260 patients with pathologically confirmed lymphoma who had completed standard first-line chemotherapy were enrolled and followed longitudinally."
- Methods: "Serum IL-6 and TNF-α concentrations were quantified using commercially available enzyme-linked immunosorbent assay (ELISA) kits." "Each sample was measured in duplicate, and the mean value was used for analysis."
- Table 2 caption: "Serum levels of IL-6, TNF-α, and β₂-microglobulin at different time points."
- Methods: "All statistical analyses were conducted using R software (version 4.x; R Foundation for Statistical Computing) and SPSS (version 26.0; IBM Corp., Armonk, NY)."
- Data availability statement: "The original contributions presented in the study are included in the article/Supplementary material, further inquiries can be directed to the corresponding author."

The article contains no sentence about simulated, synthetic, random or generated values (a search of the article XML for *simulat*, *synthetic*, *seed*, *hypothetical* and *illustrat* finds none; "random" occurs only in a reference title).

## Finding

```python
import numpy as np

np.random.seed(2025)                      # legacy RandomState, seeded once; draw in this order


def normal(relapse, non_relapse):         # (mean, SD) per group; relapse rows 1-78, then non-relapse rows 79-260
    return np.concatenate([np.random.normal(*relapse, 78), np.random.normal(*non_relapse, 182)])


def binary(p_relapse, p_non_relapse):     # 0/1 column with the group's proportion of 1s
    return np.concatenate([np.random.binomial(1, p_relapse, 78), np.random.binomial(1, p_non_relapse, 182)])


# Table 1 baseline covariates (normal)
age_years = normal((53.20, 12.10), (56.80, 11.50))
BMI = normal((23.80, 3.20), (24.10, 3.00))
LDH_U_L = normal((310.50, 95.30), (250.40, 80.20))
baseline_B2MG_mg_L = normal((3.90, 1.20), (3.10, 1.00))
lymphocyte_1e9_L = normal((1.25, 0.45), (1.50, 0.50))

# Table 1 percentages (0/1 columns)
sex_male = binary(0.6410, 0.5495)
stage_III_IV = binary(0.7692, 0.4945)
high_IPI_3_5 = binary(0.5769, 0.3297)
B_symptoms = binary(0.5128, 0.2747)
RCHOP_based_regimen = binary(0.7692, 0.8516)
autologous_transplant = binary(0.2564, 0.3297)

chemo_cycles = normal((6.20, 1.00), (6.40, 0.80))     # Table 1

# pathology_type: DLBCL, T-cell, Other (remainder); Table 1 percentages
labels = np.array(["DLBCL", "T-cell", "Other"])
pathology_type = np.concatenate([
    labels[np.random.choice(3, 78, p=[0.6410, 0.1923, 1 - 0.6410 - 0.1923])],
    labels[np.random.choice(3, 182, p=[0.5495, 0.1923, 1 - 0.5495 - 0.1923])]])

# Table 2 serum levels at T1, T2, T3 (normal)
IL6_T1_pg_mL = normal((12.73, 4.18), (9.47, 3.31))
IL6_T2_pg_mL = normal((15.84, 4.96), (10.36, 3.44))
IL6_T3_pg_mL = normal((18.59, 5.47), (11.12, 3.87))
TNFa_T1_pg_mL = normal((19.63, 6.33), (15.27, 5.14))
TNFa_T2_pg_mL = normal((23.92, 7.18), (16.51, 5.48))
TNFa_T3_pg_mL = normal((27.84, 7.82), (17.46, 6.12))
B2MG_T1_mg_L = normal((3.87, 1.17), (3.12, 0.97))
B2MG_T2_mg_L = normal((4.54, 1.28), (3.27, 1.05))
B2MG_T3_mg_L = normal((5.16, 1.41), (3.34, 1.08))

# time_to_event_months: uniform on [3, 24) for relapse rows, [24, 36) for non-relapse rows
time_to_event_months = np.concatenate([3 + 21 * np.random.random_sample(78),
                                       24 + 12 * np.random.random_sample(182)])

# derived columns, from the unrounded values
delta_IL6_T2_T1 = IL6_T2_pg_mL - IL6_T1_pg_mL
delta_B2MG_T2_T1 = B2MG_T2_mg_L - B2MG_T1_mg_L

# every printed value is the generated value rounded to 2 decimals
columns = {"time_to_event_months": time_to_event_months, "age_years": age_years, "sex_male": sex_male,
           "BMI": BMI, "pathology_type": pathology_type, "stage_III_IV": stage_III_IV,
           "high_IPI_3_5": high_IPI_3_5, "B_symptoms": B_symptoms, "LDH_U_L": LDH_U_L,
           "baseline_B2MG_mg_L": baseline_B2MG_mg_L, "lymphocyte_1e9_L": lymphocyte_1e9_L,
           "RCHOP_based_regimen": RCHOP_based_regimen, "chemo_cycles": chemo_cycles,
           "autologous_transplant": autologous_transplant, "IL6_T1_pg_mL": IL6_T1_pg_mL,
           "IL6_T2_pg_mL": IL6_T2_pg_mL, "IL6_T3_pg_mL": IL6_T3_pg_mL, "TNFa_T1_pg_mL": TNFa_T1_pg_mL,
           "TNFa_T2_pg_mL": TNFa_T2_pg_mL, "TNFa_T3_pg_mL": TNFa_T3_pg_mL, "B2MG_T1_mg_L": B2MG_T1_mg_L,
           "B2MG_T2_mg_L": B2MG_T2_mg_L, "B2MG_T3_mg_L": B2MG_T3_mg_L,
           "delta_IL6_T2_T1": delta_IL6_T2_T1, "delta_B2MG_T2_T1": delta_B2MG_T2_T1}
for name, values in columns.items():
    print(name, np.round(values[:3], 2) if values.dtype.kind == "f" else values[:3])
```

The same program, as the function `generate()`, is in `replay.py`. Every printed value is the generated value rounded to 2 decimals.

- **Continuous columns: 15 columns × 260 = 3,900 cells.** Each is `normal(mean, SD)` with the group's mean and SD. The pairs are the paper's printed ones: Table 1 for age, BMI, LDH, baseline β₂-MG, lymphocytes and chemotherapy cycles (for example age 53.20 ± 12.10 relapse, 56.80 ± 11.50 non-relapse), Table 2 for the nine biomarker columns (for example IL-6 at T1: 12.73 ± 4.18 and 9.47 ± 3.31).
- **0/1 columns: 6 columns × 260 = 1,560 cells.** Each is `binomial(1, p)` with `p` equal to the Table 1 percentage of the group (for example male 64.10% and 54.95%, Ann Arbor III–IV 76.92% and 49.45%).
- **`pathology_type`: 260 cells.** `choice` of DLBCL, T-cell or Other, with the Table 1 DLBCL and T-cell percentages (64.10/19.23% and 54.95/19.23%); Other is the remainder. The sheet merges Table 1's follicular, marginal zone and mantle cell rows into "Other".
- **`time_to_event_months`: 260 cells.** Uniform on [3, 24) for the relapse rows and on [24, 36) for the non-relapse rows.
- **Derived columns: 520 cells.** `delta_IL6_T2_T1` and `delta_B2MG_T2_T1` equal the difference of the **unrounded** generated T2 and T1 values (260 of 260 each). Differences of the printed, rounded columns match only 204 and 195 rows.

Run `python replay.py` (NumPy only). It exits non-zero on any mismatch and writes `compare.csv`. Its last line:

    6500 of 6500 published cells reproduced (25 columns x 260 rows, seed 2025).

## Published vs generated values

First two rows of each group and the last row (nine of the 25 columns; the rest are in `compare.csv`). Generated values are rounded to 2 decimals as printed.

<table>
<tr><th rowspan="2">id</th><th rowspan="2">relapse</th><th colspan="2">time_to_event_months</th><th colspan="2">age_years</th><th colspan="2">BMI</th><th colspan="2">LDH_U_L</th><th colspan="2">IL6_T1_pg_mL</th><th colspan="2">IL6_T2_pg_mL</th><th colspan="2">TNFa_T3_pg_mL</th><th colspan="2">B2MG_T3_mg_L</th><th colspan="2">delta_IL6_T2_T1</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>1</td><td>11.79</td><td>11.79</td><td>52.08</td><td>52.08</td><td>22.9</td><td>22.9</td><td>370.86</td><td>370.86</td><td>10.88</td><td>10.88</td><td>17.5</td><td>17.5</td><td>20.49</td><td>20.49</td><td>6.9</td><td>6.9</td><td>6.62</td><td>6.62</td></tr>
<tr><td>2</td><td>1</td><td>3.17</td><td>3.17</td><td>62.08</td><td>62.08</td><td>24.06</td><td>24.06</td><td>148.3</td><td>148.3</td><td>12.9</td><td>12.9</td><td>13.89</td><td>13.89</td><td>20.26</td><td>20.26</td><td>4.68</td><td>4.68</td><td>0.99</td><td>0.99</td></tr>
<tr><td>78</td><td>1</td><td>11.32</td><td>11.32</td><td>56.26</td><td>56.26</td><td>22.94</td><td>22.94</td><td>247.95</td><td>247.95</td><td>9.03</td><td>9.03</td><td>27.01</td><td>27.01</td><td>27.28</td><td>27.28</td><td>3.72</td><td>3.72</td><td>17.98</td><td>17.98</td></tr>
<tr><td>79</td><td>0</td><td>35.85</td><td>35.85</td><td>38.85</td><td>38.85</td><td>20.73</td><td>20.73</td><td>290.98</td><td>290.98</td><td>11.52</td><td>11.52</td><td>9.15</td><td>9.15</td><td>12.62</td><td>12.62</td><td>1.81</td><td>1.81</td><td>-2.37</td><td>-2.37</td></tr>
<tr><td>80</td><td>0</td><td>29.77</td><td>29.77</td><td>68.76</td><td>68.76</td><td>19.93</td><td>19.93</td><td>300.43</td><td>300.43</td><td>12.09</td><td>12.09</td><td>15.73</td><td>15.73</td><td>17.44</td><td>17.44</td><td>0.98</td><td>0.98</td><td>3.64</td><td>3.64</td></tr>
<tr><td>260</td><td>0</td><td>30.96</td><td>30.96</td><td>48.72</td><td>48.72</td><td>28.78</td><td>28.78</td><td>284.32</td><td>284.32</td><td>9.68</td><td>9.68</td><td>7.62</td><td>7.62</td><td>31.96</td><td>31.96</td><td>2.23</td><td>2.23</td><td>-2.06</td><td>-2.06</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Transcription.** The CSV equals `Table_2.XLSX` in 7,020 of 7,020 cells; `relapse` is 1 for rows 1–78 and 0 for rows 79–260, and `id` runs 1–260.
2. **The printed summaries are the generator's parameters, not the sheet's statistics.** None of the 30 group means (15 columns × 2 groups) and none of the 30 group SDs in the sheet equals the printed value at 2 decimals (age, relapse: printed 53.20 ± 12.10, sheet 52.34 ± 11.27). The Table 1 "Total" means equal the 78/182-weighted mean of the two printed group means in 6 of 6 rows; the Total SDs do not equal the pooled SDs (age 11.70 versus 11.78).
3. **Table 1 counts versus the sheet.** Of 16 group counts (sex, stage, IPI, B symptoms, R-CHOP, transplant, DLBCL, T-cell), 1 is equal (e.g. male 50/100 printed, 49/102 in the sheet). Table 1's subtype rows sum to 80 (relapse group, n = 78) and 180 (non-relapse, n = 182).
4. **p values.** The printed p values differ from a Welch t test on the printed means, SDs and group sizes (age 0.045 versus 0.027; LDH 0.002 versus 3.2e-06; β₂-MG 0.003 versus 9.1e-07; lymphocytes 0.010 versus 1.1e-04). They also differ from the same test on the sheet.
5. **Tables 3 and 4 versus the sheet.** Univariate odds ratios recomputed from the sheet differ from Table 3 (IL-6 at T2: 1.41 [1.28–1.54] versus printed 1.12 [1.08–1.17]; β₂-MG at T2: 2.85 versus 1.55; autologous transplant: 0.34 versus 0.78). AUCs: IL-6 0.82 versus 0.82, TNF-α 0.83 versus 0.79, β₂-MG 0.79 versus 0.85. The paper does not say Tables 3–5 were computed from this spreadsheet.
6. **Plausibility as measurements.** 8 negative values (LDH −4.94, lymphocytes −0.06, IL-6 −1.85 and −0.15, TNF-α −0.22 and −1.68, β₂-MG −0.01 and −0.19). IL-6 is below the stated 1.0 pg/mL lower detection limit in 3 values and TNF-α below 2.0 pg/mL in 3. `chemo_cycles` (cycles completed) is not a whole number in 256 of 260 rows (range 3.56–8.20). Time to event is 3.10–23.69 months for relapse rows and 24.12–35.95 for non-relapse rows, with no overlap.
7. **Derived columns.** 260 of 260 from unrounded values, 204 and 195 of 260 from the rounded columns.
8. **Thresholds.** For 0/1 columns and `pathology_type`, the stream fixes each threshold only to an interval. All 14 group thresholds taken from the Table 1 percentages lie inside their intervals (for example male, relapse: stream allows 0.6348–0.6419, Table 1 gives 0.6410).
9. **Raw draw positions.** Time to event sits at draws 6716–6975 of `random_sample`, and the six 0/1 columns at draws 1654–3213 (260 each), in 260 of 260 cells each.

## Not explained

- `id` (1–260) and `relapse` (1 for the first 78 rows) are not random draws; they follow the group structure.
- The thresholds of the 0/1 and pathology columns are determined only up to the intervals in item 8. The Table 1 percentages are one choice inside them; `replay.py` reproduces every cell with them.
- Where the means, SDs and proportions came from is not explained. They equal the printed Table 1 and Table 2 values, and the paper does not say how those were obtained.
- The sheet's `sex_male`, stage, IPI and other counts differ from Table 1 (item 3), and Tables 3–5 do not match the sheet (item 5). Whether another dataset lies behind those tables is not known.
- Supplementary Tables S1–S5 and Supplementary Figures S1–S3 are cited in the text but were not among the files screened.

## Open checks

- An earlier version of this work (preprint, thesis, conference abstract) by the same authors was not searched for.
- Tables 3–5 (multivariable models, Cox regression) and the Kaplan–Meier figures were not recomputed from the sheet.
- The other supplementary files and the published PDF figures were not compared with the sheet.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## Technical notes

- The stream is NumPy's legacy `RandomState` (Mersenne Twister, seeded with 2025). `normal` uses the polar method on pairs of doubles, with rejection, so its position in the stream depends on the draws before it. `binomial(1, p)` takes one double per value (1 if u ≤ p for p > 0.5, else 1 if u > 1 − p). `choice(..., p=...)` takes one double per value and compares it with the cumulative probabilities.
- A screen that looks only for normal draws sees the 0/1 and pathology columns as gaps. In its numbering (normal-draw positions, "even" alignment) the blocks are age 0–259, BMI 260–519, LDH 520–779, baseline β₂-MG 780–1039, lymphocytes 1040–1299, chemotherapy cycles 2568–2827, and the nine biomarker columns 3024–5363 in column order; the gaps 1300–2567 and 2828–3023 are the six 0/1 columns and the pathology column. Time to event is at draw positions 6716–6975 of the uniform stream.
- Within each column, the relapse group (78 values) comes immediately before the non-relapse group (182), as in the sheet, so each column is one stretch of 260.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_2.XLSX [Sheet1], column 'time_to_event_months' | `np.random.seed(2025)`, then `24 + 12 * np.random.random_sample(6976)` | `rng(2025)`, then `24 + 12 * rand(6976, 1)` | 6794–6975 | 182 of 182 |
| F1B2 | Table_2.XLSX [Sheet1], column 'age_years' | `np.random.seed(2025)`, then `np.random.normal(56.8, 11.5, 260)` | — | 78–259 | 182 of 182 |
| F1B3 | Table_2.XLSX [Sheet1], column 'BMI' | `np.random.seed(2025)`, then `np.random.normal(24.1, 3, 520)` | — | 338–519 | 182 of 182 |
| F1B4 | Table_2.XLSX [Sheet1], column 'LDH_U_L' | `np.random.seed(2025)`, then `np.random.normal(250.4, 80.2, 780)` | — | 598–779 | 182 of 182 |
| F1B5 | Table_2.XLSX [Sheet1], column 'baseline_B2MG_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.1, 1, 1040)` | — | 858–1039 | 182 of 182 |
| F1B6 | Table_2.XLSX [Sheet1], column 'lymphocyte_1e9_L' | `np.random.seed(2025)`, then `np.random.normal(1.5, 0.5, 1300)` | — | 1118–1299 | 182 of 182 |
| F1B7 | Table_2.XLSX [Sheet1], column 'chemo_cycles' | `np.random.seed(2025)`, then `np.random.normal(6.4, 0.8, 2828)` | — | 2646–2827 | 182 of 182 |
| F1B8 | Table_2.XLSX [Sheet1], column 'IL6_T1_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(9.47, 3.31, 3284)` | — | 3102–3283 | 182 of 182 |
| F1B9 | Table_2.XLSX [Sheet1], column 'IL6_T2_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(10.36, 3.44, 3544)` | — | 3362–3543 | 182 of 182 |
| F1B10 | Table_2.XLSX [Sheet1], column 'IL6_T3_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(11.12, 3.87, 3804)` | — | 3622–3803 | 182 of 182 |
| F1B11 | Table_2.XLSX [Sheet1], column 'TNFa_T1_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(15.27, 5.14, 4064)` | — | 3882–4063 | 182 of 182 |
| F1B12 | Table_2.XLSX [Sheet1], column 'TNFa_T2_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(16.51, 5.48, 4324)` | — | 4142–4323 | 182 of 182 |
| F1B13 | Table_2.XLSX [Sheet1], column 'TNFa_T3_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(17.46, 6.12, 4584)` | — | 4402–4583 | 182 of 182 |
| F1B14 | Table_2.XLSX [Sheet1], column 'B2MG_T1_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.12, 0.97, 4844)` | — | 4662–4843 | 182 of 182 |
| F1B15 | Table_2.XLSX [Sheet1], column 'B2MG_T2_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.27, 1.05, 5104)` | — | 4922–5103 | 182 of 182 |
| F1B16 | Table_2.XLSX [Sheet1], column 'B2MG_T3_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.34, 1.08, 5364)` | — | 5182–5363 | 182 of 182 |
| F1B17 | Table_2.XLSX [Sheet1], column 'time_to_event_months' | `np.random.seed(2025)`, then `3 + 21 * np.random.random_sample(6794)` | `rng(2025)`, then `3 + 21 * rand(6794, 1)` | 6716–6793 | 78 of 78 |
| F1B18 | Table_2.XLSX [Sheet1], column 'age_years' | `np.random.seed(2025)`, then `np.random.normal(53.2, 12.1, 78)` | — | 0–77 | 78 of 78 |
| F1B19 | Table_2.XLSX [Sheet1], column 'BMI' | `np.random.seed(2025)`, then `np.random.normal(23.8, 3.2, 338)` | — | 260–337 | 78 of 78 |
| F1B20 | Table_2.XLSX [Sheet1], column 'LDH_U_L' | `np.random.seed(2025)`, then `np.random.normal(310.5, 95.3, 598)` | — | 520–597 | 78 of 78 |
| F1B21 | Table_2.XLSX [Sheet1], column 'baseline_B2MG_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.9, 1.2, 858)` | — | 780–857 | 78 of 78 |
| F1B22 | Table_2.XLSX [Sheet1], column 'lymphocyte_1e9_L' | `np.random.seed(2025)`, then `np.random.normal(1.25, 0.45, 1118)` | — | 1040–1117 | 78 of 78 |
| F1B23 | Table_2.XLSX [Sheet1], column 'chemo_cycles' | `np.random.seed(2025)`, then `np.random.normal(6.2, 1, 2646)` | — | 2568–2645 | 78 of 78 |
| F1B24 | Table_2.XLSX [Sheet1], column 'IL6_T1_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(12.73, 4.18, 3102)` | — | 3024–3101 | 78 of 78 |
| F1B25 | Table_2.XLSX [Sheet1], column 'IL6_T2_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(15.84, 4.96, 3362)` | — | 3284–3361 | 78 of 78 |
| F1B26 | Table_2.XLSX [Sheet1], column 'IL6_T3_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(18.59, 5.47, 3622)` | — | 3544–3621 | 78 of 78 |
| F1B27 | Table_2.XLSX [Sheet1], column 'TNFa_T1_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(19.63, 6.33, 3882)` | — | 3804–3881 | 78 of 78 |
| F1B28 | Table_2.XLSX [Sheet1], column 'TNFa_T2_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(23.92, 7.18, 4142)` | — | 4064–4141 | 78 of 78 |
| F1B29 | Table_2.XLSX [Sheet1], column 'TNFa_T3_pg_mL' | `np.random.seed(2025)`, then `np.random.normal(27.84, 7.82, 4402)` | — | 4324–4401 | 78 of 78 |
| F1B30 | Table_2.XLSX [Sheet1], column 'B2MG_T1_mg_L' | `np.random.seed(2025)`, then `np.random.normal(3.87, 1.17, 4662)` | — | 4584–4661 | 78 of 78 |
| F1B31 | Table_2.XLSX [Sheet1], column 'B2MG_T2_mg_L' | `np.random.seed(2025)`, then `np.random.normal(4.54, 1.28, 4922)` | — | 4844–4921 | 78 of 78 |
| F1B32 | Table_2.XLSX [Sheet1], column 'B2MG_T3_mg_L' | `np.random.seed(2025)`, then `np.random.normal(5.16, 1.41, 5182)` | — | 5104–5181 | 78 of 78 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Front-Med-2026-PMC12935660-10.3389--fmed.2026.1750664-lymphoma-cytokine-biomarkers-relapse.csv` | the sheet `Table_2.XLSX` transcribed, with the paper's own column names |
| `replay.py` | regenerates all 6,500 values with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `checks.py` | the supporting observations above (needs NumPy and SciPy; `openpyxl` and `sources/` are optional) |
| `compare.csv` | published value, generated value (exact) and diff for each cell, written by `replay.py` |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the downloaded supplementary file; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was not received for this work and/or its publication."
