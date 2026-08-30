# CLI Portfolio

Two small, dependency-free command-line tools sharing one architecture:
load structured records from a JSON file, act on them, save them back —
wrapped in a clean `argparse` interface with proper error handling and
exit codes.

| Project | What it does | Adds on top of the base pattern |
|---|---|---|
| [`todo-cli/`](todo-cli/) | Persistent task manager: add, list, complete, delete, reset | The base load/save/argparse pattern |
| [`quiz-cli/`](quiz-cli/) | Persistent quiz runner: timed, categorized, scored | Scoring, randomization, per-question timing |

`quiz-cli` deliberately reuses `todo-cli`'s `_load`/`_save` persistence
pattern, extended with business logic — the same way a real product
evolves from "store some records" to "make decisions about the records."

## Structure

```
cli-portfolio/
├── todo-cli/
│   ├── todo.py
│   ├── tests/test_todo.py
│   ├── README.md
│   └── requirements.txt
├── quiz-cli/
│   ├── quiz.py
│   ├── questions.json
│   ├── tests/test_quiz.py
│   ├── README.md
│   └── requirements.txt
└── README.md          # you are here
```

Each project is self-contained with its own README, tests, and
`requirements.txt` — `cd` into either one and follow its README to run
it.

## Quick start

```bash
# To-do list
cd todo-cli
python todo.py add "Ship the portfolio"
python todo.py list

# Quiz
cd ../quiz-cli
python quiz.py start --category python
```

## Running tests

```bash
cd todo-cli && python -m pytest tests/ -v && cd ..
cd quiz-cli && python -m pytest tests/ -v && cd ..
```

38 tests total (19 per project), all passing.
