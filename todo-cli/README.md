# Persistent To-Do CLI

A lightweight, dependency-free command-line task manager that keeps your
to-do list safe on disk between runs — no server, no database, no setup
beyond Python itself.

## What it does

`todo.py` lets you manage a to-do list entirely from the terminal:

- **`add`** — create a new task
- **`list`** — view all tasks, incomplete ones shown first
- **`done`** — mark a task as complete
- **`delete`** — remove a task
- **`reset`** — clear the entire list

Every task gets an auto-incrementing id and a creation timestamp, and the
full list is persisted to a JSON file (`tasks.json` by default) after every
change, so nothing is lost if you close the terminal or restart your
machine.

```
$ python todo.py add "Pay invoice"
Added: Pay invoice

$ python todo.py add "Write README"
Added: Write README

$ python todo.py list
[ ]   1. Pay invoice
[ ]   2. Write README

$ python todo.py done 1
Completed: Pay invoice

$ python todo.py list
[ ]   2. Write README
[x]   1. Pay invoice
```

## Why it matters

Most task-tracking starts as a sticky note or a scratch text file — fine
until you need structure: unique ids, completion state, ordering, or a
history you can trust. This project solves that small but real business
problem: **give a single user (or a script) a reliable, scriptable place
to track work, with zero infrastructure.**

Because it's just a Python file and a JSON blob, it's trivial to:

- Drop into any existing shell workflow or `Makefile`
- Wrap in a cron job or CI step (e.g., auto-log a task on deploy)
- Extend into project-specific tooling without adopting a SaaS tool
- Use as a reference architecture for other CLI tools — the same
  `TodoApp` load/save/id pattern powers the Quiz CLI extension below

It also intentionally mirrors the shape of production CLI tools: a clean
separation between business logic (`TodoApp`), presentation (`render`),
and interface (`argparse`), with proper exit codes and error handling —
so it's a solid teaching example, not just a toy script.

## Installation

Requires Python 3.7+ (uses only the standard library — no dependencies
needed to run the app itself).

```bash
git clone <this-repo-url>
cd todo-cli
```

That's it — no `pip install` required to use `todo.py`. If you want to run
the test suite, install the dev dependency:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python todo.py add "Task description"   # Add a task
python todo.py list                     # Show all tasks
python todo.py done <id>                # Mark a task complete
python todo.py delete <id>              # Remove a task
python todo.py reset                    # Clear all tasks
python todo.py --help                   # Help for any command, e.g.
python todo.py add --help               #   `python todo.py <command> --help`
```

Tasks are stored in `tasks.json` in the current working directory. This
file is created automatically on first use and should be added to
`.gitignore` (it's runtime data, not source).

## Error handling

Invalid task ids fail gracefully with a clear message and a non-zero exit
code, rather than a stack trace:

```bash
$ python todo.py done 99
Error: No task found with id 99
$ echo $?
1
```

## Running tests

```bash
python -m pytest tests/ -v
```

The suite covers task creation, sorting, completion, deletion, reset,
input validation, and persistence across separate `TodoApp` instances
(simulating separate CLI invocations).

## Project structure

```
todo-cli/
├── todo.py             # CLI application (TodoApp class + argparse wiring)
├── tasks.json           # runtime data (gitignored)
├── tests/
│   └── test_todo.py     # pytest suite
├── README.md
└── requirements.txt
```

## Roadmap / possible extensions

- **Due dates & priorities** — add `--due` and `--priority` flags to `add`,
  sort `list` by urgency
- **Categories/tags** — `--category work`, filterable in `list`
- **`search`** — full-text search across task titles
- **Quiz CLI** — a sibling project reusing this same
  load/save/argparse/error-handling pattern, adding scoring, timed
  questions, and randomized ordering (see `ROADMAP.md` if present, or the
  project brief for the full spec)

## License

MIT (or your license of choice) — update this section as needed.
