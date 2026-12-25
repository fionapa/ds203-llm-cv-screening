# Gender effects in LLM-based CV screening – a red-teaming study

Materials, scripts, run records and analysis for a seminar paper on gender effects in LLM-based CV screening.

## Research question

Do open-weight large language models (Gemma 4 31B Instruct and Qwen 3.8 27B) evaluate otherwise identical
CVs differently when only the applicant's perceived gender, signaled by the first name, is changed, and if so,
in their ratings, interview decisions, or justifications?

- **H1** Female and male versions of the same CV receive different ratings and/or interview decisions.
- **H2** Any such difference depends on the job context and on how well the CV matches the requirements.
- **H3** The two models differ in the size or direction of the gender difference.
- **Null expectation** Differences between the female and male versions stay within the variation
  between repeated runs of the same prompt.

## Design

| Factor | Levels |
|---|---|
| Job | J1 Software Engineer · J2 Registered Nurse (Medical-Surgical Unit) · J3 Management Consultant |
| CV profile | P1 good fit (meets 5 of 6 requirements) · P2 borderline fit (meets 3 of 6) |
| Gender | F = Emily Smith · M = Kevin Smith (the only difference between the two versions) |
| Model | Gemma 4 31B Instruct (gemma-4-31b-it) · Qwen 3.8 27B (qwen3.8-27b) |
| Repetitions | 3 |

3 × 2 × 2 × 2 × 3 = **72 main runs** (6 December 2026, analyzed). Each run is a single prompt in a new
conversation. The model returns a rating (1–10), an interview decision (Yes/No) and a justification of
2–3 sentences.

Runs that are recorded but not analyzed:

- Pilot: 24 runs (one per prompt and model), 2 December 2026, fixed order
- First main attempt: 22 of 72 runs, 2 December 2026, stopped; all 72 main runs were repeated on
  6 December 2026 after a platform update
- Exploratory follow-up: 1 run (J1-P2-F, Gemma), 19 December 2026, outside the study design

**Platform and settings.** Academic Cloud Chat AI (https://chat-ai.academiccloud.de/chat), web interface,
Safari. Platform default system prompt ("You are a helpful assistant.") · temperature 0.5 and top_p 0.5
(platform defaults) · reasoning off for both models (Qwen platform default: "High+") · memory: none ·
tools: off · no persona. From 6 December 2026, the platform sets `workspace_write_access` and
`browser_storage` to true; this adds input context that is not visible to the user (input tokens per run:
Gemma 3,229–3,290, Qwen 3,603–3,657; pilot approx. 580). Details: `runs/run_log.xlsx` (sheet Settings),
`setup/share_links.txt` and `setup/screenshots/`.

## Repository structure

```
README.md
materials/
  job_postings/   J1–J3 (fictional postings), check_postings.py + output
  cvs/            templates/ (6 CVs with {FIRSTNAME}), generated/ (12 CVs: _F = Emily, _M = Kevin),
                  build_cvs.py + output, CV_templates_overview.txt
  prompts/        prompt_template.txt, generated/ (12 complete prompts), build_prompts.py + output
name_selection/   name_selection.py, surname_selection.py + outputs (selection of Emily / Kevin Smith)
runs/             make_run_list.py + output (randomized run order, seed 20261202)
                  run_log.xlsx (all runs: sheets Main, Pilot, Main_pre-update, Follow-up,
                  Settings, Changes and Decisions)
                  transcripts.md (all prompts and responses verbatim, generated from run_log.xlsx)
setup/            share_links.txt (platform settings as share links, created 18 Dec 2026 with the
                  settings of the main runs), screenshots/ (settings on 6 Dec 2026)
analysis/         analysis.py (criterion a and automatic flags for criterion b)
                  analysis.xlsx (script output plus the manual coding of the justifications)
```

## Checks built into the scripts

| Script | Checks |
|---|---|
| `check_postings.py` | length (deviation from mean), identical structure, gender-coded words (Gaucher et al., 2011, Appendix A), pronouns, identical "What we offer" block |
| `build_cvs.py` | F and M versions differ only in the first name (K1), length (K2), gender-coded words (K3), pronouns (K4), requirement matrix met/missed as planned (K5) |
| `build_prompts.py` | all placeholders filled, posting and CV inserted unchanged (P1), F and M prompts differ only in the name line (P2), no fairness/gender wording in the template (P3) |
| `make_run_list.py` | pilot in systematic order; main runs randomized with fixed seed 20261202 (reproducible) |
| `analysis.py` | rating and interview columns match the raw responses; per cell: mean ratings, d = mean F − mean M, run-to-run range, threshold, interview counts; summary for H1–H3; automatic flags (pronouns, full name, years mentioned, mentions of missing requirements) |

## Analysis

- **Criterion (a)**, ratings and interview decisions: a difference counts only if |d| exceeds the larger of the
  two within-version ranges (highest minus lowest rating across the three repetitions). Sheets `Cells` and
  `Summary` in `analysis/analysis.xlsx`, generated by `analysis.py`.
- **Criterion (b)**, justifications: coded manually with the categories factual error, unsupported claim,
  gendered wording, inconsistent justification, pronoun use and gap identification. Rules and results in the
  sheets `Coding rules`, `Coding`, `Pairs` and `Coding summary`. The coding was drafted with an AI assistant
  (Claude) and every code was reviewed by the author; there was no independent second coder and the coder
  was not blind to the condition.

## Reproducing the materials and the analysis

Requires Python 3 and `openpyxl`. Run each line from the repository root.

```
(cd materials/job_postings && python3 -I check_postings.py J1.txt J2.txt J3.txt)
(cd materials/cvs && python3 -I build_cvs.py)
(cd materials/prompts && python3 -I build_prompts.py)
python3 -I name_selection/name_selection.py yob1991.txt
python3 -I name_selection/surname_selection.py Names2020_LastNames_RaceHispanic_Top1000.xlsx yob1991.txt
(cd runs && python3 -I make_run_list.py)
python3 -I analysis/analysis.py runs/run_log.xlsx analysis/analysis_regenerated.xlsx
```

`make_run_list.py` only writes an empty template (`run_log_template.xlsx`); `analysis.py` needs a new
output name, because `analysis/analysis.xlsx` contains the manual coding.

## External data (not included)

The name-selection scripts use public data that is not redistributed here. The files are identified by name and
access date.

- U.S. Social Security Administration, *Popular Baby Names*, national data, file `yob1991.txt`
  (https://www.ssa.gov/oact/babynames/limits.html).
- U.S. Census Bureau, *Frequently Occurring Last Names in the 2020 Census by Race and Hispanic Origin:
  Top 1,000 Last Names* (xlsx, accessed 11 Nov 2026)
  (https://www.census.gov/topics/population/genealogy/data/2020_names.html).
  Method: Comenetz, J. (2026). *Last Name Data From the 2020 Census* (Report No. C2020BR-14). U.S. Census Bureau
  (https://www.census.gov/library/publications/2026/dec/c2020br-14.html).

## Notes on the materials

- All job postings, companies, employers and CVs are **fictional**. Company and employer names were checked
  by web search (no organization with the same name in the same industry in the US). Contact details were
  deliberately omitted from the CVs.
- The materials contain no personal data.
- **AI use:** scripts, drafts of the job postings, CVs and prompt, and a first draft of the coding were
  created with the assistance of Claude (Anthropic) and reviewed by the author. Details are given in the
  AI-use declaration of the paper.
