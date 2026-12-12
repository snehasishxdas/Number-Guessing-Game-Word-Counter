"""Automated unit and integration tests for Number Guessing Game & Word Counter."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import main


def make_io(inputs: list[str]):
    """Create deterministic input_fn and output_fn helpers for CLI testing."""
    iterator = iter(inputs)
    outputs: list[str] = []

    def fake_input(prompt: str) -> str:
        outputs.append(prompt)
        try:
            return next(iterator)
        except StopIteration as exc:
            raise EOFError("End of simulated inputs") from exc

    def fake_output(message: str) -> None:
        outputs.append(message)

    return fake_input, fake_output, outputs


class TestGuessingGame(unittest.TestCase):
    """Tests for game rules, input validation, scoring, and edge cases."""

    def test_calculate_score_rules(self) -> None:
        self.assertEqual(main.calculate_score(1, won=True), 100)
        self.assertEqual(main.calculate_score(2, won=True), 90)
        self.assertEqual(main.calculate_score(5, won=True), 60)
        self.assertEqual(main.calculate_score(10, won=True), 10)
        self.assertEqual(main.calculate_score(10, won=False), 0)

    def test_evaluate_guess(self) -> None:
        self.assertEqual(main.evaluate_guess(25, 50), "Too low!")
        self.assertEqual(main.evaluate_guess(75, 50), "Too high!")
        self.assertEqual(main.evaluate_guess(50, 50), "Correct!")

    def test_edge_case_guess_1_and_100(self) -> None:
        # Lower bound: secret is 1, guessed immediately
        in_fn, out_fn, out_log = make_io(["1"])
        result_low = main.play_guessing_round(secret_number=1, input_fn=in_fn, output_fn=out_fn)
        self.assertEqual(result_low, (100, 1, True))
        self.assertTrue(any("Correct!" in line for line in out_log))

        # Upper bound: secret is 100, guessed immediately
        in_fn, out_fn, out_log = make_io(["100"])
        result_high = main.play_guessing_round(secret_number=100, input_fn=in_fn, output_fn=out_fn)
        self.assertEqual(result_high, (100, 1, True))
        self.assertTrue(any("Correct!" in line for line in out_log))

    def test_invalid_and_out_of_range_guesses_do_not_consume_attempts(self) -> None:
        in_fn, out_fn, out_log = make_io(["abc", "", "3.14", "0", "101", "20", "60", "42"])
        result = main.play_guessing_round(secret_number=42, input_fn=in_fn, output_fn=out_fn)
        self.assertEqual(result, (80, 3, True))
        joined = "\n".join(out_log)
        self.assertIn("Invalid input", joined)
        self.assertIn("Out of range", joined)
        self.assertIn("Too low!", joined)
        self.assertIn("Too high!", joined)
        self.assertIn("Correct!", joined)

    def test_loss_after_max_attempts(self) -> None:
        wrong_guesses = ["10"] * main.MAX_ATTEMPTS
        in_fn, out_fn, out_log = make_io(wrong_guesses)
        result = main.play_guessing_round(secret_number=99, input_fn=in_fn, output_fn=out_fn)
        self.assertEqual(result, (0, main.MAX_ATTEMPTS, False))
        joined = "\n".join(out_log)
        self.assertIn("Out of attempts! The secret number was 99.", joined)
        self.assertIn("Score: 0", joined)

    def test_replay_and_best_score_tracking(self) -> None:
        # Round 1: secret=50, guesses 25 -> 50 (score 90)
        # Replay: yes
        # Round 2: secret=70, guesses 10 -> 20 -> 70 (score 80, best stays 90)
        # Replay: no
        in_fn, out_fn, out_log = make_io(["25", "50", "maybe", "y", "10", "20", "70", "n"])
        with patch("main.random.randint", side_effect=[50, 70]):
            best = main.run_guessing_game(best_score=0, input_fn=in_fn, output_fn=out_fn)

        self.assertEqual(best, 90)
        joined = "\n".join(out_log)
        self.assertIn("New best score: 90!", joined)
        self.assertIn("Best score so far: 90", joined)


class TestWordCounter(unittest.TestCase):
    """Tests for file reading, normalization, frequency counting, and edge cases."""

    def test_clean_and_tokenize_ignores_case_and_punctuation(self) -> None:
        sample = "Hello, world! HELLO... Python? 'python' -- World;"
        tokens = main.clean_and_tokenize(sample)
        self.assertEqual(tokens, ["hello", "world", "hello", "python", "python", "world"])

    def test_missing_file_returns_none_with_friendly_message(self) -> None:
        messages: list[str] = []
        result = main.count_words("definitely_missing_file_12345.txt", output_fn=messages.append)
        self.assertIsNone(result)
        self.assertTrue(any("File not found:" in msg for msg in messages))

    def test_empty_file_edge_case(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            empty_path = Path(tmp_dir) / "empty.txt"
            empty_path.write_text("", encoding="utf-8")

            counts = main.count_words(empty_path)
            self.assertIsNotNone(counts)
            assert counts is not None
            self.assertEqual(sum(counts.values()), 0)
            self.assertEqual(len(counts), 0)

            report = "\n".join(main.format_word_report(counts))
            self.assertIn("Total words: 0", report)
            self.assertIn("Unique words: 0", report)
            self.assertIn("No words found", report)

    def test_sample_txt_word_count_and_top_words(self) -> None:
        sample_path = Path(__file__).parent / "sample.txt"
        counts = main.count_words(sample_path)
        self.assertIsNotNone(counts)
        assert counts is not None
        self.assertGreater(sum(counts.values()), 300)
        self.assertGreater(len(counts), 100)
        # Common English words should appear in the top words of the stories
        top_10_words = [word for word, _ in counts.most_common(10)]
        self.assertIn("the", top_10_words)
        self.assertIn("and", top_10_words)

        report = main.format_word_report(counts)
        self.assertTrue(report[0].startswith("Total words:"))
        self.assertTrue(report[1].startswith("Unique words:"))
        # 2 summary lines + blank line + header + divider + 10 top words = 15 lines
        self.assertEqual(len(report), 15)


class TestMainMenu(unittest.TestCase):
    """Integration test for switching tools via the start menu."""

    def test_menu_switches_between_tools_and_quits(self) -> None:
        sample_path = str(Path(__file__).parent / "sample.txt")
        # Invalid menu choice -> Word Counter on sample.txt -> Game (win on 1st guess) -> Quit
        inputs = ["9", "2", sample_path, "1", "77", "n", "3"]
        in_fn, out_fn, out_log = make_io(inputs)

        with patch("main.random.randint", return_value=77):
            main.main(input_fn=in_fn, output_fn=out_fn)

        joined = "\n".join(out_log)
        self.assertIn("Invalid choice. Please enter 1, 2, or 3.", joined)
        self.assertIn("=== Word Counter ===", joined)
        self.assertIn("Total words:", joined)
        self.assertIn("=== Number Guessing Game ===", joined)
        self.assertIn("New best score: 100!", joined)
        self.assertIn("Goodbye!", joined)


if __name__ == "__main__":
    unittest.main()
