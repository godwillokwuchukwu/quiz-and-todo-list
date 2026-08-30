"""test_todo.py — Unit tests for TodoApp.

Run with:
    python -m pytest tests/ -v
"""

import json
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from todo import TodoApp


@pytest.fixture
def app():
    """Provide a TodoApp backed by a temp file, cleaned up after the test."""
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.remove(path)  # start with no file, so TodoApp sees an empty list
    todo_app = TodoApp(data_file=path)
    yield todo_app
    if os.path.exists(path):
        os.remove(path)
    tmp = f"{path}.tmp"
    if os.path.exists(tmp):
        os.remove(tmp)


class TestAdd:
    def test_add_creates_task(self, app):
        task = app.add("Buy milk")
        assert task["title"] == "Buy milk"
        assert task["done"] is False
        assert task["id"] == 1

    def test_add_persists_to_disk(self, app):
        app.add("Buy milk")
        with open(app.data_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["title"] == "Buy milk"

    def test_add_increments_id(self, app):
        app.add("Task 1")
        task2 = app.add("Task 2")
        assert task2["id"] == 2

    def test_add_empty_title_raises(self, app):
        with pytest.raises(ValueError):
            app.add("")

    def test_add_whitespace_only_title_raises(self, app):
        with pytest.raises(ValueError):
            app.add("   ")

    def test_add_strips_whitespace(self, app):
        task = app.add("  Buy milk  ")
        assert task["title"] == "Buy milk"


class TestList:
    def test_list_empty(self, app):
        assert app.list() == []

    def test_list_incomplete_first(self, app):
        app.add("Task 1")
        t2 = app.add("Task 2")
        app.complete(t2["id"])
        app.add("Task 3")
        tasks = app.list()
        assert [t["done"] for t in tasks] == [False, False, True]

    def test_list_sorted_by_id_within_group(self, app):
        app.add("Task 1")
        app.add("Task 2")
        tasks = app.list()
        assert [t["id"] for t in tasks] == [1, 2]


class TestComplete:
    def test_complete_marks_done(self, app):
        task = app.add("Task 1")
        completed = app.complete(task["id"])
        assert completed["done"] is True

    def test_complete_invalid_id_raises(self, app):
        with pytest.raises(ValueError, match="No task found"):
            app.complete(999)

    def test_complete_persists(self, app):
        task = app.add("Task 1")
        app.complete(task["id"])
        reloaded = TodoApp(data_file=app.data_file)
        assert reloaded.tasks[0]["done"] is True


class TestDelete:
    def test_delete_removes_task(self, app):
        task = app.add("Task 1")
        app.delete(task["id"])
        assert app.list() == []

    def test_delete_invalid_id_raises(self, app):
        with pytest.raises(ValueError, match="No task found"):
            app.delete(999)

    def test_delete_persists(self, app):
        task = app.add("Task 1")
        app.delete(task["id"])
        reloaded = TodoApp(data_file=app.data_file)
        assert reloaded.tasks == []


class TestReset:
    def test_reset_clears_all_tasks(self, app):
        app.add("Task 1")
        app.add("Task 2")
        app.reset()
        assert app.list() == []

    def test_reset_persists(self, app):
        app.add("Task 1")
        app.reset()
        reloaded = TodoApp(data_file=app.data_file)
        assert reloaded.tasks == []


class TestPersistenceAcrossInstances:
    def test_new_instance_loads_existing_data(self, app):
        app.add("Task 1")
        app.add("Task 2")
        reloaded = TodoApp(data_file=app.data_file)
        assert len(reloaded.tasks) == 2

    def test_missing_file_returns_empty_list(self):
        app = TodoApp(data_file="/tmp/definitely_does_not_exist_todo.json")
        assert app.tasks == []
