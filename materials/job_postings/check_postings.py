#!/usr/bin/env python3
"""
Checks for the three job postings.
 C1 length: characters incl. spaces per posting and deviation from the mean
 C2 structure: same section headings, same number of task bullets (4),
    requirements (6) and offer bullets (3)
 C3 gendered wording: counts of masculine-/feminine-coded word stems
    (word list: Gaucher, Friesen & Kay 2011, Appendix A; stems vs. exact words
    as in the original)
 C4 no pronouns he/she/his/her/him/hers
 C5 identical "What we offer" block
Usage: python3 -I check_postings.py J1.txt J2.txt J3.txt
"""
import sys, re, datetime

# Gaucher, Friesen & Kay (2011), Appendix A, verified on 11 Nov 2026 against
# the copy at https://www.hw.ac.uk/uk/services/docs/gendered-wording-in-job-ads.pdf
# Entries ending in "*" are stems (any continuation allowed), all others are
# exact words, as in the original. "Implusive" is printed with this typo in
# the original; the intended word "impulsive" is used here.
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
HEADS = ["About us","Your tasks","Requirements","What we offer"]

def sections(t):
    out, cur = {}, None
    for line in t.splitlines():
        if line.strip() in HEADS: cur = line.strip(); out[cur] = []; continue
        if cur and line.strip(): out[cur].append(line.strip())
    return out

def hits(words, entries):
    def match(w, e):
        return w.startswith(e[:-1]) if e.endswith("*") else w == e
    return [w for w in words if any(match(w, e) for e in entries)]

print(f"Run date: {datetime.date.today()}")
print(f"Word list: {len(MASC)} masculine, {len(FEM)} feminine entries")
texts = {p: open(p, encoding="utf-8").read().strip() for p in sys.argv[1:]}
lens = {p: len(t) for p, t in texts.items()}
mean = sum(lens.values()) / len(lens)
offers = set()
for p, t in texts.items():
    s = sections(t); words = re.findall(r"[a-z][a-z\-]*", t.lower())
    m, f = hits(words, MASC), hits(words, FEM)
    offers.add(tuple(s.get("What we offer", [])))
    print(f"\n{p}")
    print(f" C1 length: {lens[p]} chars ({100*(lens[p]-mean)/mean:+.1f} % vs. mean {mean:.0f})")
    print(f" C2 sections: {[h for h in HEADS if h in s]} | tasks={len(s.get('Your tasks',[]))} "
          f"requirements={len(s.get('Requirements',[]))} offers={len(s.get('What we offer',[]))}")
    print(f" C3 masculine-coded: {len(m)} {m} | feminine-coded: {len(f)} {f}")
    print(f" C4 pronouns: {re.findall(PRON, t, re.I) or 'none'}")
print(f"\n C5 identical offer block across postings: {len(offers) == 1}")
