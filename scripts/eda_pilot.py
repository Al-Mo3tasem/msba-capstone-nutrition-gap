"""Exploratory data analysis of the anonymized corporate-wellness pilot.

Reads Data/Anonymized_Pilot_Data.xlsx, prints all headline statistics used in
the capstone report, and saves report-quality figures to figures/.

Sections
  1. Load & prepare
  2. Cohort description / missingness
  3. Body composition: weight, body fat, visceral fat, InBody score
  4. Blood panel: improved/worsened counts, means
  5. Engagement vs outcomes: composite body-improvement score, correlations
  6. Segmentation: engagement quartiles (dose-response)
  7. Honesty checks: regression to the mean
  8. Figures
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(r"E:\QUANTIC\Capstone Project")
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

# ---------------------------------------------------------------- 1. load
df = pd.read_excel(ROOT / "Data" / "Anonymized_Pilot_Data.xlsx",
                   sheet_name="All Tests Before-After", header=1)
df = df[df["Participant ID"].notna()].copy()

num_cols = [c for c in df.columns
            if c not in ("Participant ID", "Gender") and "Date" not in c]
for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

print(f"participants in sheet: {len(df)}")

def delta(metric):
    return df[f"{metric} (after)"] - df[f"{metric} (before)"]

# ------------------------------------------------- 2. cohort / missingness
has_inbody = df["Weight (kg) (before)"].notna() & df["Weight (kg) (after)"].notna()
has_blood = df["Glucose (before)"].notna() & df["Glucose (after)"].notna()
print(f"with InBody before+after: {has_inbody.sum()}")
print(f"with blood before+after : {has_blood.sum()}")
print(f"with wearable data      : {df['Avg Steps'].notna().sum()}")

# ------------------------------------------------- 3. body composition
ib = df[has_inbody].copy()
ib["d_weight"] = ib["Weight (kg) (after)"] - ib["Weight (kg) (before)"]
ib["d_pbf"] = ib["PBF % (after)"] - ib["PBF % (before)"]
ib["d_vfl"] = ib["VFL (after)"] - ib["VFL (before)"]
ib["d_score"] = ib["InBody Score (after)"] - ib["InBody Score (before)"]
ib["d_smm"] = ib["SMM (kg) (after)"] - ib["SMM (kg) (before)"]

lost = ib[ib["d_weight"] < 0]
print("\n== BODY COMPOSITION ==")
print(f"lost weight: {len(lost)}/{len(ib)} ({len(lost)/len(ib):.0%}) | "
      f"avg loss among losers: {lost['d_weight'].mean():.2f} kg "
      f"(median {lost['d_weight'].median():.2f})")
print(f"PBF fell: {(ib['d_pbf']<0).sum()}/{len(ib)} | avg change among reducers: "
      f"{ib.loc[ib['d_pbf']<0,'d_pbf'].mean():.2f} pp")
print(f"VFL fell: {(ib['d_vfl']<0).sum()}/{len(ib)} | avg: "
      f"{ib.loc[ib['d_vfl']<0,'d_vfl'].mean():.2f} | best: {ib['d_vfl'].min():.0f}")
exit_danger = ((ib["VFL (before)"] >= 13) & (ib["VFL (after)"] < 13)).sum()
print(f"left visceral danger zone (>=13 -> <13): {exit_danger}")
print(f"InBody score improved: {(ib['d_score']>0).sum()}/{len(ib)} | "
      f"avg gain among improvers: {ib.loc[ib['d_score']>0,'d_score'].mean():.2f}")
print(f"SMM (muscle) mean change: {ib['d_smm'].mean():+.2f} kg (preservation check)")
print(f"weight change t-test vs 0: t={stats.ttest_1samp(ib['d_weight'],0).statistic:.2f}, "
      f"p={stats.ttest_1samp(ib['d_weight'],0).pvalue:.4f}")

# ------------------------------------------------- 4. blood panel
print("\n== BLOOD PANEL (n with before+after per marker) ==")
markers = {
    "Glucose": "lower", "HbA1c": "lower", "Total Chol": "lower",
    "HDL": "higher", "LDL": "lower", "Triglycerides": "lower", "ALT": "lower",
}
blood_rows = []
for m, good in markers.items():
    b, a = df[f"{m} (before)"], df[f"{m} (after)"]
    ok = b.notna() & a.notna()
    d = (a - b)[ok]
    imp = (d < 0).sum() if good == "lower" else (d > 0).sum()
    wor = (d > 0).sum() if good == "lower" else (d < 0).sum()
    same = (d == 0).sum()
    blood_rows.append((m, ok.sum(), b[ok].mean(), a[ok].mean(), imp, wor, same))
    print(f"{m:14s} n={ok.sum():2d}  {b[ok].mean():6.1f} -> {a[ok].mean():6.1f}  "
          f"improved {imp:2d} | worsened {wor:2d} | same {same}")
blood = pd.DataFrame(blood_rows, columns=["marker", "n", "mean_before",
                                          "mean_after", "improved", "worsened", "same"])

# ------------------------------------- 5. engagement vs outcomes (composite)
# Composite body-improvement score: mean of z-scores of the four desirable
# changes (weight loss, body-fat reduction, visceral-fat reduction, InBody
# score gain). Sign-flipped so higher = better.
def z(s):
    return (s - s.mean()) / s.std(ddof=0)

ib["improve"] = np.nanmean(
    np.column_stack([z(-ib["d_weight"]), z(-ib["d_pbf"]),
                     z(-ib["d_vfl"]), z(ib["d_score"])]), axis=1)

beh_cols = {
    "Avg Steps": "Steps", "Avg Daily Points": "Daily points",
    "Exercise Days": "Exercise days", "Avg Exercise Pts": "Exercise points",
    "Avg Sleep Pts": "Sleep points", "Avg Calories": "Calories burned",
    "Avg Deep Sleep (min)": "Deep sleep", "Avg Exercise (min)": "Exercise minutes",
}
print("\n== ENGAGEMENT vs BODY IMPROVEMENT (Pearson r / Spearman rho) ==")
corr_rows = []
for col, label in beh_cols.items():
    ok = ib[col].notna() & ib["improve"].notna()
    r, pr = stats.pearsonr(ib.loc[ok, col], ib.loc[ok, "improve"])
    rho, ps = stats.spearmanr(ib.loc[ok, col], ib.loc[ok, "improve"])
    corr_rows.append((label, r, rho, ok.sum()))
    print(f"{label:18s} r={r:+.2f} (p={pr:.3f})  rho={rho:+.2f}  n={ok.sum()}")
corr = pd.DataFrame(corr_rows, columns=["behavior", "r", "rho", "n"]) \
         .sort_values("r", ascending=False)

# blood improvement vs engagement (expected weak)
ok = has_blood & df["Avg Steps"].notna()
d_tg = delta("Triglycerides")
d_hba = delta("HbA1c")
blood_imp = np.nanmean(np.column_stack([z(-d_tg[ok]), z(-d_hba[ok]),
                                        z(-delta("Glucose")[ok]),
                                        z(delta("HDL")[ok])]), axis=1)
r_blood, p_blood = stats.pearsonr(df.loc[ok, "Avg Steps"], blood_imp)
print(f"\nSteps vs BLOOD improvement composite: r={r_blood:+.2f} (p={p_blood:.3f}) "
      f"n={ok.sum()}  <- the nutrition gap in one number")

# ------------------------------------------------- 6. engagement quartiles
eng = ib[ib["Avg Daily Points"].notna()].copy()
q = eng["Avg Daily Points"].quantile([0.25, 0.75])
eng["segment"] = np.where(eng["Avg Daily Points"] >= q[0.75], "High (top 25%)",
                  np.where(eng["Avg Daily Points"] <= q[0.25], "Low (bottom 25%)",
                           "Moderate (mid 50%)"))
seg = eng.groupby("segment").agg(
    n=("improve", "size"), points=("Avg Daily Points", "mean"),
    steps=("Avg Steps", "mean"), ex_days=("Exercise Days", "mean"),
    d_weight=("d_weight", "mean"), d_pbf=("d_pbf", "mean"), d_vfl=("d_vfl", "mean"),
).reindex(["High (top 25%)", "Moderate (mid 50%)", "Low (bottom 25%)"])
print("\n== ENGAGEMENT SEGMENTS (dose-response) ==")
print(seg.round(2).to_string())

# ------------------------------------------------- 7. regression to the mean
print("\n== REGRESSION-TO-THE-MEAN CHECK: corr(baseline, change) ==")
for m in ["Glucose", "Triglycerides", "LDL", "HbA1c"]:
    b = df[f"{m} (before)"]
    d = delta(m)
    ok = b.notna() & d.notna()
    r, _ = stats.pearsonr(b[ok], d[ok])
    print(f"{m:14s} r={r:+.2f}")

# ================================================================ FIGURES
plt.rcParams.update({
    "figure.dpi": 200, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlesize": 12, "axes.titleweight": "bold",
})
TEAL, CORAL, GREY, DARK = "#0e7c7b", "#e4572e", "#9aa5b1", "#17252a"

# Fig 1 - weight change distribution
fig, ax = plt.subplots(figsize=(7, 4))
w = ib.sort_values("d_weight")["d_weight"]
ax.bar(range(len(w)), w, color=[TEAL if v < 0 else CORAL for v in w])
ax.axhline(0, color=DARK, lw=0.8)
ax.set_title(f"Weight change — {len(lost)} of {len(ib)} participants lost weight\n"
             f"(average loss {lost['d_weight'].mean():.1f} kg)", loc="left")
ax.set_xlabel("Participants (sorted)"); ax.set_ylabel("Δ weight (kg)")
fig.tight_layout(); fig.savefig(FIG / "fig1_weight_change.png"); plt.close(fig)

# Fig 2 - visceral fat before/after slope chart
fig, ax = plt.subplots(figsize=(6, 5))
for _, row in ib.iterrows():
    col = TEAL if row["d_vfl"] < 0 else (GREY if row["d_vfl"] == 0 else CORAL)
    ax.plot([0, 1], [row["VFL (before)"], row["VFL (after)"]], color=col, alpha=0.6, lw=1.4)
ax.axhline(13, color=CORAL, ls="--", lw=1)
ax.text(1.02, 13, "high-risk\nthreshold (13)", color=CORAL, va="center", fontsize=8)
ax.set_xticks([0, 1], ["Before", "After"]); ax.set_xlim(-0.1, 1.35)
ax.set_ylabel("Visceral fat level")
ax.set_title(f"Visceral fat fell in {(ib['d_vfl']<0).sum()} of {len(ib)} — "
             f"{exit_danger} left the high-risk zone")
fig.tight_layout(); fig.savefig(FIG / "fig2_visceral_fat.png"); plt.close(fig)

# Fig 3 - dose-response by engagement segment
fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(3); wd = 0.27
ax.bar(x - wd, -seg["d_weight"], wd, label="Weight lost (kg)", color=TEAL)
ax.bar(x, -seg["d_pbf"], wd, label="Body fat reduced (pp)", color="#3aafa9")
ax.bar(x + wd, -seg["d_vfl"], wd, label="Visceral fat reduced (levels)", color=DARK)
ax.set_xticks(x, [f"{i}\n(n={int(n)})" for i, n in zip(seg.index, seg["n"])])
ax.set_title("Dose-response: more engagement, more body improvement")
ax.legend(frameon=False); ax.set_ylabel("Improvement")
fig.tight_layout(); fig.savefig(FIG / "fig3_dose_response.png"); plt.close(fig)

# Fig 4 - what predicts improvement (correlation bars)
fig, ax = plt.subplots(figsize=(7.5, 4))
cc = corr.sort_values("r")
ax.barh(cc["behavior"], cc["r"],
        color=[TEAL if v > 0.3 else GREY for v in cc["r"]])
ax.axvline(0, color=DARK, lw=0.8)
ax.set_title("Consistency beats duration —\nwhat predicts body improvement", loc="left")
ax.set_xlabel("Pearson r vs composite body-improvement score")
ax.set_xlim(cc["r"].min() - 0.12, cc["r"].max() + 0.1)
for y_, r_ in enumerate(cc["r"]):
    ax.text(r_ + (0.012 if r_ >= 0 else -0.012), y_, f"{r_:+.2f}",
            va="center", ha="left" if r_ >= 0 else "right", fontsize=8)
fig.tight_layout(); fig.savefig(FIG / "fig4_predictors.png"); plt.close(fig)

# Fig 5 - the nutrition gap: blood marker improved vs worsened
fig, ax = plt.subplots(figsize=(7, 4.2))
bb = blood.sort_values("improved")
y = np.arange(len(bb))
ax.barh(y + 0.2, bb["improved"], 0.38, color=TEAL, label="improved")
ax.barh(y - 0.2, bb["worsened"], 0.38, color=CORAL, label="worsened")
ax.set_yticks(y, bb["marker"])
ax.set_title("The nutrition gap — diet-driven blood markers did not follow")
ax.set_xlabel("Participants")
ax.legend(frameon=False, loc="center right")
fig.tight_layout(); fig.savefig(FIG / "fig5_nutrition_gap.png"); plt.close(fig)

# Fig 6 - steps vs body improvement scatter, blood overlay panel
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4), sharex=True)
ok = ib["Avg Steps"].notna()
axes[0].scatter(ib.loc[ok, "Avg Steps"], ib.loc[ok, "improve"], color=TEAL, s=36, alpha=0.8)
m_, b_ = np.polyfit(ib.loc[ok, "Avg Steps"], ib.loc[ok, "improve"], 1)
xs = np.linspace(ib.loc[ok, "Avg Steps"].min(), ib.loc[ok, "Avg Steps"].max(), 10)
axes[0].plot(xs, m_ * xs + b_, color=DARK, lw=1.2, ls="--")
r0, _ = stats.pearsonr(ib.loc[ok, "Avg Steps"], ib.loc[ok, "improve"])
axes[0].set_title(f"Body composition: r={r0:+.2f}")
axes[0].set_xlabel("Average daily steps"); axes[0].set_ylabel("Improvement (composite z)")
okb = has_blood & df["Avg Steps"].notna()
axes[1].scatter(df.loc[okb, "Avg Steps"], blood_imp, color=CORAL, s=36, alpha=0.8)
m2, b2 = np.polyfit(df.loc[okb, "Avg Steps"], blood_imp, 1)
axes[1].plot(xs, m2 * xs + b2, color=DARK, lw=1.2, ls="--")
axes[1].set_title(f"Blood chemistry: r={r_blood:+.2f}")
axes[1].set_xlabel("Average daily steps")
fig.suptitle("Activity reshaped the body — but not diet-driven blood markers",
             fontweight="bold")
fig.tight_layout(); fig.savefig(FIG / "fig6_body_vs_blood.png"); plt.close(fig)

print(f"\nsaved 6 figures to {FIG}")
