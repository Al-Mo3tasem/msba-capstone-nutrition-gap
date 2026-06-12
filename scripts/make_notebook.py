"""Convert eda_pilot.py into an executed Jupyter notebook for the appendix.

Splits the script at its section-divider comments into notebook cells, adds a
markdown header, runs the notebook, and saves it with outputs to
Notebook_Pilot_EDA.ipynb in the project root.
"""
import re
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(r"E:\QUANTIC\Capstone Project")
src = (ROOT / "scripts" / "eda_pilot.py").read_text(encoding="utf-8")

# strip module docstring -> becomes the markdown intro
m = re.match(r'"""(.*?)"""\n', src, re.S)
intro = m.group(1).strip()
body = src[m.end():]

# split at section-divider comments (# ---- ... or # ====...)
parts = re.split(r"\n(?=# -{4,}|# ={4,})", body)

nb = nbf.v4.new_notebook()
nb.cells.append(nbf.v4.new_markdown_cell(
    "# Corporate Wellness Pilot — Exploratory Data Analysis\n\n"
    "Anonymized pilot data (participants P01–P41, client referred to as "
    "'Client A'). This notebook reproduces every statistic and figure used "
    "in the capstone report.\n\n```\n" + intro + "\n```"))
for part in parts:
    part = part.strip()
    if part:
        nb.cells.append(nbf.v4.new_code_cell(part))

client = NotebookClient(nb, timeout=300, kernel_name="python3",
                        resources={"metadata": {"path": str(ROOT)}})
client.execute()

out = ROOT / "Notebook_Pilot_EDA.ipynb"
nbf.write(nb, out)
print("wrote", out, "cells:", len(nb.cells))
