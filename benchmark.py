import concurrent.futures
import sys
import time

import algorithm

ROWS = 6


def simulate_game(args):
    answer, opener, max_guesses = args
    board = []
    for turn in range(max_guesses):
        guess = opener if turn == 0 else algorithm.get_best_guess(
            algorithm.all_answers, algorithm.get_possible_answers(board)
        )
        pattern = algorithm.get_feedback_pattern(guess, answer)
        board.append({"guess": guess, "pattern": pattern})
        if pattern == "GGGGG":
            return turn + 1
    return "Fail"


def get_opener():
    return algorithm.get_ranked_guesses_by_board([])[0][0]


def run_benchmark(progress_callback=None):
    answers = algorithm.all_answers
    opener = get_opener()
    total = len(answers)
    results = {f"{i+1} guesses": 0 for i in range(ROWS)}
    results["Fail"] = 0
    completed = 0

    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = {}
        remaining = list(answers)

        for _ in range(min(len(remaining), 4)):
            ans = remaining.pop(0)
            futures[executor.submit(simulate_game, (ans, opener, ROWS))] = ans

        while futures:
            done = [f for f in futures if f.done()]
            if not done:
                time.sleep(0.05)
                continue

            for f in done:
                del futures[f]
                completed += 1
                res = f.result()
                key = "Fail" if res == "Fail" else f"{res} guesses"
                results[key] += 1

                if progress_callback:
                    progress_callback(completed, total)

                if remaining:
                    ans = remaining.pop(0)
                    futures[executor.submit(simulate_game, (ans, opener, ROWS))] = ans

    return results


def print_results(results, partial=False):
    if not results:
        print("No results to display.")
        return

    total = sum(results.values())
    print("\n" + "=" * 50)
    print("Benchmark Results")
    print("=" * 50)
    print(f"Total games: {total}\n")

    for i in range(1, 7):
        count = results.get(f"{i} guesses", 0)
        if count:
            pct = count / total * 100
            bar = "#" * int(pct / 2)
            print(f"  {i} guesses: {count:>5} ({pct:>5.1f}%) {bar}")

    fail = results.get("Fail", 0)
    if fail:
        pct = fail / total * 100
        bar = "#" * int(pct / 2)
        print(f"  Fail: {fail:>5} ({pct:>5.1f}%) {bar}")

    avg = sum(int(k.split()[0]) * v for k, v in results.items() if k != "Fail") / total
    print(f"\nAverage guesses: {avg:.3f}")

    if partial:
        print("\n(Results are partial - stopped early)")

    print("=" * 50)


def main():
    total = len(algorithm.all_answers)
    print("=" * 50)
    print("Wordle Benchmark")
    print("=" * 50)
    print(f"Total answers: {total}")
    print("Calculating opener...")
    opener = get_opener()
    print(f"Opener: {opener}\n")
    print("Press Ctrl+C to stop early.\n")

    def progress(cur, tot):
        pct = cur / tot * 100
        sys.stdout.write(f"\rProgress: {cur}/{tot} ({pct:.1f}%)")
        sys.stdout.flush()

    try:
        results = run_benchmark(progress_callback=progress)
        print()
        print("Benchmark complete!\n")
        print_results(results)
    except KeyboardInterrupt:
        print("\nBenchmark stopped.")


if __name__ == "__main__":
    main()
