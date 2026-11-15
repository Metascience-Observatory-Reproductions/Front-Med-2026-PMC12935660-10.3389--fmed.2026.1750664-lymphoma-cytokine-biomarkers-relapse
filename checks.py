"""Consistency checks that need no knowledge of the generator, plus a few that use replay.py's
program.  Prints numbered observations.  Needs numpy and scipy; openpyxl is optional (check 1)."""
import csv
import glob
from pathlib import Path

import numpy as np
from scipy import stats

import replay

HERE = Path(__file__).resolve().parent
CSV = [p for p in sorted(glob.glob(str(HERE / "*.csv"))) if not p.endswith("compare.csv")][0]
with open(CSV, newline="") as f:
    ROWS = list(csv.DictReader(f))
N, NR = len(ROWS), 78


def col(k):
    return np.array([r[k] for r in ROWS])


def fcol(k):
    return col(k).astype(float)


REL = np.arange(N) < NR
gen = replay.generate()

# ---------------------------------------------------------------------------------------------
print("1. Transcription")
try:
    import openpyxl
    wb = openpyxl.load_workbook(HERE / "sources" / "Table_2.XLSX", read_only=True)
    xl = list(wb.active.iter_rows(values_only=True))
    same = sum(str(a) == str(b) if not isinstance(b, float) else float(a) == b
               for xr, cr in zip(xl[1:], ROWS) for a, b in zip(cr.values(), xr))
    print(f"   {CSV.split('/')[-1][:40]}...csv equals sources/Table_2.XLSX Sheet1 in {same} of {(len(xl) - 1) * len(xl[0])} cells")
except Exception as e:                                           # sources/ is not distributed
    print(f"   (skipped: sources/Table_2.XLSX or openpyxl not available: {type(e).__name__})")
print(f"   {N} rows; id = 1..{N}: {list(map(int, col('id'))) == list(range(1, N + 1))};"
      f" relapse = 1 for rows 1-{NR} and 0 for rows {NR + 1}-{N}: "
      f"{(fcol('relapse')[:NR] == 1).all() and (fcol('relapse')[NR:] == 0).all()}")

# ---------------------------------------------------------------------------------------------
print("2. Printed means and SDs (Tables 1 and 2) versus the spreadsheet's own group means and SDs")
n_mean = n_sd = n_tot = 0
rows2 = []
for k, ((m1, s1), (m0, s0)) in replay.NORMAL.items():
    x = fcol(k)
    for lab, sel, m, s in (("relapse", REL, m1, s1), ("non-relapse", ~REL, m0, s0)):
        sm, ss = x[sel].mean(), x[sel].std(ddof=1)
        n_mean += abs(sm - m) < 0.005 + 1e-9
        n_sd += abs(ss - s) < 0.005 + 1e-9
        n_tot += 1
        rows2.append((k, lab, m, s, sm, ss))
print(f"   {n_tot} group means / SDs compared (15 columns x 2 groups): {n_mean} sheet means and {n_sd} sheet SDs "
      f"equal the printed values at 2 decimals")
for r in rows2[:4]:
    print("   e.g. %-20s %-11s printed %.2f +/- %.2f   sheet %.2f +/- %.2f" % r)
print("   The printed values are exactly the (mean, SD) pairs that replay.py passes to the generator.")

# Table 1 'Total' column = pooled combination of the two printed groups, not of the sheet
tot = {"age_years": (55.72, 11.70), "BMI": (24.01, 3.05), "LDH_U_L": (268.43, 88.50),
       "baseline_B2MG_mg_L": (3.34, 1.08), "lymphocyte_1e9_L": (1.43, 0.49), "chemo_cycles": (6.34, 0.87)}
n_tm = sum(abs(tot[k][0] - (NR * replay.NORMAL[k][0][0] + (N - NR) * replay.NORMAL[k][1][0]) / N) < 0.0051 for k in tot)
print(f"   Table 1 'Total' means equal the 78/182-weighted mean of the two printed group means in {n_tm} of {len(tot)} rows")
print("   Table 1 'Total' column versus pooling the printed group values (78/182 weights), and versus the sheet:")
for k, (tm, ts) in tot.items():
    (m1, s1), (m0, s0) = replay.NORMAL[k]
    pm = (NR * m1 + (N - NR) * m0) / N
    pv = ((NR - 1) * s1 ** 2 + (N - NR - 1) * s0 ** 2 + NR * (m1 - pm) ** 2 + (N - NR) * (m0 - pm) ** 2) / (N - 1)
    x = fcol(k)
    print(f"   {k:20s} printed {tm:7.2f} +/- {ts:6.2f}  pooled-from-printed-groups {pm:7.2f} +/- {pv ** .5:6.2f}"
          f"  sheet {x.mean():7.2f} +/- {x.std(ddof=1):6.2f}")

# ---------------------------------------------------------------------------------------------
print("3. Table 1 counts versus the spreadsheet (relapse n=78 / non-relapse n=182)")
T1 = {"sex_male": ("Male sex", 50, 100), "stage_III_IV": ("Ann Arbor III-IV", 60, 90),
      "high_IPI_3_5": ("High IPI 3-5", 45, 60), "B_symptoms": ("B symptoms", 40, 50),
      "RCHOP_based_regimen": ("R-CHOP", 60, 155), "autologous_transplant": ("Autologous SCT", 20, 60)}
n_eq = 0
for k, (lab, a, b) in T1.items():
    x = fcol(k)
    sa, sb = int(x[REL].sum()), int(x[~REL].sum())
    n_eq += (sa == a) + (sb == b)
    print(f"   {lab:18s} Table 1 {a:3d} / {b:3d}   sheet {sa:3d} / {sb:3d}")
path = col("pathology_type")
for lab, a, b, key in (("DLBCL", 50, 100, "DLBCL"), ("T-cell", 15, 35, "T-cell")):
    sa, sb = int((path[REL] == key).sum()), int((path[~REL] == key).sum())
    n_eq += (sa == a) + (sb == b)
    print(f"   {lab:18s} Table 1 {a:3d} / {b:3d}   sheet {sa:3d} / {sb:3d}")
print(f"   {n_eq} of 16 counts equal.  Sheet 'Other' (follicular + marginal zone + mantle cell in Table 1): "
      f"{int((path[REL] == 'Other').sum())} / {int((path[~REL] == 'Other').sum())} versus Table 1 15 / 45.")
print(f"   Table 1 subtype rows sum to {50 + 15 + 8 + 5 + 2} (relapse, n=78) and {100 + 35 + 22 + 13 + 10} "
      f"(non-relapse, n=182).")

# ---------------------------------------------------------------------------------------------
print("4. p values: printed value, Welch t test on the printed mean/SD/n, Welch t test on the sheet")
PV = {"age_years": "0.045", "BMI": "0.421", "LDH_U_L": "0.002", "baseline_B2MG_mg_L": "0.003",
      "lymphocyte_1e9_L": "0.010", "chemo_cycles": "0.083", "B2MG_T1_mg_L": "0.002"}
for k, pp in PV.items():
    (m1, s1), (m0, s0) = replay.NORMAL[k]
    p_pr = stats.ttest_ind_from_stats(m1, s1, NR, m0, s0, N - NR, equal_var=False).pvalue
    x = fcol(k)
    p_sh = stats.ttest_ind(x[REL], x[~REL], equal_var=False).pvalue
    print(f"   {k:20s} printed p = {pp}   from printed summaries {p_pr:.2g}   from sheet {p_sh:.2g}")

# ---------------------------------------------------------------------------------------------
def logit(y, x):
    X = np.column_stack([np.ones(len(x)), x])
    b = np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ b))
        H = X.T @ (X * (p * (1 - p))[:, None])
        b = b + np.linalg.solve(H, X.T @ (y - p))
    se = np.sqrt(np.diag(np.linalg.inv(H)))[1]
    return np.exp(b[1]), np.exp(b[1] - 1.96 * se), np.exp(b[1] + 1.96 * se)


print("5. Table 3 univariate odds ratios (relapse) and Table 4 AUCs: printed versus recomputed from the sheet")
y = fcol("relapse")
for k, lab, pr in (("IL6_T2_pg_mL", "IL-6 T2 (per pg/mL)", "1.12 (1.08-1.17)"),
                   ("TNFa_T2_pg_mL", "TNF-a T2 (per pg/mL)", "1.06 (1.03-1.09)"),
                   ("B2MG_T2_mg_L", "B2-MG T2 (per mg/L)", "1.55 (1.28-1.88)"),
                   ("delta_IL6_T2_T1", "delta IL-6 (T2-T1)", "1.21 (1.11-1.32)"),
                   ("delta_B2MG_T2_T1", "delta B2-MG (T2-T1)", "1.34 (1.12-1.60)"),
                   ("stage_III_IV", "Ann Arbor III-IV", "2.40 (1.45-3.97)"),
                   ("high_IPI_3_5", "High IPI", "2.20 (1.35-3.58)"),
                   ("autologous_transplant", "Autologous SCT", "0.78 (0.45-1.35)"),
                   ("age_years", "Age (per year)", "1.01 (0.99-1.03)"),
                   ("sex_male", "Sex (male)", "1.32 (0.80-2.16)")):
    o, lo, hi = logit(y, fcol(k))
    print(f"   {lab:22s} printed OR {pr:17s} sheet OR {o:5.2f} ({lo:.2f}-{hi:.2f})")
for k, lab, pr in (("IL6_T2_pg_mL", "IL-6 T2", 0.82), ("TNFa_T2_pg_mL", "TNF-a T2", 0.79), ("B2MG_T2_mg_L", "B2-MG T2", 0.85)):
    r = stats.rankdata(fcol(k))
    a = (r[y == 1].sum() - NR * (NR + 1) / 2) / (NR * (N - NR))
    print(f"   AUC {lab:9s} printed {pr:.2f}   sheet {a:.2f}")
print("   (The paper does not say Tables 3-5 were computed from this spreadsheet; the comparison only shows they are not.)")

# ---------------------------------------------------------------------------------------------
print("6. Plausibility of the values as laboratory measurements")
conc = ["LDH_U_L", "baseline_B2MG_mg_L", "lymphocyte_1e9_L", "IL6_T1_pg_mL", "IL6_T2_pg_mL", "IL6_T3_pg_mL",
        "TNFa_T1_pg_mL", "TNFa_T2_pg_mL", "TNFa_T3_pg_mL", "B2MG_T1_mg_L", "B2MG_T2_mg_L", "B2MG_T3_mg_L"]
neg = [(k, int(r["id"]), float(r[k])) for k in conc for r in ROWS if float(r[k]) < 0]
print(f"   negative concentrations/counts: {len(neg)}: " + ", ".join(f"{k} id {i} = {v}" for k, i, v in neg))
il_low = sum(int((fcol(k) < 1.0).sum()) for k in ("IL6_T1_pg_mL", "IL6_T2_pg_mL", "IL6_T3_pg_mL"))
tnf_low = sum(int((fcol(k) < 2.0).sum()) for k in ("TNFa_T1_pg_mL", "TNFa_T2_pg_mL", "TNFa_T3_pg_mL"))
print(f"   below the stated lower detection limit: IL-6 < 1.0 pg/mL: {il_low} values; TNF-a < 2.0 pg/mL: {tnf_low} values")
cc = fcol("chemo_cycles")
print(f"   'chemo_cycles' (number of chemotherapy cycles completed) is not a whole number in "
      f"{int((cc != np.round(cc)).sum())} of {N} rows (range {cc.min():.2f}-{cc.max():.2f})")
t = fcol("time_to_event_months")
print(f"   time_to_event_months: relapse rows {t[REL].min():.2f}-{t[REL].max():.2f}, non-relapse rows "
      f"{t[~REL].min():.2f}-{t[~REL].max():.2f} (the two ranges do not overlap); "
      f"the paper's inclusion criterion is at least 24 months of follow-up")

# ---------------------------------------------------------------------------------------------
print("7. Derived columns (delta = T2 - T1)")
for d, (a, b) in replay.DELTAS.items():
    pub = fcol(d)
    un = int((np.round(gen[a] - gen[b], 2) == pub).sum())
    ro = int((np.round(fcol(a) - fcol(b), 2) == pub).sum())
    print(f"   {d:18s} from unrounded generated values: {un} of {N};  from the printed (rounded) columns: {ro} of {N}")

# ---------------------------------------------------------------------------------------------
print("8. Thresholds of the 0/1 and category columns: each is fixed by the stream only up to an interval")
rs = np.random.RandomState(replay.SEED)
for _ in range(5):                      # five normal columns (consumption does not depend on mean/SD)
    rs.normal(0, 1, NR), rs.normal(0, 1, N - NR)
ok = 0
tot_n = 0
for k, (p1, p0) in replay.BINARY.items():
    y_ = fcol(k)
    u = rs.random_sample(N)
    for sel, p, lab in ((REL, p1, "relapse"), (~REL, p0, "non-relapse")):
        # numpy's binomial(1, p) is 1 when u <= p (p > 0.5) or when u > 1 - p (p <= 0.5)
        one, zero = u[sel][y_[sel] == 1], u[sel][y_[sel] == 0]
        if p > 0.5:
            lo, hi = one.max(), zero.min()
            inside = lo <= p < hi
        else:
            lo, hi = zero.max(), one.min()
            inside = lo <= 1 - p < hi
        ok += bool(inside)
        tot_n += 1
        a, b = (lo, hi) if p > 0.5 else (1 - hi, 1 - lo)
        print(f"   {k:22s} {lab:12s} Table 1 proportion {p:.4f}: stream allows ({a:.4f}, {b:.4f}) -> "
              f"{'inside' if inside else 'OUTSIDE'}")
rs.normal(0, 1, NR), rs.normal(0, 1, N - NR)     # chemo_cycles
u = rs.random_sample(N)
for sel, key, lab in ((REL, "rel", "relapse"), (~REL, "non", "non-relapse")):
    p1, p2 = replay.PATHOLOGY[key]
    pa = path[sel]
    d_hi = u[sel][pa == "DLBCL"].max(); t_lo = u[sel][pa == "T-cell"].min()
    t_hi = u[sel][pa == "T-cell"].max(); o_lo = u[sel][pa == "Other"].min()
    inside = (d_hi <= p1 < t_lo) and (t_hi <= p1 + p2 < o_lo)
    ok += bool(inside)
    tot_n += 1
    print(f"   pathology_type         {lab:12s} cumulative cut-points {p1:.4f}, {p1 + p2:.4f}: stream allows "
          f"({d_hi:.4f}, {t_lo:.4f}) and ({t_hi:.4f}, {o_lo:.4f}) -> {'inside' if inside else 'OUTSIDE'}")
print(f"   {ok} of {tot_n} group thresholds (one per 0/1 column and group, two cut-points per pathology group) "
      f"taken from the Table 1 percentages lie inside the interval the stream allows")

# ---------------------------------------------------------------------------------------------
print("9. The same stream seen as raw uniform draws (RandomState(2025).random_sample): where the blocks sit")
u_all = np.random.RandomState(replay.SEED).random_sample(7000)
(a1, b1), (a0, b0) = replay.TIME
tt = fcol("time_to_event_months")
n_t = int((np.abs(np.round(a1 + b1 * u_all[6716:6716 + NR], 2) - tt[:NR]) < 1e-9).sum()
          + (np.abs(np.round(a0 + b0 * u_all[6716 + NR:6716 + N], 2) - tt[NR:]) < 1e-9).sum())
print(f"   time_to_event_months = 3 + 21u (rows 1-78) then 24 + 12u (rows 79-260) at draws 6716-6975: {n_t} of {N}")
for k, start in (("sex_male", 1654), ("stage_III_IV", 1914), ("high_IPI_3_5", 2174), ("B_symptoms", 2434),
                 ("RCHOP_based_regimen", 2694), ("autologous_transplant", 2954)):
    y_ = fcol(k)
    p1, p0 = replay.BINARY[k]
    w = u_all[start:start + N]
    g = np.concatenate([(w[:NR] <= p1) if p1 > 0.5 else (w[:NR] > 1 - p1),
                        (w[NR:] <= p0) if p0 > 0.5 else (w[NR:] > 1 - p0)]).astype(float)
    print(f"   {k:22s} 0/1 values = comparison of draws {start}-{start + N - 1} with the Table 1 proportion: "
          f"{int((g == y_).sum())} of {N}")
