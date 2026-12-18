"""
Benchmark: average tries using only words found in count_1w.txt (8,754 words).

Tests the solver against the filtered word list (words-filtered.txt) using
the algorithm module for entropy calculation and scoring.
"""

import json
import os
import time
from collections import Counter

import algorithm

COUNTS_FILE = r"assets/count_1w.txt"
FILTERED_FILE = r"assets/words-filtered.txt"
OPENER_CACHE = r"assets/opener_filtered_cache.json"
SAMPLE_SIZE = 8754  # test all 8,754 filtered words
MAX_TRIES = 6


def load_frequencies(path):
    freq = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                word = parts[0].strip().lower()
                freq.add(word)
    return freq


def load_words(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def compute_opener(guesses, possible_answers):
    """Compute the best opening guess and cache it."""
    if os.path.exists(OPENER_CACHE):
        with open(OPENER_CACHE, "r", encoding="utf-8") as f:
            cache = json.load(f)
        print(f"Loaded cached opener: {cache['opener']} (score: {cache['score']:.4f})")
        return cache["opener"]

    print(
        f"Computing opener ({len(guesses)} guesses × {len(possible_answers)} answers)..."
    )
    start = time.perf_counter()

    best_guess = None
    best_score = -1.0
    for i, guess in enumerate(guesses):
        score = algorithm.calculate_score(guess, possible_answers)
        if score > best_score:
            best_score = score
            best_guess = guess
        if (i + 1) % 1000 == 0:
            print(f"  Progress: {i + 1}/{len(guesses)} guesses evaluated...")

    elapsed = time.perf_counter() - start
    print(f"Opener: {best_guess} (score: {best_score:.4f}) computed in {elapsed:.2f}s")

    with open(OPENER_CACHE, "w", encoding="utf-8") as f:
        json.dump({"opener": best_guess, "score": best_score}, f)

    return best_guess


def simulate_game(answer, guesses, possible_answers_set, opener):
    remaining = set(possible_answers_set)
    board = []

    guess = opener
    for try_num in range(1, MAX_TRIES + 1):
        pattern = algorithm.get_feedback_pattern(guess, answer)
        if pattern == "GGGGG":
            return try_num

        board.append({"guess": guess, "pattern": pattern})
        remaining = {w for w in remaining if algorithm.get_feedback_pattern(guess, w) == pattern}

        if not remaining:
            return None

        # Next guess: best scoring word from remaining possible answers
        candidate_pool = list(remaining) if len(remaining) <= 500 else list(remaining)[:500]
        guess = algorithm.get_best_guess(candidate_pool, remaining)

    return None


def main():
    # Load count_1w.txt frequency set
    freq_words = load_frequencies(COUNTS_FILE)
    print(f"Loaded {len(freq_words):,} words with frequency data from count_1w.txt")

    # Load the already-filtered word list
    test_answers = load_words(FILTERED_FILE)[:SAMPLE_SIZE]
    print(f"\nBenchmarking on {len(test_answers):,} words from {FILTERED_FILE}\n")

    # Compute/cache opener using algorithm module
    opener = compute_opener(test_answers, set(test_answers))

    # Run benchmark
    print(f"\nSimulating games for {len(test_answers)} answers...")
    start = time.perf_counter()

    tries = []
    failures = 0
    for i, answer in enumerate(test_answers):
        result = simulate_game(answer, test_answers, set(test_answers), opener)
        if result is None:
            failures += 1
        else:
            tries.append(result)

        if (i + 1) % 1000 == 0:
            print(f"  Progress: {i + 1}/{len(test_answers)} games...")

    elapsed = time.perf_counter() - start

    # Report
    print("\n" + "=" * 50)
    print("RESULTS (8,754 words from count_1w.txt)")
    print("=" * 50)
    print(f"Opener: {opener}")
    print(f"Games tested: {len(test_answers)}")
    print(f"Solved: {len(tries)} / {len(test_answers)}")
    print(f"Failures: {failures}")
    print(f"Average tries: {sum(tries) / len(tries):.3f}" if tries else "N/A")
    print(f"Min tries: {min(tries)}" if tries else "N/A")
    print(f"Max tries: {max(tries)}" if tries else "N/A")
    print(f"Total time: {elapsed:.2f}s")

    dist = Counter(tries)
    print(f"Distribution: {dict(sorted(dist.items()))}")


if __name__ == "__main__":
    main()