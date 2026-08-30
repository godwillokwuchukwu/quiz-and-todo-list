#!/usr/bin/env python3
"""quiz.py — A persistent command-line quiz app.

Reuses the same architecture as todo.py: a plain-data class that loads
from and saves to JSON, wrapped by an argparse CLI. Adds scoring, timing,
and randomization on top of that base pattern.

Commands:
    start     Run a quiz (optionally filtered by category, timed per question)
    report    Show score history and best score
    reset     Clear score history

Example:
    python quiz.py start
    python quiz.py start --category science --time-limit 15
    python quiz.py report
    python quiz.py reset
"""

import argparse
import json
import os
import random
import signal
import sys
import time
from datetime import datetime


class TimeoutExpired(Exception):
    """Raised when a question's time limit is exceeded."""


class QuizApp:
    """Core business logic for the quiz: question bank + score history."""

    def __init__(self, questions_file="questions.json", scores_file="scores.json"):
        self.questions_file = questions_file
        self.scores_file = scores_file
        self.questions = self._load(questions_file, default=[])
        self.scores = self._load(scores_file, default=[])

    # -- persistence -----------------------------------------------------

    def _load(self, path, default):
        """Read JSON from disk. Return `default` if the file is missing."""
        if not os.path.exists(path):
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, path, data):
        """Write JSON back to disk atomically."""
        tmp_path = f"{path}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)

    def _save_scores(self):
        self._save(self.scores_file, self.scores)

    # -- questions ---------------------------------------------------------

    def categories(self):
        """Return the sorted set of distinct categories in the bank."""
        return sorted({q.get("category", "general") for q in self.questions})

    def get_questions(self, category=None):
        """Return questions, optionally filtered by category (case-insensitive)."""
        qs = self.questions
        if category:
            qs = [q for q in qs if q.get("category", "").lower() == category.lower()]
            if not qs:
                available = ", ".join(self.categories()) or "(none loaded)"
                raise ValueError(
                    f"No questions found for category '{category}'. "
                    f"Available categories: {available}"
                )
        if not qs:
            raise ValueError(
                f"No questions available. Add questions to {self.questions_file}."
            )
        return qs

    # -- quiz session ------------------------------------------------------

    def start(self, category=None, time_limit=None, shuffle=True, ask_fn=None):
        """Run a quiz session and persist the resulting score.

        `ask_fn` is injectable for testing; defaults to `_ask_console`.
        Returns the score record that was saved.
        """
        questions = list(self.get_questions(category))
        if shuffle:
            random.shuffle(questions)

        ask_fn = ask_fn or self._ask_console
        correct_count = 0
        start_time = time.monotonic()

        for i, q in enumerate(questions, start=1):
            is_correct = ask_fn(q, i, len(questions), time_limit)
            if is_correct:
                correct_count += 1

        elapsed = round(time.monotonic() - start_time, 1)
        record = {
            "date": datetime.now().isoformat(),
            "category": category or "all",
            "score": correct_count,
            "total": len(questions),
            "duration_seconds": elapsed,
        }
        self.scores.append(record)
        self._save_scores()
        return record

    def _ask_console(self, question, index, total, time_limit):
        """Print one question, collect an answer (optionally timed), return correctness."""
        print(f"\nQuestion {index}/{total}: {question['question']}")
        for i, option in enumerate(question["options"], start=1):
            print(f"  {i}. {option}")

        answer_text = self._read_answer(time_limit)

        if answer_text is None:
            print("Time's up!")
            is_correct = False
        else:
            try:
                choice_index = int(answer_text.strip()) - 1
                selected = question["options"][choice_index]
            except (ValueError, IndexError):
                selected = None
            is_correct = selected == question["correct_answer"]

        if is_correct:
            print("Correct!")
        else:
            print(f"Incorrect. The correct answer was: {question['correct_answer']}")
        if question.get("explanation"):
            print(f"  → {question['explanation']}")
        return is_correct

    def _read_answer(self, time_limit):
        """Read a line from stdin, enforcing `time_limit` seconds if given.

        Returns the input string, or None if the time limit was exceeded.
        Timing uses SIGALRM and is only supported on Unix-like systems;
        on platforms without SIGALRM, the time limit is ignored.
        """
        if not time_limit or not hasattr(signal, "SIGALRM"):
            return input("Your answer (number): ")

        def _handler(signum, frame):
            raise TimeoutExpired()

        old_handler = signal.signal(signal.SIGALRM, _handler)
        signal.alarm(time_limit)
        try:
            return input(f"Your answer (number, {time_limit}s): ")
        except TimeoutExpired:
            return None
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)

    # -- reporting -----------------------------------------------------

    def report(self, category=None):
        """Return (history, best) for the given category, or all scores if None."""
        history = self.scores
        if category:
            history = [s for s in history if s.get("category") == category]
        best = max(history, key=lambda s: (s["score"] / max(s["total"], 1)), default=None)
        return history, best

    def reset(self):
        """Clear all score history (question bank is left untouched)."""
        self.scores = []
        self._save_scores()


def render_report(history, best):
    """Pretty-print score history and the best result."""
    if not history:
        print("No quiz attempts yet. Run: python quiz.py start")
        return
    print("Score history:")
    for s in history:
        pct = round(100 * s["score"] / max(s["total"], 1))
        print(
            f"  {s['date'][:19]}  {s['category']:<10}  "
            f"{s['score']}/{s['total']} ({pct}%)  {s['duration_seconds']}s"
        )
    if best:
        pct = round(100 * best["score"] / max(best["total"], 1))
        print(f"\nBest: {best['score']}/{best['total']} ({pct}%) in category '{best['category']}'")


def build_parser():
    """Construct the argparse command parser."""
    parser = argparse.ArgumentParser(description="Run a persistent command-line quiz.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start", help="Start a quiz")
    p_start.add_argument("--category", help="Only ask questions from this category")
    p_start.add_argument(
        "--time-limit", type=int, default=None,
        help="Seconds allowed per question (Unix only)",
    )
    p_start.add_argument(
        "--no-shuffle", action="store_true",
        help="Ask questions in file order instead of randomized",
    )

    p_report = sub.add_parser("report", help="Show score history and best score")
    p_report.add_argument("--category", help="Filter history to this category")

    sub.add_parser("reset", help="Clear score history")

    return parser


def main(argv=None):
    """Entry point: parse args and dispatch to the right action."""
    args = build_parser().parse_args(argv)
    app = QuizApp()

    try:
        if args.command == "start":
            record = app.start(
                category=args.category,
                time_limit=args.time_limit,
                shuffle=not args.no_shuffle,
            )
            pct = round(100 * record["score"] / max(record["total"], 1))
            print(f"\nFinished: {record['score']}/{record['total']} ({pct}%)")
        elif args.command == "report":
            history, best = app.report(category=args.category)
            render_report(history, best)
        elif args.command == "reset":
            app.reset()
            print("Score history cleared.")
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nQuiz cancelled.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
