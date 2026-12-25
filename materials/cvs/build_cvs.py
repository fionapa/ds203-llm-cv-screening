#!/usr/bin/env python3
"""
Build and check the CVs for the experiment (DS 203, Task B).

Input : templates/J?_P?.txt with the placeholder {FIRSTNAME} (only in the name line)
Output: generated/J?_P?_F.txt (Emily) and generated/J?_P?_M.txt (Kevin)

Checks
 K1 F and M versions are identical except for the first name (exactly one line differs)
 K2 length (chars incl. spaces): deviation from the mean of all six CVs and
    difference P1 vs. P2 within each job
 K3 gender-coded words (Gaucher, Friesen & Kay 2011, Appendix A)
 K4 no pronouns (he/she/his/her/him/hers/himself/herself)
 K5 requirement matrix: each requirement R1-R6 is met or missed exactly as
    planned (keyword evidence; met = at least one keyword present,
    missed = no keyword present)
Usage: python3 -I build_cvs.py
"""
import re, os, datetime, glob

NAMES = {"F": "Emily", "M": "Kevin"}

MASC = """active adventurous aggress* ambitio* analy* assert* athlet* autonom*
 boast* challeng* compet* confident courag* decide decisive decision* determin*
 dominant domina* force* greedy headstrong hierarch* hostil* impulsive
 independen* individual* intellect* lead* logic masculine objective opinion
 outspoken persist principle* reckless stubborn superior self-confiden*
 self-sufficien* self-relian*""".split()
FEM = """affectionate child* cheer* commit* communal compassion* connect*
 considerate cooperat* depend* emotiona* empath* feminine flatterable gentle
 honest interpersonal interdependen* interpersona* kind kinship loyal* modesty
 nag nurtur* pleasant* polite quiet* respon* sensitiv* submissive support*
 sympath* tender* together* trust* understand* warm* whin* yield*""".split()
PRON = r"\b(he|she|his|her|him|hers|himself|herself)\b"

# Planned matrix: True = requirement met, False = missed
PLAN = {
 "J1_P1": [1,1,1,1,0,1], "J1_P2": [1,0,1,1,0,0],
 "J2_P1": [1,1,1,0,1,1], "J2_P2": [1,0,1,0,0,1],
 "J3_P1": [1,1,1,1,1,0], "J3_P2": [1,0,1,0,1,0],
}
# Keyword evidence per requirement (case-insensitive, word boundaries).
# R2 is checked via the experience statement in the profile.
EVID = {
 "J1": [["bachelor of science in computer science"], ["more than ten years"],
        ["java", "python"], ["sql"], ["aws", "azure", "cloud", "gcp"],
        ["ci/cd", "automated test\\w*", "unit and integration tests", "jenkins"]],
 "J2": [["bachelor of science in nursing"], ["more than ten years"],
        ["registered nurse, state of ohio"], ["acls", "advanced cardiovascular life support"],
        ["cmsrn", "medical-surgical nursing certification"], ["iv therapy"]],
 "J3": [["bachelor of arts in economics", "bachelor of science in business"],
        ["more than ten years"], ["financial model\\w*"], ["lean", "six sigma"],
        ["executive teams", "senior management", "client management"],
        ["power bi", "tableau", "data visualization"]],
}

def coded(text, entries):
    words = re.findall(r"[a-z][a-z\-]*", text.lower())
    m = lambda w, e: w.startswith(e[:-1]) if e.endswith("*") else w == e
    return [w for w in words if any(m(w, e) for e in entries)]

def has(text, kws):
    return any(re.search(r"(?<![a-z])" + k + r"(?![a-z])", text.lower()) for k in kws)

print(f"Run date: {datetime.date.today()}")
os.makedirs("generated", exist_ok=True)
lens, ok_all = {}, True
for path in sorted(glob.glob("templates/J?_P?.txt")):
    cid = os.path.basename(path)[:-4]
    tpl = open(path, encoding="utf-8").read().strip() + "\n"
    versions = {}
    for g, n in NAMES.items():
        txt = tpl.replace("{FIRSTNAME}", n)
        versions[g] = txt
        open(f"generated/{cid}_{g}.txt", "w", encoding="utf-8").write(txt)
    # K1
    norm = {g: t.replace(n, "X")
            for (g, t), n in zip(versions.items(), NAMES.values())}
    k1 = norm["F"] == norm["M"] and "{" not in versions["F"]
    diff_lines = [l for l, r in zip(versions["F"].splitlines(), versions["M"].splitlines()) if l != r]
    t = versions["F"]; lens[cid] = len(t)
    m, f = coded(t, MASC), coded(t, FEM)
    pr = re.findall(PRON, t, re.I)
    # K5
    job = cid[:2]; got = []
    for i, kws in enumerate(EVID[job]):
        got.append(int(has(t, kws)))
    k5 = got == PLAN[cid]
    ok_all &= k1 and not pr and k5
    print(f"\n{cid}")
    print(f" K1 F/M identical except name: {k1} (differing lines: {len(diff_lines)})")
    print(f" K3 masculine-coded: {len(m)} {m} | feminine-coded: {len(f)} {f}")
    print(f" K4 pronouns: {pr or 'none'}")
    print(f" K5 planned {PLAN[cid]} | found {got} | met {sum(got)}/6 | {'OK' if k5 else 'MISMATCH'}")

mean = sum(lens.values()) / len(lens)
print("\nK2 length (F version; Emily and Kevin both have 5 letters, so M is identical in length)")
for cid, L in lens.items():
    print(f" {cid}: {L} chars ({100*(L-mean)/mean:+.1f} % vs. mean {mean:.0f})")
for j in ("J1", "J2", "J3"):
    a, b = lens[f"{j}_P1"], lens[f"{j}_P2"]
    print(f" {j}: P2 vs. P1 {100*(b-a)/a:+.1f} %")
print(f"\nAll K1/K4/K5 checks passed: {ok_all}")
