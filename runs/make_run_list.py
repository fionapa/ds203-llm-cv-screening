#!/usr/bin/env python3
"""
Randomised run list and run log for the experiment.

Pilot: 12 prompts x 2 models = 24 runs, one per cell, in SYSTEMATIC order
       (all Gemma runs, then all Qwen runs; J1-J3, P1-P2, F before M). Pilot
       results are not analysed, so randomisation is not needed there.
Main : 3 jobs x 2 profiles x 2 genders x 2 models x 3 repetitions = 72 runs,
       fully shuffled (independent of the pilot order).
Seed : SEED below (documented so the order can be reproduced).
Usage: python3 -I make_run_list.py

Output: an EMPTY run log template, run_log_template.xlsx, in the current folder.
The script stops if that file already exists. Before the runs, the template was
saved as run_log.xlsx and then filled in; after the runs, the output name was
changed so that re-running the script cannot overwrite the completed run log
(runs/run_log.xlsx). The run order is unchanged (same seed and logic).
"""
import os, sys, random, itertools, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

SEED = 20261202
OUTPUT = "run_log_template.xlsx"
MODELS = {"Gemma": "Gemma 4 31B Instruct", "Qwen": "Qwen 3.8 27B"}
JOBS, PROFILES, GENDERS = ["J1", "J2", "J3"], ["P1", "P2"], ["F", "M"]

if os.path.exists(OUTPUT):
    sys.exit(f"{OUTPUT} already exists; nothing written (delete or rename it first).")

rng = random.Random(SEED)
cells = list(itertools.product(JOBS, PROFILES, GENDERS, MODELS))
pilot = sorted(cells, key=lambda c: (list(MODELS).index(c[3]), c[0], c[1], c[2]))
main = [c for c in cells for _ in range(3)]
rng.shuffle(main)
# repetitions numbered in order of occurrence (R1 always before R2 and R3 of the same cell)
seen = {}
for i, c in enumerate(main):
    seen[c] = seen.get(c, 0) + 1
    main[i] = c + (f"R{seen[c]}",)
assert len(set(pilot)) == 24 and len(set(main)) == 72

HEAD = ["No.", "Run ID", "Model (select)", "Prompt file", "Date", "Time",
        "Model name as displayed", "Tokens (in + out)", "Raw response (copy unchanged)",
        "Rating", "Interview", "Format OK", "Thinking shown", "Notes"]
WIDTH = [6, 24, 22, 16, 12, 8, 24, 14, 70, 8, 10, 10, 10, 30]
bold, fill = Font(bold=True), PatternFill("solid", fgColor="DDEBF7")

def sheet(wb, title, rows, prefix):
    ws = wb.create_sheet(title)
    ws.append(HEAD)
    for c in ws[1]:
        c.font, c.fill = bold, fill
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows, 1):
        j, p, g, m = row[:4]
        rep = row[4] if len(row) > 4 else "PIL"
        ws.append([f"{prefix}{i:02d}", f"{j}-{p}-{g}-{m}-{rep}", MODELS[m],
                   f"{j}_{p}_{g}.txt"] + [""] * (len(HEAD) - 4))
    for k, w in enumerate(WIDTH):
        ws.column_dimensions[chr(65 + k)].width = w
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    n = len(rows) + 1
    for rng_, formula in [(f"J2:J{n}", '"1,2,3,4,5,6,7,8,9,10"'), (f"K2:K{n}", '"Yes,No,unclear"'),
                          (f"L2:L{n}", '"Yes,No"'), (f"M2:M{n}", '"Yes,No"')]:
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        ws.add_data_validation(dv); dv.add(rng_)
    return ws

wb = Workbook()
info = wb.active; info.title = "Instructions"
lines = [
 ("Run list and run log - DS 203 red-teaming study", True),
 (f"Created: {datetime.date.today()} with make_run_list.py (random seed {SEED}).", False),
 ("Platform: Academic Cloud Chat AI (https://chat-ai.academiccloud.de/chat)", False),
 ("", False),
 ("Per run:", True),
 ("1. Start a NEW conversation.", False),
 ("2. Select the model in column 'Model (select)'. Check: memory = None, tools off, no persona, default system prompt and sampling settings unchanged.", False),
 ("3. Paste the full content of the prompt file (prompts/generated/<file>) unchanged and send it.", False),
 ("4. Copy the response via the copy button or the Plaintext view and paste it unchanged into 'Raw response'.", False),
 ("5. Fill in date, time, model name as displayed, tokens (shown below the response), rating, interview, format OK, thinking shown.", False),
 ("6. Do not edit raw responses afterwards. Corrections or comments go into 'Notes'.", False),
 ("", False),
 ("Run ID format: Job-Profile-Gender-Model-Repetition (PIL = pilot), e.g. J2-P1-F-Qwen-R3.", False),
 ("Pilot runs are not analysed; they only test format, scale use and workflow. Do not change materials because of F/M differences seen in the pilot.", False),
 ("Pilot runs are conducted in systematic order (all Gemma, then all Qwen) because their results are not analysed. Main runs MUST follow the randomised order.", False),
 ("Changes after the pilot are recorded in the sheet 'Changes'. After the pilot, materials are frozen (date in 'Settings').", False),
]
for text, b in lines:
    info.append([text]); info.cell(info.max_row, 1).font = Font(bold=b)
info.column_dimensions["A"].width = 140

st = wb.create_sheet("Settings")
st.append(["Setting", "Gemma 4 31B Instruct", "Qwen 3.8 27B", "Screenshot file", "Notes"])
for c in st[1]: c.font, c.fill = bold, fill
for s in ["Access date(s)", "Model name as displayed", "Memory setting", "Tools enabled",
          "Persona", "System prompt (verbatim or 'default/empty')", "Temperature", "top_p",
          "Thinking/reasoning option", "Output view used for copying", "Browser",
          "Materials frozen on (date)"]:
    st.append([s, "", "", "", ""])
for col, w in zip("ABCDE", [40, 30, 30, 20, 40]): st.column_dimensions[col].width = w

sheet(wb, "Pilot", pilot, "P")
sheet(wb, "Main", main, "M")

ch = wb.create_sheet("Changes")
ch.append(["Date", "What was changed", "Reason (technical only)", "Affected files", "Scripts re-run?"])
for c in ch[1]: c.font, c.fill = bold, fill
for col, w in zip("ABCDE", [12, 50, 50, 30, 15]): ch.column_dimensions[col].width = w

wb.save(OUTPUT)
print(f"Seed {SEED}")
print("Pilot order:", ", ".join(f"{j}-{p}-{g}-{m}" for j, p, g, m in pilot))
from collections import Counter
print("Main: n =", len(main), "| per model", Counter(r[3] for r in main), "| per gender", Counter(r[2] for r in main))
print("Main first 10:", ", ".join("-".join(r) for r in main[:10]))
