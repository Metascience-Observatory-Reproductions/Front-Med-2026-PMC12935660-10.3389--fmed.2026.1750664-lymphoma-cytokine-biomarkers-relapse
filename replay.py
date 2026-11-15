"""Regenerate the per-patient spreadsheet published with
"Dynamic changes in serum IL-6, TNF-alpha, and beta2-microglobulin as early predictors of
post-treatment relapse in lymphoma: a prospective cohort study" (Front. Med. 2026,
10.3389/fmed.2026.1750664, supplementary Table_2.XLSX) from NumPy's legacy seeded generator.

One program, one seed (2025), drawn in this order, relapse rows (78) before non-relapse rows
(182) within every column:

    np.random.seed(2025)
    normal  : age, BMI, LDH, baseline beta2-MG, lymphocytes          (group mean, SD)
    binomial: sex, stage III-IV, high IPI, B symptoms, R-CHOP, transplant   (group proportion)
    normal  : chemotherapy cycles
    choice  : pathology type (DLBCL / T-cell / Other)
    normal  : IL-6 T1-T3, TNF-alpha T1-T3, beta2-MG T1-T3
    uniform : time to event  (3 + 21 u for relapse rows, 24 + 12 u for non-relapse rows)

Delta columns are differences of the UNROUNDED generated values, rounded to 2 decimals.
Every printed value equals round(generated, 2).  Only NumPy is needed.

Writes compare.csv (published, generated, diff for every value) and exits non-zero unless
every published cell is reproduced.
"""
import csv
import glob
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 2025
N_REL, N_NON = 78, 182          # relapse group first, then non-relapse group

# (mean, SD) for the relapse group and the non-relapse group.  These are the numbers printed in
# the paper's Table 1 (first six) and Table 2 (the nine biomarker columns).
NORMAL = {
    "age_years":            ((53.20, 12.10), (56.80, 11.50)),
    "BMI":                  ((23.80, 3.20), (24.10, 3.00)),
    "LDH_U_L":              ((310.50, 95.30), (250.40, 80.20)),
    "baseline_B2MG_mg_L":   ((3.90, 1.20), (3.10, 1.00)),
    "lymphocyte_1e9_L":     ((1.25, 0.45), (1.50, 0.50)),
    "chemo_cycles":         ((6.20, 1.00), (6.40, 0.80)),
    "IL6_T1_pg_mL":         ((12.73, 4.18), (9.47, 3.31)),
    "IL6_T2_pg_mL":         ((15.84, 4.96), (10.36, 3.44)),
    "IL6_T3_pg_mL":         ((18.59, 5.47), (11.12, 3.87)),
    "TNFa_T1_pg_mL":        ((19.63, 6.33), (15.27, 5.14)),
    "TNFa_T2_pg_mL":        ((23.92, 7.18), (16.51, 5.48)),
    "TNFa_T3_pg_mL":        ((27.84, 7.82), (17.46, 6.12)),
    "B2MG_T1_mg_L":         ((3.87, 1.17), (3.12, 0.97)),
    "B2MG_T2_mg_L":         ((4.54, 1.28), (3.27, 1.05)),
    "B2MG_T3_mg_L":         ((5.16, 1.41), (3.34, 1.08)),
}
# proportion of 1s (relapse group, non-relapse group): Table 1 percentages / 100
BINARY = {
    "sex_male":              (0.6410, 0.5495),
    "stage_III_IV":          (0.7692, 0.4945),
    "high_IPI_3_5":          (0.5769, 0.3297),
    "B_symptoms":            (0.5128, 0.2747),
    "RCHOP_based_regimen":   (0.7692, 0.8516),
    "autologous_transplant": (0.2564, 0.3297),
}
# pathology: P(DLBCL), P(T-cell), remainder = Other   (Table 1: DLBCL 64.10 / 54.95 %, T-cell 19.23 %)
PATHOLOGY = {"labels": ("DLBCL", "T-cell", "Other"),
             "rel": (0.6410, 0.1923), "non": (0.5495, 0.1923)}
TIME = ((3.0, 21.0), (24.0, 12.0))     # (a, b) in a + b*u: relapse rows, non-relapse rows
DELTAS = {"delta_IL6_T2_T1": ("IL6_T2_pg_mL", "IL6_T1_pg_mL"),
          "delta_B2MG_T2_T1": ("B2MG_T2_mg_L", "B2MG_T1_mg_L")}

# columns in the order of the spreadsheet, with their kind
ORDER = ["time_to_event_months", "age_years", "sex_male", "BMI", "pathology_type", "stage_III_IV",
         "high_IPI_3_5", "B_symptoms", "LDH_U_L", "baseline_B2MG_mg_L", "lymphocyte_1e9_L",
         "RCHOP_based_regimen", "chemo_cycles", "autologous_transplant", "IL6_T1_pg_mL",
         "IL6_T2_pg_mL", "IL6_T3_pg_mL", "TNFa_T1_pg_mL", "TNFa_T2_pg_mL", "TNFa_T3_pg_mL",
         "B2MG_T1_mg_L", "B2MG_T2_mg_L", "B2MG_T3_mg_L", "delta_IL6_T2_T1", "delta_B2MG_T2_T1"]


def generate(seed=SEED):
    """Return {column: array of 260 exact generated values} drawn in the order described above."""
    rs = np.random.RandomState(seed)
    out = {}

    def normal(par):
        (m1, s1), (m0, s0) = par
        return np.concatenate([rs.normal(m1, s1, N_REL), rs.normal(m0, s0, N_NON)])

    def binom(par):
        p1, p0 = par
        return np.concatenate([rs.binomial(1, p1, N_REL), rs.binomial(1, p0, N_NON)])

    for k in ("age_years", "BMI", "LDH_U_L", "baseline_B2MG_mg_L", "lymphocyte_1e9_L"):
        out[k] = normal(NORMAL[k])
    for k in BINARY:
        out[k] = binom(BINARY[k])
    out["chemo_cycles"] = normal(NORMAL["chemo_cycles"])
    labels = np.array(PATHOLOGY["labels"], dtype=object)
    parts = []
    for n, key in ((N_REL, "rel"), (N_NON, "non")):
        p1, p2 = PATHOLOGY[key]
        parts.append(labels[rs.choice(3, n, p=[p1, p2, 1.0 - p1 - p2])])
    out["pathology_type"] = np.concatenate(parts)
    for k in ("IL6_T1_pg_mL", "IL6_T2_pg_mL", "IL6_T3_pg_mL", "TNFa_T1_pg_mL", "TNFa_T2_pg_mL",
              "TNFa_T3_pg_mL", "B2MG_T1_mg_L", "B2MG_T2_mg_L", "B2MG_T3_mg_L"):
        out[k] = normal(NORMAL[k])
    (a1, b1), (a0, b0) = TIME
    out["time_to_event_months"] = np.concatenate([a1 + b1 * rs.random_sample(N_REL),
                                                  a0 + b0 * rs.random_sample(N_NON)])
    for d, (x, y) in DELTAS.items():
        out[d] = out[x] - out[y]
    return out


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    csv_path = [p for p in sorted(glob.glob(str(HERE / "*.csv"))) if not p.endswith("compare.csv")][0]
    with open(csv_path, newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == N_REL + N_NON
    gen = generate()
    cmp_rows = [{"id": r["id"], "relapse": r["relapse"]} for r in rows]
    n_ok = n_all = 0
    bad = []
    for col in ORDER:
        ok = 0
        for i, r in enumerate(rows):
            g = gen[col][i]
            raw = r[col]
            if col == "pathology_type":
                same = raw == g
                cmp_rows[i].update({f"{col}_published": raw, f"{col}_generated": g, f"{col}_diff": ""})
            elif col in BINARY:
                p, gv = int(raw), int(g)
                same = p == gv
                cmp_rows[i].update({f"{col}_published": p, f"{col}_generated": gv,
                                    f"{col}_diff": fmt_diff(p - gv)})
            else:
                p, gv = float(raw), float(g)
                same = abs(round(gv, 2) - p) < 1e-9       # printed value = generated, rounded to 2 dp
                cmp_rows[i].update({f"{col}_published": raw, f"{col}_generated": repr(gv),
                                    f"{col}_diff": fmt_diff(p - gv)})
            ok += bool(same)
            if not same:
                bad.append((i + 1, col, raw, g))
        n_ok += ok
        n_all += len(rows)
        print(f"{col:24s} {ok:3d} of {len(rows)} reproduced")
    fields = ["id", "relapse"] + [f"{c}_{s}" for c in ORDER for s in ("published", "generated", "diff")]
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(cmp_rows)
    for b in bad[:10]:
        print("MISMATCH row %d %s published %s generated %r" % b)
    print(f"\n{n_ok} of {n_all} published cells reproduced "
          f"({len(ORDER)} columns x {len(rows)} rows, seed {SEED}).")
    return 0 if n_ok == n_all else 1


if __name__ == "__main__":
    sys.exit(main())
