"""Number Guessing Game & Word Counter CLI Application.

Implements InternCircle Project 02 (Python Programming):
1. Terminal Number Guessing Game (1-100) with attempt tracking, scoring, and replay.
2. File-based Word Frequency Counter reading UTF-8 text files and reporting top 10 words.
3. Interactive menu combining both tools in a single program.
"""

from collections import Counter
from pathlib import Path
import random
import string
from typing import Callable

# Game configuration constants
MIN_NUMBER = 1
MAX_NUMBER = 100
MAX_ATTEMPTS = 10
STARTING_SCORE = 100
WRONG_GUESS_PENALTY = 10
DEFAULT_TEXT_FILE = "sample.txt"
TOP_WORD_LIMIT = 10


def calculate_score(attempts_used: int, won: bool) -> int:
    """Calculate the player's score for a completed round.

    Scoring rule:
    - A winning round starts at 100 points and deducts 10 points for each
      wrong guess prior to the correct guess (e.g., 1st guess = 100,
      2nd guess = 90, ..., 10th guess = 10).
    - Running out of attempts without guessing the number yields 0 points.
    """
    if not won:
        return 0
    wrong_guesses = max(0, attempts_used - 1)
    return max(0, STARTING_SCORE - wrong_guesses * WRONG_GUESS_PENALTY)


def evaluate_guess(guess: int, secret_number: int) -> str:
    """Compare a validated guess against the secret number."""
    if guess < secret_number:
        return "Too low!"
    if guess > secret_number:
        return "Too high!"
    return "Correct!"


def prompt_valid_guess(
    attempt_number: int,
    max_attempts: int = MAX_ATTEMPTS,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int | None:
    """Prompt until the user enters a whole number within [MIN_NUMBER, MAX_NUMBER].

    Invalid or out-of-range inputs are reported clearly without consuming an attempt.
    Returns None if input stream ends (EOFError / KeyboardInterrupt).
    """
    prompt = f"Attempt {attempt_number}/{max_attempts} - Enter a whole number ({MIN_NUMBER}-{MAX_NUMBER}): "
    while True:
        try:
            raw_value = input_fn(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            output_fn("\nInput interrupted. Returning to menu.")
            return None

        try:
            guess = int(raw_value)
        except ValueError:
            output_fn("Invalid input. Please enter a whole number (for example, 42).")
            continue

        if not (MIN_NUMBER <= guess <= MAX_NUMBER):
            output_fn(f"Out of range. Please enter a number between {MIN_NUMBER} and {MAX_NUMBER}.")
            continue

        return guess


def prompt_play_again(
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> bool:
    """Ask the player whether they want to play another round."""
    while True:
        try:
            answer = input_fn("Play again? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            output_fn("")
            return False

        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        output_fn("Please enter 'y' for yes or 'n' for no.")


def play_guessing_round(
    secret_number: int | None = None,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> tuple[int, int, bool] | None:
    """Run one complete round of the Number Guessing Game.

    Returns (score, attempts_used, won), or None if aborted via EOF/interrupt.
    """
    # Pick the secret number once before the guessing loop starts
    target = secret_number if secret_number is not None else random.randint(MIN_NUMBER, MAX_NUMBER)
    output_fn(
        f"\nI have picked a secret number between {MIN_NUMBER} and {MAX_NUMBER}. "
        f"You have {MAX_ATTEMPTS} attempts!"
    )

    attempts_used = 0
    won = False

    while attempts_used < MAX_ATTEMPTS:
        guess = prompt_valid_guess(
            attempt_number=attempts_used + 1,
            max_attempts=MAX_ATTEMPTS,
            input_fn=input_fn,
            output_fn=output_fn,
        )
        if guess is None:
            return None

        attempts_used += 1
        feedback = evaluate_guess(guess, target)
        output_fn(feedback)

        if guess == target:
            won = True
            break

    score = calculate_score(attempts_used, won)
    if won:
        output_fn(f"You guessed the number {target} in {attempts_used} attempt(s)!")
    else:
        output_fn(f"Out of attempts! The secret number was {target}.")

    output_fn(f"Attempts used: {attempts_used}/{MAX_ATTEMPTS} | Score: {score}")
    return score, attempts_used, won


def run_guessing_game(
    best_score: int = 0,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> int:
    """Run the Number Guessing Game loop with replay support and best score tracking."""
    output_fn("\n=== Number Guessing Game ===")
    output_fn(
        f"Rules: Guess a number from {MIN_NUMBER} to {MAX_NUMBER} in up to {MAX_ATTEMPTS} attempts. "
        f"Score starts at {STARTING_SCORE} and drops by {WRONG_GUESS_PENALTY} per wrong guess."
    )

    while True:
        result = play_guessing_round(input_fn=input_fn, output_fn=output_fn)
        if result is None:
            break

        score, _, _ = result
        if score > best_score:
            best_score = score
            output_fn(f"New best score: {best_score}!")
        else:
            output_fn(f"Best score so far: {best_score}")

        if not prompt_play_again(input_fn=input_fn, output_fn=output_fn):
            break

    return best_score


def clean_and_tokenize(text: str) -> list[str]:
    """Lowercase text, strip ASCII punctuation with str.translate, and split into words."""
    normalized = text.lower()
    translator = str.maketrans("", "", string.punctuation)
    cleaned = normalized.translate(translator)
    return cleaned.split()


def count_words(
    path: str | Path,
    output_fn: Callable[[str], None] = print,
) -> Counter[str] | None:
    """Read a UTF-8 text file safely and return a Counter of word frequencies.

    Returns None when the file cannot be read (e.g., missing file).
    """
    try:
        # Open the file with a context manager so it always closes properly
        with open(path, encoding="utf-8") as file_handle:
            text = file_handle.read()
    except FileNotFoundError:
        output_fn(f"File not found: {path}. Please check the file name and try again.")
        return None
    except IsADirectoryError:
        output_fn(f"Expected a file, but found a directory: {path}")
        return None
    except UnicodeDecodeError:
        output_fn(f"Could not decode '{path}' as UTF-8 text.")
        return None
    except OSError as exc:
        output_fn(f"Unable to read '{path}': {exc}")
        return None

    words = clean_and_tokenize(text)
    return Counter(words)


def format_word_report(counts: Counter[str], top_n: int = TOP_WORD_LIMIT) -> list[str]:
    """Format total words, unique words, and top-N most common words in aligned columns."""
    total_words = sum(counts.values())
    unique_words = len(counts)
    lines = [
        f"Total words: {total_words}",
        f"Unique words: {unique_words}",
    ]

    if total_words == 0:
        lines.append("No words found in the file.")
        return lines

    top_words = counts.most_common(top_n)
    word_col_width = max(15, max(len(word) for word, _ in top_words) + 2)
    divider_width = 6 + word_col_width + 5

    lines.append("")
    lines.append(f"{'Rank':<6}{'Word':<{word_col_width}}{'Count':>5}")
    lines.append("-" * divider_width)
    for rank, (word, frequency) in enumerate(top_words, start=1):
        lines.append(f"{rank:<6}{word:<{word_col_width}}{frequency:>5}")

    return lines


def run_word_counter(
    default_path: str = DEFAULT_TEXT_FILE,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> Counter[str] | None:
    """Prompt for a file path (defaulting to sample.txt) and display word frequency stats."""
    output_fn("\n=== Word Counter ===")
    try:
        entered = input_fn(f"Enter text file path (press Enter for '{default_path}'): ").strip()
    except (EOFError, KeyboardInterrupt):
        output_fn("\nInput interrupted. Returning to menu.")
        return None

    target_path = entered if entered else default_path
    counts = count_words(target_path, output_fn=output_fn)
    if counts is None:
        return None

    output_fn(f"\nWord frequency report for '{target_path}':")
    for line in format_word_report(counts):
        output_fn(line)

    return counts


def display_menu(output_fn: Callable[[str], None] = print) -> None:
    """Print the main application menu."""
    output_fn("\n=== Main Menu ===")
    output_fn("1. Play the Number Guessing Game")
    output_fn("2. Count words in a file")
    output_fn("3. Quit")


def main(
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> None:
    """Run the combined Number Guessing Game & Word Counter CLI application."""
    best_score = 0
    output_fn("Welcome to the Number Guessing Game & Word Counter!")

    while True:
        display_menu(output_fn=output_fn)
        try:
            choice = input_fn("Choose an option (1-3): ").strip()
        except (EOFError, KeyboardInterrupt):
            output_fn("\nGoodbye!")
            break

        if choice == "1":
            best_score = run_guessing_game(
                best_score=best_score,
                input_fn=input_fn,
                output_fn=output_fn,
            )
        elif choice == "2":
            run_word_counter(input_fn=input_fn, output_fn=output_fn)
        elif choice == "3":
            output_fn("Goodbye! Thanks for using the Number Guessing Game & Word Counter.")
            break
        else:
            output_fn("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
