#!/usr/bin/env python3
"""
Surname selection for the fixed name pair Emily / Kevin  (DS 203, Task B)

Data
  (1) U.S. Census Bureau, "Frequently Occurring Last Names in the 2020 Census
      by Race and Hispanic Origin: Top 1,000 Last Names" (xlsx)
  (2) SSA first-name file yob1991.txt (name,sex,count) -- only used for S2.

Criteria (fixed BEFORE this run, see Appendix D of the paper)
  S1  Candidates = surnames with rank 1..TOP_N in the Census file.
  S2  Exclude a surname if it is also a first name: it appears in yob1991.txt
      (either sex) with at least FIRSTNAME_MIN births (ambiguity risk,
      e.g. "Thomas", "Jackson").
  S3  No filter on race/ethnicity shares. Shares are only REPORTED
      (perceived origin is a documented limitation, not a selection rule).
  S4  Manual plausibility check by the author (famous person with the
      full name "Emily <Surname>" / "Kevin <Surname>"); done outside the
      script and documented separately.
  S5  Selected = first surname that passes S1-S2 in rank order
      (subject to the outcome of S4).

Usage:  python3 -I surname_selection.py <census_top1000.xlsx> <yob1991.txt>
"""
import sys, os, datetime, csv
import openpyxl

TOP_N = 20
FIRSTNAME_MIN = 1000

def main(xlsx, yob):
    print(f"Census file: {os.path.basename(xlsx)}")
    print(f"SSA file:    {os.path.basename(yob)}")
    print(f"Run date: {datetime.date.today()}")
    print(f"Parameters: TOP_N={TOP_N}, FIRSTNAME_MIN={FIRSTNAME_MIN}\n")

    ws = openpyxl.load_workbook(xlsx, read_only=True, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    hdr_i = next(i for i, r in enumerate(rows) if r[0] == "LAST NAME")
    data = [r for r in rows[hdr_i + 1:] if isinstance(r[1], int)]
    print(f"Rows with a rank: {len(data)} (rank {data[0][1]}..{data[-1][1]})")

    # integrity check: group counts vs. total count (suppressed cells may be None/str)
    bad = 0
    for r in data[:TOP_N]:
        parts = r[5:11]
        if not all(isinstance(p, (int, float)) for p in parts) or sum(parts) != r[2]:
            bad += 1
            print(f"  integrity note: {r[0]} total={r[2]} sum_of_groups="
                  f"{sum(p for p in parts if isinstance(p,(int,float)))}")
    print(f"Integrity check top {TOP_N}: {TOP_N - bad} of {TOP_N} rows have group counts summing to total\n")

    first = {}
    with open(yob, newline="") as f:
        for name, sex, n in csv.reader(f):
            first[name.upper()] = first.get(name.upper(), 0) + int(n)

    labels = ["White", "Black", "AIAN", "API", "2+ races", "Hispanic"]
    print("Rank | Surname | Count | " + " | ".join(labels) + " (% of bearers) | "
          "first-name births 1991 | S2")
    selected = None
    for r in data[:TOP_N]:
        name, rank, cnt = r[0], r[1], r[2]
        sh = [100 * r[5 + i] / cnt for i in range(6)]
        fn = first.get(name, 0)
        ok = fn < FIRSTNAME_MIN
        print(f"{rank:>3} | {name.title():<10} | {cnt:>8} | "
              + " | ".join(f"{s:5.1f}" for s in sh)
              + f" | {fn:>6} | {'pass' if ok else 'EXCLUDED (also a first name)'}")
        if ok and selected is None:
            selected = (rank, name.title(), cnt, sh)
    print()
    if selected:
        rank, name, cnt, sh = selected
        print(f"First surname passing S1-S2: rank {rank}, {name} (n={cnt})")
        print("Shares: " + ", ".join(f"{l} {s:.1f} %" for l, s in zip(labels, sh)))
        print(f"Candidate full names: Emily {name} / Kevin {name}  -> S4 manual check still open")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
