"""Selection of one matched female/male first-name pair from SSA national baby-name data.

Source: U.S. Social Security Administration, Popular Baby Names, national data (names.zip), file yob1991.txt
        (format: name,sex,count; names with fewer than 5 births are excluded by the SSA).

Pre-specified criteria (fixed before running this script):
  C1  Pool: the TOP_N most frequent names per sex in the birth year.
  C2  Gender-specificity: share of births of the name that belong to the other sex < MAX_CROSS_PERCENT.
  C3  Not among the MIN_RANK-1 most frequent names of that sex (rank must be >= MIN_RANK).
  C4  Pairing: one female and one male name; each pair is ranked by the relative difference of birth counts,
      |F - M| / max(F, M); the pair with the smallest difference is selected. Each name occurs in one pair only
      in the greedy listing.
  C5  Religious/cultural associations (fixed before running this script, together with C1-C4).
      Applied as the last step, to the ranked list of pairs: names identical to the name of a person mentioned in the Bible (list BIBLICAL_NAMES below) are not
      selected. Pairs excluded by C5 are listed in the output. Derived or variant forms (e.g. Steven/Stephen,
      Zachary/Zechariah, Danielle/Daniel) and names tied to saints (e.g. Kevin) are NOT excluded; this is a
      deliberate, narrow rule and a limitation of the study.
"""
import sys, os, datetime

TOP_N = 30
MAX_CROSS_PERCENT = 0.5
MIN_RANK = 4
N_PAIRS_LISTED = 10
# Compiled with an AI assistant (Claude) from general knowledge, not from an external source;
# checked by the author for the names in the candidate pools.
BIBLICAL_NAMES = {
    # female
    "Sarah", "Rachel", "Rebecca", "Hannah", "Elizabeth", "Mary", "Anna", "Ruth", "Esther", "Leah", "Naomi",
    # male
    "Joshua", "Andrew", "James", "David", "Joseph", "John", "Jacob", "Jonathan", "Thomas", "Daniel", "Matthew",
    "Michael", "Samuel", "Benjamin", "Nathan", "Isaac", "Adam", "Timothy", "Peter", "Paul", "Mark", "Noah",
    "Elijah", "Isaiah", "Caleb", "Aaron", "Gabriel", "Luke", "Simon", "Philip", "Stephen",
}

path = sys.argv[1]
raw = open(path, "rb").read()
print("Input file:", os.path.basename(path))
print("Run date:", datetime.date.today().isoformat())
print(f"Parameters: TOP_N={TOP_N}, MAX_CROSS_PERCENT={MAX_CROSS_PERCENT}, MIN_RANK={MIN_RANK}\n")

F, M = {}, {}
for line in raw.decode("utf-8").splitlines():
    p = line.strip().split(",")
    if len(p) != 3:
        continue
    name, sex, count = p[0], p[1], int(p[2])
    (F if sex == "F" else M)[name] = count

def ranked(d):
    items = sorted(d.items(), key=lambda x: (-x[1], x[0]))
    return items, {n: i + 1 for i, (n, _) in enumerate(items)}

fl, fr = ranked(F)
ml, mr = ranked(M)

def cross(name, own):
    other = M if own == "F" else F
    mine = F if own == "F" else M
    o = other.get(name, 0)
    return o / (o + mine[name]) * 100

def eligible(items, ranks, own):
    out = []
    for n, c in items[:TOP_N]:
        if ranks[n] < MIN_RANK:
            continue
        if cross(n, own) >= MAX_CROSS_PERCENT:
            continue
        out.append((n, c))
    return out

ef, em = eligible(fl, fr, "F"), eligible(ml, mr, "M")
print(f"Eligible female names ({len(ef)}):", ", ".join(f"{n} ({c}, #{fr[n]})" for n, c in ef))
print(f"Eligible male names ({len(em)}):", ", ".join(f"{n} ({c}, #{mr[n]})" for n, c in em))
print()

cands = sorted(((abs(fc - mc) / max(fc, mc) * 100, fn, mn) for fn, fc in ef for mn, mc in em))
used_f, used_m, sel = set(), set(), []
for d, fn, mn in cands:
    if fn in used_f or mn in used_m:
        continue
    sel.append((d, fn, mn)); used_f.add(fn); used_m.add(mn)
    if len(sel) == N_PAIRS_LISTED:
        break

print("Rank | difference % | Female (births, rank, share male %) | Male (births, rank, share female %) | C5")
selected = None
for i, (d, fn, mn) in enumerate(sel, 1):
    excl = [n for n in (fn, mn) if n in BIBLICAL_NAMES]
    flag = ("excluded by C5: " + ", ".join(excl)) if excl else "eligible"
    if not excl and selected is None:
        selected = (i, d, fn, mn)
        flag += "  <== SELECTED (first eligible pair)"
    print(f"{i} | {d:.2f} | {fn} ({F[fn]}, #{fr[fn]}, {cross(fn,'F'):.2f}) | {mn} ({M[mn]}, #{mr[mn]}, {cross(mn,'M'):.2f}) | {flag}")
print()
print("Selected pair: rank %d, %s / %s, relative difference %.2f %%" % (selected[0], selected[2], selected[3], selected[1]))
