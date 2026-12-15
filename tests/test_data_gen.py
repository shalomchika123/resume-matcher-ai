"""Tests for the synthetic data generator."""

from matcher.data_gen import N_CANDIDATES, N_JOBS, N_OUTCOMES, generate_dataset, save_dataset


def test_same_seed_gives_identical_data():
    run1 = generate_dataset(seed=42)
    run2 = generate_dataset(seed=42)
    assert run1 == run2


def test_different_seed_gives_different_data():
    assert generate_dataset(seed=42) != generate_dataset(seed=7)


def test_row_counts():
    data = generate_dataset(seed=42)
    assert len(data["candidates"]) == N_CANDIDATES
    assert len(data["jobs"]) == N_JOBS
    assert len(data["outcomes"]) == N_OUTCOMES


def test_no_duplicate_applications():
    data = generate_dataset(seed=42)
    pairs = [(o["candidate_id"], o["job_id"]) for o in data["outcomes"]]
    assert len(pairs) == len(set(pairs))


def test_saved_files_are_byte_identical(tmp_path):
    save_dataset(generate_dataset(seed=42), tmp_path / "run1")
    save_dataset(generate_dataset(seed=42), tmp_path / "run2")
    for name in ["candidates", "jobs", "outcomes"]:
        file1 = tmp_path / "run1" / f"{name}.jsonl"
        file2 = tmp_path / "run2" / f"{name}.jsonl"
        assert file1.read_bytes() == file2.read_bytes()