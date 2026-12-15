# Resume Matcher AI

A CPU-only resume-to-job matching project. Week 1 sets up the repository and a seeded synthetic dataset that anyone can reproduce exactly, with no paid API keys.

## Setup (3 steps)

1. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   source .venv/bin/activate     # macOS / Linux
   ```
2. Install the pinned dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Generate the data and run the tests:
   ```
   python src/matcher/data_gen.py
   pytest -q
   ```

## Expected output

```
candidates: 300 rows
jobs: 60 rows
outcomes: 1200 rows
```
and `5 passed` from pytest.

## What the generator produces

Running with `seed=42` writes three JSON Lines files to `data/synthetic/`:

| File | Rows | Fields |
| --- | --- | --- |
| `candidates.jsonl` | 300 | candidate_id, city, years_exp, raw_skills, resume_text |
| `jobs.jsonl` | 60 | job_id, title, required_skills, preferred_skills, created_at |
| `outcomes.jsonl` | 1,200 | candidate_id, job_id, applied_at, shortlisted (0/1) |

- **Reproducible:** one seeded random generator, a fixed start date (1 Jan 2026), sorted JSON keys and Unix line endings, so repeated runs give byte-identical files on any machine.
- **Realistically messy:** skills appear in mixed case, with stray spaces and aliases (e.g. `Node.js` / `NodeJS`), and about 20% of candidates are fresh graduates with few or no skills.
- **Learnable signal:** the chance of being shortlisted rises with the number of required skills a candidate has, and each candidate applies to a job at most once.
- Application timestamps span six months (January to June 2026).

## Project layout

```
src/matcher/   data_gen.py plus folders for later weeks (taxonomy, ranking, safety, api)
tests/         test_data_gen.py (reproducibility, counts, duplicates, byte-identical files)
data/synthetic/  generated JSONL files
```

No secrets are needed or stored. `.env.example` shows the only settings, and `.env` is git-ignored.