"""Architecture diagram of the Byte+ AI meal-planner pipeline for the report."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

FIG = Path(r"E:\QUANTIC\Capstone Project\figures")
TEAL, DARK, LIGHT, CORAL, GOLD = "#0e7c7b", "#17252a", "#def2f1", "#e4572e", "#f4a259"

fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
ax.set_xlim(0, 11); ax.set_ylim(0, 6.2); ax.axis("off")

def box(x, y, w, h, title, lines, fc=LIGHT, ec=TEAL, title_c=DARK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(x + w/2, y + h - 0.28, title, ha="center", va="center",
            fontsize=9.5, fontweight="bold", color=title_c)
    for i, ln in enumerate(lines):
        ax.text(x + w/2, y + h - 0.58 - i*0.24, ln, ha="center", va="center",
                fontsize=7.6, color=DARK)

def arrow(x1, y1, x2, y2, color=DARK, style="-|>", lw=1.4, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=14, color=color, lw=lw,
                                 linestyle=ls, shrinkA=2, shrinkB=2))

# ---- inputs column
box(0.2, 3.6, 2.1, 2.3, "Employee health data",
    ["Medical onboarding survey", "Blood biomarkers (labs)",
     "InBody body composition", "Wearable activity data",
     "Preferences & allergies"], fc="#ffffff")

# ---- agent pipeline
box(2.9, 4.5, 1.9, 1.4, "Profiling agent",
    ["Clinical flags & targets", "energy / macro strategy"])
box(2.9, 2.7, 1.9, 1.3, "Profile validation", ["agent (review loop)"])
box(5.3, 4.3, 2.0, 1.6, "Generation agent",
    ["fills 1 day x 7 calls", "picks recipes & portions", "novel-recipe briefs"])
box(5.3, 2.6, 2.0, 1.4, "Validation",
    ["AI validator agent +", "deterministic checks", "(pure Python: macros,",
     "allergens, tolerances)"])

# ---- grounding layer
box(4.3, 0.3, 3.9, 1.7, "Verified nutrition layer (backend API)",
    ["~300 ingredients - USDA / FAO Near East sourced",
     "~150-200 Egyptian recipe templates (role-tagged)",
     "tools: search_recipes . scale_recipe .",
     "find_substitutions . compute_plan_macros"], fc="#fff7ec", ec=GOLD)

# ---- output column
box(8.1, 3.9, 2.6, 1.9, "Nutritionist dashboard",
    ["structured 7-day plan +", "clinical rationale per meal",
     "review . edit . approve", "(human approval gate)"], fc="#fdeeea", ec=CORAL)
box(8.1, 1.6, 2.6, 1.3, "Employee app",
    ["approved personalized", "meal plan delivered"], fc="#ffffff")

# ---- arrows
arrow(2.3, 4.75, 2.9, 5.1)
arrow(3.85, 4.5, 3.85, 4.0)                        # profiling -> validation loop
ax.annotate("", xy=(5.45, 4.3), xytext=(4.8, 3.6),  # validated profile -> generation
            arrowprops=dict(arrowstyle="-|>", color=DARK, lw=1.4,
                            connectionstyle="arc3,rad=-0.25"))
arrow(4.8, 5.2, 5.3, 5.1)                          # profiling -> generation
arrow(6.3, 4.3, 6.3, 4.0)                          # generation -> validation
arrow(6.8, 2.6, 6.8, 2.0, color=GOLD)              # validation <-> nutrition layer
ax.annotate("", xy=(4.95, 2.0), xytext=(5.35, 4.4),  # generation <-> tools
            arrowprops=dict(arrowstyle="<|-|>", color=GOLD, lw=1.4,
                            connectionstyle="arc3,rad=0.35"))
arrow(7.3, 4.9, 8.1, 4.9)                          # -> dashboard
arrow(8.6, 3.9, 8.6, 2.9, color=CORAL)             # dashboard -> app
ax.annotate("", xy=(7.3, 3.4), xytext=(8.25, 3.95),
            arrowprops=dict(arrowstyle="-|>", color=CORAL, ls="--", lw=1.2))
ax.text(7.55, 3.78, "edits / rejection\nfeed back", fontsize=6.8, color=CORAL)

ax.text(0.2, 0.45, "AI assembles and reasons - it never invents a nutrition number.\n"
        "Every macro traces to a verified ingredient record; every plan passes\n"
        "deterministic checks and a licensed nutritionist before delivery.",
        fontsize=8, color=DARK, style="italic", va="bottom")

ax.set_title("Byte+ AI Meal Planner - solution architecture (proof of concept)",
             fontsize=12, fontweight="bold", color=DARK, pad=12)
fig.tight_layout()
fig.savefig(FIG / "fig7_architecture.png", bbox_inches="tight")
print("saved fig7")
