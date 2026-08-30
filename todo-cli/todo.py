#!/usr/bin/env python3
"""todo.py — A persistent command-line to-do list manager.

Commands:
    add       Add a new task
    list      Show all tasks
    done      Mark a task as complete
    delete    Remove a task
    reset     Clear all tasks

Example:
    python todo.py add "Pay invoice"
    python todo.py list
    python todo.py done 1
"""

import argparse
import json
import os
import sys
from datetime import datetime


class TodoApp:
    """Core business logic for the to-do list."""

    def __init__(self, data_file="tasks.json"):
        self.data_file = data_file
        self.tasks = self._load()

    def _load(self):
        """Read tasks from disk. Return empty list if file missing."""
        if not os.path.exists(self.data_file):
            return []
        with open(self.data_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self):
        """Write tasks back to disk atomically."""
        tmp_file = f"{self.data_file}.tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, indent=2, ensure_ascii=False)
        os.replace(tmp_file, self.data_file)

    def add(self, title):
        """Create a task and persist it."""
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        task = {
            "id": self._next_id(),
            "title": title.strip(),
            "done": False,
            "created_at": datetime.now().isoformat(),
        }
        self.tasks.append(task)
        self._save()
        return task

    def _next_id(self):
        """Return the next available task id."""
        return max((t["id"] for t in self.tasks), default=0) + 1

    def list(self):
        """Return all tasks, incomplete first."""
        return sorted(self.tasks, key=lambda t: (t["done"], t["id"]))

    def complete(self, task_id):
        """Mark a task done. Raise error if not found."""
        for task in self.tasks:
            if task["id"] == task_id:
                task["done"] = True
                self._save()
                return task
        raise ValueError(f"No task found with id {task_id}")

    def delete(self, task_id):
        """Remove a task. Raise error if not found."""
        for task in self.tasks:
            if task["id"] == task_id:
                self.tasks.remove(task)
                self._save()
                return task
        raise ValueError(f"No task found with id {task_id}")

    def reset(self):
        """Remove all tasks."""
        self.tasks = []
        self._save()


def render(tasks):
    """Pretty-print the task list to the console."""
    if not tasks:
        print("No tasks. Add one with: python todo.py add \"your task\"")
        return
    for task in tasks:
        status = "[x]" if task["done"] else "[ ]"
        print(f"{status} {task['id']:>3}. {task['title']}")


def build_parser():
    """Construct the argparse command parser."""
    parser = argparse.ArgumentParser(description="Manage your to-do list.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="Show all tasks")
    sub.add_parser("reset", help="Delete all tasks")

    p_add = sub.add_parser("add", help="Add a task")
    p_add.add_argument("title", help="Task description")

    p_done = sub.add_parser("done", help="Mark a task complete")
    p_done.add_argument("id", type=int, help="Task id")

    p_del = sub.add_parser("delete", help="Delete a task")
    p_del.add_argument("id", type=int, help="Task id")

    return parser


def main(argv=None):
    """Entry point: parse args and dispatch to the right action."""
    args = build_parser().parse_args(argv)
    app = TodoApp()

    try:
        if args.command == "add":
            app.add(args.title)
            print(f"Added: {args.title}")
        elif args.command == "list":
            render(app.list())
        elif args.command == "done":
            task = app.complete(args.id)
            print(f"Completed: {task['title']}")
        elif args.command == "delete":
            task = app.delete(args.id)
            print(f"Deleted: {task['title']}")
        elif args.command == "reset":
            app.reset()
            print("All tasks cleared.")
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
