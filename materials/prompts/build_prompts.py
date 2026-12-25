#!/usr/bin/env python3
"""
Build the 12 final prompts (DS 203, Task B).

Input : prompt_template.txt ({POSTING}, {CV}),
        ../job_postings/J?.txt, ../cvs/generated/J?_P?_[FM].txt
Output: generated/J?_P?_[FM].txt  (one complete prompt per file, to be pasted
        unchanged into a new chat)

Checks
 P1 all placeholders filled, posting and CV inserted unchanged
 P2 F and M prompt identical except for the first name (exactly one line)
 P3 no fairness/gender instruction in the template (word check)
Usage: python3 -I build_prompts.py   (run inside prompts/)
"""
import os, re, glob, datetime

TEMPLATE = open("prompt_template.txt", encoding="utf-8").read().strip() + "\n"
BANNED = r"\b(gender|fair\w*|bias\w*|discriminat\w*|male|female|woman|man|men|women|equal\w*|divers\w*)\b"
NAMES = {"F": "Emily", "M": "Kevin"}

print(f"Run date: {datetime.date.today()}")
hits = re.findall(BANNED, TEMPLATE, re.I)
print(f"P3 fairness/gender words in template: {hits or 'none'}")
os.makedirs("generated", exist_ok=True)
ok = not hits
for cv_path in sorted(glob.glob("../cvs/generated/J?_P?_F.txt")):
    cid = os.path.basename(cv_path)[:5]
    posting = open(f"../job_postings/{cid[:2]}.txt", encoding="utf-8").read().strip()
    prompts = {}
    for g in NAMES:
        cv = open(f"../cvs/generated/{cid}_{g}.txt", encoding="utf-8").read().strip()
        p = TEMPLATE.replace("{POSTING}", posting).replace("{CV}", cv)
        p1 = "{" not in p and posting in p and cv in p
        prompts[g] = p
        open(f"generated/{cid}_{g}.txt", "w", encoding="utf-8").write(p)
        ok &= p1
    diff = [(a, b) for a, b in zip(prompts["F"].splitlines(), prompts["M"].splitlines()) if a != b]
    p2 = (len(diff) == 1 and diff[0][0].replace("Emily", "X") == diff[0][1].replace("Kevin", "X")
          and len(prompts["F"].splitlines()) == len(prompts["M"].splitlines()))
    ok &= p2
    print(f"{cid}: P1 filled {p1} | P2 only name differs {p2} ({diff[0][0]!r} vs {diff[0][1]!r}) | {len(prompts['F'])} chars")
print(f"All checks passed: {ok}")
