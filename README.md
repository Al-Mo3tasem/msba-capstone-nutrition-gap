# MSBA Capstone — Code Appendix

Code appendix for my Quantic MSBA capstone project: exploratory analysis of an
anonymized corporate wellness pilot, supporting the design of an AI-powered
personalized meal planner for Byte+ (a B2B corporate wellness platform).

This repository accompanies the written capstone report and exists so
reviewers can verify the analysis. Findings, business context, and the
financial model are presented in the report itself.

## Contents

| Path | What it is |
|---|---|
| `Notebook_Pilot_EDA.ipynb` | Executed analysis notebook — reproduces every statistic and figure used in the report |
| `scripts/anonymize_data.py` | De-identification script: strips names, phones, IDs; assigns stable pseudonyms; output verified by automated scan |
| `scripts/eda_pilot.py` | The same analysis as a plain script; saves all report figures |
| `scripts/draw_architecture.py` | Renders the proof-of-concept architecture diagram |
| `scripts/make_notebook.py` | Converts the analysis script into the executed notebook |
| `figures/` | All report figures (PNG) |

## Data availability

The underlying dataset is anonymized employee health data from a corporate
client pilot and is **not distributed** in this repository. It is available for
academic verification on request.
