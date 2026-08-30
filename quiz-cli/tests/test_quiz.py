"""test_quiz.py — Unit tests for QuizApp.

Run with:
    python -m pytest tests/ -v
"""

import json
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from quiz import QuizApp

SAMPLE_QUESTIONS = [
    {
        "question": "2 + 2?",
        "options": ["3", "4", "5"],
        "correct_answer": "4",
        "explanation": "Basic arithmetic.",
        "category": "math",
    },
    {
        "question": "Capital of France?",
        "options": ["Berlin", "Paris", "Rome"],
        "correct_answer": "Paris",
        "explanation": "Paris is the capital of France.",
        "category": "geography",
    },
    {
        "question": "3 x 3?",
        "options": ["6", "9", "12"],
        "correct_answer": "9",
        "explanation": "Basic multiplication.",
        "category": "math",
    },
]


def _tmp_path(suffix=".json"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    os.remove(path)
    return path


@pytest.fixture
def app():
    """QuizApp pre-loaded with sample questions, backed by temp files."""
    q_path = _tmp_path()
    s_path = _tmp_path()
    with open(q_path, "w", encoding="utf-8") as f:
        json.dump(SAMPLE_QUESTIONS, f)

    quiz_app = QuizApp(questions_file=q_path, scores_file=s_path)
    yield quiz_app

    for path in (q_path, s_path, f"{q_path}.tmp", f"{s_path}.tmp"):
        if os.path.exists(path):
            os.remove(path)


def all_correct_ask(question, index, total, time_limit):
    """Fake ask_fn: always answers correctly."""
    return True


def all_wrong_ask(question, index, total, time_limit):
    """Fake ask_fn: always answers incorrectly."""
    return False


class TestQuestionFiltering:
    def test_categories_lists_all(self, app):
        assert app.categories() == ["geography", "math"]

    def test_get_questions_no_filter(self, app):
        assert len(app.get_questions()) == 3

    def test_get_questions_by_category(self, app):
        qs = app.get_questions(category="math")
        assert len(qs) == 2
        assert all(q["category"] == "math" for q in qs)

    def test_get_questions_case_insensitive(self, app):
        qs = app.get_questions(category="MATH")
        assert len(qs) == 2

    def test_get_questions_unknown_category_raises(self, app):
        with pytest.raises(ValueError, match="No questions found"):
            app.get_questions(category="history")

    def test_empty_bank_raises(self):
        q_path = _tmp_path()
        s_path = _tmp_path()
        with open(q_path, "w", encoding="utf-8") as f:
            json.dump([], f)
        empty_app = QuizApp(questions_file=q_path, scores_file=s_path)
        with pytest.raises(ValueError, match="No questions available"):
            empty_app.get_questions()
        os.remove(q_path)


class TestStart:
    def test_start_all_correct(self, app):
        record = app.start(shuffle=False, ask_fn=all_correct_ask)
        assert record["score"] == 3
        assert record["total"] == 3

    def test_start_all_wrong(self, app):
        record = app.start(shuffle=False, ask_fn=all_wrong_ask)
        assert record["score"] == 0
        assert record["total"] == 3

    def test_start_filtered_by_category(self, app):
        record = app.start(category="math", shuffle=False, ask_fn=all_correct_ask)
        assert record["total"] == 2
        assert record["category"] == "math"

    def test_start_persists_score(self, app):
        app.start(shuffle=False, ask_fn=all_correct_ask)
        reloaded = QuizApp(questions_file=app.questions_file, scores_file=app.scores_file)
        assert len(reloaded.scores) == 1
        assert reloaded.scores[0]["score"] == 3

    def test_start_invalid_category_raises(self, app):
        with pytest.raises(ValueError):
            app.start(category="nope", ask_fn=all_correct_ask)


class TestReport:
    def test_report_empty(self, app):
        history, best = app.report()
        assert history == []
        assert best is None

    def test_report_returns_history(self, app):
        app.start(shuffle=False, ask_fn=all_correct_ask)
        app.start(shuffle=False, ask_fn=all_wrong_ask)
        history, best = app.report()
        assert len(history) == 2

    def test_report_best_score(self, app):
        app.start(shuffle=False, ask_fn=all_wrong_ask)
        app.start(shuffle=False, ask_fn=all_correct_ask)
        _, best = app.report()
        assert best["score"] == 3

    def test_report_filtered_by_category(self, app):
        app.start(category="math", shuffle=False, ask_fn=all_correct_ask)
        app.start(category="geography", shuffle=False, ask_fn=all_wrong_ask)
        history, _ = app.report(category="math")
        assert len(history) == 1
        assert history[0]["category"] == "math"


class TestReset:
    def test_reset_clears_scores(self, app):
        app.start(shuffle=False, ask_fn=all_correct_ask)
        app.reset()
        history, best = app.report()
        assert history == []
        assert best is None

    def test_reset_persists(self, app):
        app.start(shuffle=False, ask_fn=all_correct_ask)
        app.reset()
        reloaded = QuizApp(questions_file=app.questions_file, scores_file=app.scores_file)
        assert reloaded.scores == []

    def test_reset_does_not_touch_questions(self, app):
        app.reset()
        assert len(app.questions) == 3


class TestShuffle:
    def test_shuffle_false_preserves_order(self, app):
        seen = []

        def order_tracking_ask(question, index, total, time_limit):
            seen.append(question["question"])
            return True

        app.start(shuffle=False, ask_fn=order_tracking_ask)
        assert seen == [q["question"] for q in SAMPLE_QUESTIONS]
