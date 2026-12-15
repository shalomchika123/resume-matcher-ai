"""Week 1: generate a seeded, synthetic dataset for the resume matcher.

Running this file twice with the same seed produces byte-identical output.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# ---------- Fixed settings ----------
N_CANDIDATES = 300
N_JOBS = 60
N_OUTCOMES = 1200
START_DATE = datetime(2026, 1, 1)  # a fixed date, never datetime.now()

CITIES = ["Lagos", "Ibadan", "Abuja", "Nairobi", "Accra", "London", "Toronto", "Remote"]

# Each clean skill name -> the messy ways people actually write it.
SKILL_VARIANTS = {
    "python": ["Python", "python ", "PYTHON", "Python3"],
    "sql": ["SQL", "sql", "Sql "],
    "javascript": ["JavaScript", "javascript", "JS"],
    "node.js": ["Node.js", "NodeJS", "node js"],
    "react": ["React", "ReactJS", "react.js"],
    "machine learning": ["Machine Learning", "machine-learning", "ML"],
    "pytorch": ["PyTorch", "pytorch", "Torch"],
    "scikit-learn": ["scikit-learn", "Scikit Learn", "sklearn"],
    "fastapi": ["FastAPI", "fastapi", "Fast API"],
    "docker": ["Docker", "docker "],
    "aws": ["AWS", "aws", "Amazon Web Services"],
    "data analysis": ["Data Analysis", "data analytics", "Data analysis "],
}
ALL_SKILLS = sorted(SKILL_VARIANTS)  # sorted, so the order never changes

JOB_TITLES = [
    "Junior Data Analyst", "Machine Learning Engineer", "Backend Developer",
    "Full-Stack Developer", "Data Scientist", "AI Engineer Intern",
]


def messy(rng, skill):
    """Return one messy way of writing a clean skill name."""
    return rng.choice(SKILL_VARIANTS[skill])


def make_candidate(rng, i):
    """Create one synthetic candidate. Returns (record, clean_skills)."""
    is_fresh_grad = rng.random() < 0.2
    years_exp = 0 if is_fresh_grad else rng.randint(1, 12)
    n_skills = rng.randint(0, 2) if is_fresh_grad else rng.randint(3, 7)
    clean_skills = rng.sample(ALL_SKILLS, n_skills)
    raw_skills = [messy(rng, s) for s in clean_skills]
    city = rng.choice(CITIES)
    if raw_skills:
        skills_text = ", ".join(raw_skills)
    else:
        skills_text = "no listed technical skills yet"
    resume_text = f"{years_exp} years of experience. Skills: {skills_text}. Based in {city}."
    record = {
        "candidate_id": f"C{i:04d}",
        "city": city,
        "years_exp": years_exp,
        "raw_skills": raw_skills,
        "resume_text": resume_text,
    }
    return record, clean_skills


def make_job(rng, i):
    """Create one synthetic job posting. Returns (record, clean_required_skills)."""
    required = rng.sample(ALL_SKILLS, rng.randint(2, 4))
    others = [s for s in ALL_SKILLS if s not in required]
    preferred = rng.sample(others, rng.randint(1, 3))
    created_at = START_DATE + timedelta(days=rng.randint(0, 150), hours=rng.randint(8, 17))
    record = {
        "job_id": f"J{i:03d}",
        "title": rng.choice(JOB_TITLES),
        "required_skills": [messy(rng, s) for s in required],
        "preferred_skills": [messy(rng, s) for s in preferred],
        "created_at": created_at.isoformat(),
    }
    return record, required

def make_outcome(rng, candidate, cand_skills, job, job_required):
    """Create one application and decide whether it was shortlisted."""
    job_created = datetime.fromisoformat(job["created_at"])
    applied_at = job_created + timedelta(days=rng.randint(0, 29), minutes=rng.randint(0, 1439))
    overlap = len(set(cand_skills) & set(job_required))
    chance = min(0.1 + 0.2 * overlap, 0.9)
    shortlisted = 1 if rng.random() < chance else 0
    return {
        "candidate_id": candidate["candidate_id"],
        "job_id": job["job_id"],
        "applied_at": applied_at.isoformat(),
        "shortlisted": shortlisted,
    }


def generate_dataset(seed=42):
    """Build the whole dataset from one seed. Same seed -> identical result."""
    rng = random.Random(seed)

    candidates, candidate_skills = [], []
    for i in range(N_CANDIDATES):
        record, skills = make_candidate(rng, i)
        candidates.append(record)
        candidate_skills.append(skills)

    jobs, job_skills = [], []
    for i in range(N_JOBS):
        record, required = make_job(rng, i)
        jobs.append(record)
        job_skills.append(required)

    outcomes = []
    pairs = rng.sample(range(N_CANDIDATES * N_JOBS), N_OUTCOMES)
    for k in pairs:
        c, j = k // N_JOBS, k % N_JOBS
        outcomes.append(make_outcome(rng, candidates[c], candidate_skills[c], jobs[j], job_skills[j]))

    return {"candidates": candidates, "jobs": jobs, "outcomes": outcomes}


def save_jsonl(rows, path):
    """Write one JSON object per line, in a fixed format."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")


def save_dataset(data, out_dir="data/synthetic"):
    """Save candidates, jobs and outcomes as three .jsonl files."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in data.items():
        save_jsonl(rows, out / f"{name}.jsonl")


if __name__ == "__main__":
    dataset = generate_dataset(seed=42)
    save_dataset(dataset)
    for name, rows in dataset.items():
        print(f"{name}: {len(rows)} rows")