import math
from collections import Counter
from typing import TypedDict


class GuessResult(TypedDict):
    guess: str
    """
    A 5-letter word.
    """
    pattern: str
    """
    A 5-character feedback pattern.
    G = Green, Y = Yellow, X = Gray.
    e.g. "GXXYG"
    """

type Board = list[GuessResult]



def load_words(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return [line.strip() for line in f]


def get_feedback_pattern(guess: str, answer: str) -> str:
    """
    Returns a 5-character feedback pattern:
    G = Green, Y = Yellow, X = Gray
    """
    result = ["X"] * 5
    remaining_letters = Counter(answer)

    # First pass: identify greens
    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = "G"
            remaining_letters[guess[i]] -= 1

    # Second pass: identify yellows
    for i in range(5):
        if result[i] != "G" and remaining_letters[guess[i]] > 0:
            result[i] = "Y"
            remaining_letters[guess[i]] -= 1

    return "".join(result)


def calculate_entropy(guess: str, possible_answers: set[str]) -> float:
    """
    Calculate expected information gain (bits)
    for a given guess within the possible answers.
    """
    total = len(possible_answers)

    if total == 0:
        return 0.0

    # Partition candidates by feedback pattern
    pattern_counts = Counter(
        get_feedback_pattern(guess, answer) for answer in possible_answers
    )

    entropy = 0.0

    for count in pattern_counts.values():
        probability = count / total
        infomation = -math.log2(probability)
        entropy += probability * infomation

    return entropy


def calculate_score(guess: str, possible_answers: set[str]) -> float:
    """
    Calculate the score with formula: S = H + λ * (is_solution)
    λ = 0.1 in the current setting
    """
    if len(possible_answers) == 0:
        return 0.0

    entropy = calculate_entropy(guess, possible_answers)
    is_solution = 1 if guess in possible_answers else 0
    return entropy + 0.1 * is_solution  # λ = 0.1, adjust as desired


def get_best_guess(
    guesses: list[str], possible_answers: set[str]
) -> str:
    """
    Obtain the best guesses by score.
    """
    return max(guesses, key=lambda guess: calculate_score(guess, possible_answers))


def rank_guesses(
    guesses: list[str], possible_answers: set[str]
) -> list[tuple[str, float]]:
    """
    Rank guesses by score.
    """
    results = [(guess, calculate_score(guess, possible_answers)) for guess in guesses]
    return sorted(results, key=lambda x: x[1], reverse=True)


def is_possible_answer(word: str, board: Board) -> bool:
    return all(
        get_feedback_pattern(result["guess"], word) == result["pattern"] for result in board
    )


def get_possible_answers(board: Board) -> set[str]:
    return {word for word in all_answers if is_possible_answer(word, board)}


def get_ranked_guesses_by_board(
    board: Board,
) -> list[tuple[str, float]]:
    """
    Get ranked guesses by the current board.
    """
    possible_answers = get_possible_answers(board)
    return rank_guesses(all_answers, possible_answers)

def get_best_guess_by_board(
    board: Board,
) -> str:
    """
    Get ranked guesses by the current board.
    """
    possible_answers = get_possible_answers(board)
    return get_best_guess(all_answers, possible_answers)


all_answers = load_words("assets/words-filtered.txt")

if __name__ == "__main__":
    results = get_ranked_guesses_by_board([])

    print("Top 10 openers:")

    for i, (word, entropy) in enumerate(results[:10], 1):
        print(f"{i:2}. {word}  {entropy:.4f} bits")
