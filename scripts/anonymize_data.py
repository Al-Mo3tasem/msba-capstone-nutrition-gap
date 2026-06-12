"""Anonymize the corporate-wellness pilot dataset for the MSBA Capstone.

Input : Data/Asfour_Data.xlsx  (CONFIDENTIAL - real names, phones, client name)
Output: Data/Anonymized_Pilot_Data.xlsx      (safe to use in report/appendix)
        Data/_CONFIDENTIAL_id_mapping.csv    (keep private, never submit)

Rules applied
- Every participant gets a stable pseudonym P01..Pnn keyed on the original
  company ID, so both sheets stay joinable.
- Client name is never written to the anonymized file; participant IDs lose
  the client prefix entirely.
- Dropped columns: Name, Phone, Byte ID (sheet 1); Name, Date of Birth,
  Mobile/Phone, Zip, Address, E-mail, Memo (sheet 2). Age is kept (already
  derived); gender, dates of tests, and all clinical/behavioral metrics kept.
"""
import csv
import re
from pathlib import Path

import openpyxl

DATA = Path(r"E:\QUANTIC\Capstone Project\Data")
SRC = DATA / "Asfour_Data.xlsx"
DST = DATA / "Anonymized_Pilot_Data.xlsx"
MAP = DATA / "_CONFIDENTIAL_id_mapping.csv"

wb = openpyxl.load_workbook(SRC)

s1 = wb["All Tests Before-After"]          # banner row 1, header row 2
s2 = wb["New InBody FULL (124 cols)"]      # header row 1

# ---- build stable mapping from every original company ID in both sheets ----
ids = []
for row in s1.iter_rows(min_row=3, min_col=1, max_col=1, values_only=True):
    if row[0]:
        ids.append(str(row[0]).strip())
for row in s2.iter_rows(min_row=2, min_col=2, max_col=2, values_only=True):
    if row[0]:
        ids.append(str(row[0]).strip())

def sort_key(cid):
    m = re.search(r"(\d+)$", cid)
    return int(m.group(1)) if m else 0

mapping = {}
names = {}
for cid in sorted(set(ids), key=sort_key):
    mapping[cid] = f"P{len(mapping) + 1:02d}"

# capture names for the confidential mapping before deleting them
for r in range(3, s1.max_row + 1):
    cid = s1.cell(r, 1).value
    if cid and str(cid).strip() in mapping:
        names.setdefault(str(cid).strip(), s1.cell(r, 3).value)
for r in range(2, s2.max_row + 1):
    cid = s2.cell(r, 2).value
    if cid and str(cid).strip() in mapping:
        names.setdefault(str(cid).strip(), s2.cell(r, 1).value)

# ---- sheet 1: replace Company ID, then drop Byte ID / Name / Phone (B:D) ----
for r in range(3, s1.max_row + 1):
    cid = s1.cell(r, 1).value
    if cid:
        s1.cell(r, 1).value = mapping[str(cid).strip()]
s1.cell(2, 1).value = "Participant ID"
s1.delete_cols(2, 3)  # Byte ID, Name, Phone

# ---- sheet 2: put pseudonym in ID col, drop identity columns -----------------
for r in range(2, s2.max_row + 1):
    cid = s2.cell(r, 2).value
    if cid:
        s2.cell(r, 2).value = mapping[str(cid).strip()]
s2.cell(1, 2).value = "Participant ID"
# delete rightmost-first so indices stay valid:
# 13 Memo, 11 E-mail, 10 Address, 9 Zip, 8 Phone, 7 Mobile, 4 DOB, 1 Name
for col in (13, 11, 10, 9, 8, 7, 4, 1):
    s2.delete_cols(col)

wb.save(DST)

with open(MAP, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["original_id", "name", "participant_id"])
    for cid, pid in mapping.items():
        w.writerow([cid, names.get(cid, ""), pid])

print(f"participants mapped: {len(mapping)}")
print(f"wrote {DST.name} and {MAP.name}")
