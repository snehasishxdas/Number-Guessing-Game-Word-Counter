# Number Guessing Game & Word Counter (InternCircle Project 02)

A Python 3.10+ terminal application combining a **Number Guessing Game** and a **File-Based Word Frequency Counter** behind an interactive start menu.

## Project Files

- `main.py` — Main CLI application containing the Number Guessing Game, Word Counter tool, and menu loop.
- `sample.txt` — Public-domain sample text file (three classic Aesop's Fables: *The Tortoise and the Hare*, *The Ant and the Grasshopper*, and *The Lion and the Mouse*).
- `test_main.py` — Automated unit and integration tests covering game rules, edge cases, word counting, and menu navigation.
- `README.md` — Project documentation, scoring rule description, word-frequency notes, and sample run transcripts.

## How to Run

Requires Python 3.10 or newer (verified with Python 3.11.9).

```bash
python main.py
```

Run the automated test suite:

```bash
python -m unittest -v test_main.py
```

## Scoring Rule

- A secret whole number between **1 and 100** is generated once at the start of each round using `random.randint(1, 100)`.
- You get up to **10 attempts** per round.
- **Scoring formula**: Each winning round starts with **100 points** and deducts **10 points per wrong guess** before the correct guess (`score = max(0, 100 - 10 * (attempts_used - 1))`).
  - Guessing correctly on attempt 1 earns **100** points.
  - Guessing correctly on attempt 2 earns **90** points, ..., attempt 10 earns **10** points.
  - Running out of all 10 attempts results in **0** points and reveals the secret number.
- Invalid inputs (such as letters, decimals, blank entries, or numbers outside 1–100) display a helpful error message without crashing and do **not** consume an attempt.
- The **best score** is tracked across replays and across multiple visits to the game within the same session.

## Word Counter Notes

- Files are opened safely using a `with open(path, encoding="utf-8")` context manager inside a `try ... except FileNotFoundError` block (plus handling for directories, decoding errors, and OS errors).
- Text is lowercased, ASCII punctuation is removed via `str.translate(str.maketrans("", "", string.punctuation))`, words are split on whitespace, and frequencies are counted with `collections.Counter`.
- Empty files are handled gracefully, reporting `0` total words, `0` unique words, and a friendly notice.
- **Observation on word frequencies:** Because no stop-word filter is applied, common English function words such as `the` (83) and `and` (38) naturally dominate the top of the frequency table alongside story keywords like `mouse`, `tortoise`, and `hare`.

## Sample Run Transcripts

### 1. Number Guessing Game Run

```text
Welcome to the Number Guessing Game & Word Counter!

=== Main Menu ===
1. Play the Number Guessing Game
2. Count words in a file
3. Quit
Choose an option (1-3): 1

=== Number Guessing Game ===
Rules: Guess a number from 1 to 100 in up to 10 attempts. Score starts at 100 and drops by 10 per wrong guess.

I have picked a secret number between 1 and 100. You have 10 attempts!
Attempt 1/10 - Enter a whole number (1-100): 50
Too high!
Attempt 2/10 - Enter a whole number (1-100): 25
Too high!
Attempt 3/10 - Enter a whole number (1-100): 12
Too high!
Attempt 4/10 - Enter a whole number (1-100): 6
Too high!
Attempt 5/10 - Enter a whole number (1-100): 3
Too low!
Attempt 6/10 - Enter a whole number (1-100): 4
Too low!
Attempt 7/10 - Enter a whole number (1-100): 5
Correct!
You guessed the number 5 in 7 attempt(s)!
Attempts used: 7/10 | Score: 40
New best score: 40!
Play again? (y/n): n

=== Main Menu ===
1. Play the Number Guessing Game
2. Count words in a file
3. Quit
Choose an option (1-3): 3
Goodbye! Thanks for using the Number Guessing Game & Word Counter.
```

### 2. Word Counter Run (`sample.txt`)

```text
Welcome to the Number Guessing Game & Word Counter!

=== Main Menu ===
1. Play the Number Guessing Game
2. Count words in a file
3. Quit
Choose an option (1-3): 2

=== Word Counter ===
Enter text file path (press Enter for 'sample.txt'): 

Word frequency report for 'sample.txt':
Total words: 809
Unique words: 369

Rank  Word           Count
--------------------------
1     the               83
2     and               38
3     a                 25
4     to                18
5     of                12
6     his               10
7     mouse             10
8     tortoise           9
9     hare               9
10    i                  9

=== Main Menu ===
1. Play the Number Guessing Game
2. Count words in a file
3. Quit
Choose an option (1-3): 3
Goodbye! Thanks for using the Number Guessing Game & Word Counter.
```

## Verification Checklist

- [x] The game never crashes on invalid guesses
- [x] Attempts and score are shown at the end
- [x] The word counter ignores case and punctuation
- [x] A missing file gives a friendly message
- [x] The menu lets you switch between tools
- [x] Code includes comments, docstrings, and clear names
- [x] Edge cases tested (`1`, `100`, invalid inputs, empty file, missing file)
