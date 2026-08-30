# Persistent Quiz CLI

A command-line quiz runner that scores you, times your answers, and
remembers your history — built on the exact same load/save/argparse
pattern as [todo-cli](../todo-cli), extended with scoring, timing, and
randomization logic.

## What it does

`quiz.py` reads a bank of multiple-choice questions from `questions.json`
and lets you:

- **`start`** — take a quiz, optionally filtered by `--category` and
  timed per-question with `--time-limit`
- **`report`** — view your score history and your best result
- **`reset`** — clear score history (the question bank is untouched)

Questions are shuffled by default; scores (date, category, score/total,
duration) are appended to `scores.json` after every attempt.

```
$ python quiz.py start --category python

Question 1/2: What data structure does Python's `list.append()` operate on?
  1. Array
  2. Linked list
  3. Dynamic array
  4. Tree
Your answer (number): 3
Correct!
  → CPython lists are implemented as dynamic (resizable) arrays.

Question 2/2: Which keyword creates a generator function in Python?
  1. return
  2. yield
  3. async
  4. lambda
Your answer (number): 2
Correct!
  → A function containing `yield` becomes a generator when called.

Finished: 2/2 (100%)

$ python quiz.py report
Score history:
  2026-08-30T08:48:48  python      2/2 (100%)  4.1s

Best: 2/2 (100%) in category 'python'
```

## Why it matters

This is the same problem shape as the to-do app — "persist small
structured records between CLI runs, reliably" — but pushed one step
further: the app now has to make decisions (scoring, ordering, timing)
instead of just storing and retrieving. That's a realistic next step for
almost any CLI tool: once persistence works, the next request is usually
"now add logic on top of the data." Reusing `_load`/`_save` here instead
of reinventing them is the same instinct that keeps real codebases
consistent as they grow.

## Installation

Requires Python 3.7+ (standard library only to run the app).

```bash
cd quiz-cli
pip install -r requirements.txt   # only needed to run the test suite
```

## Usage

```bash
python quiz.py start                          # full quiz, shuffled
python quiz.py start --category python         # only "python" questions
python quiz.py start --time-limit 15           # 15s per question (Unix only)
python quiz.py start --no-shuffle               # ask in file order
python quiz.py report                          # full score history + best
python quiz.py report --category python         # history for one category
python quiz.py reset                           # clear score history
python quiz.py --help                          # help for any command, e.g.
python quiz.py start --help                     #   `python quiz.py <command> --help`
```

### Question bank format (`questions.json`)

```json
[
  {
    "question": "What does JSON stand for?",
    "options": ["Java Standard Object Notation", "JavaScript Object Notation"],
    "correct_answer": "JavaScript Object Notation",
    "explanation": "JSON originated from JavaScript's object literal syntax.",
    "category": "general"
  }
]
```

`correct_answer` must exactly match one of the strings in `options`. Add
as many questions/categories as you like — `start --category <name>`
filters case-insensitively.

## Error handling

Invalid or empty categories fail gracefully instead of crashing:

```bash
$ python quiz.py start --category nonsense
Error: No questions found for category 'nonsense'. Available categories: general, python, science
$ echo $?
1
```

## Timing (`--time-limit`)

Per-question timing uses `SIGALRM`, which is Unix-only (Linux/macOS). On
platforms without it (e.g. native Windows), `--time-limit` is silently
ignored rather than crashing — the quiz still runs untimed.

## Running tests

```bash
python -m pytest tests/ -v
```

The suite drives `QuizApp` directly with an injectable `ask_fn`, so tests
don't need real stdin input or real waiting — they simulate correct/
incorrect answers and assert on scoring, filtering, persistence, and
reset behavior.

## Project structure

```
quiz-cli/
├── quiz.py             # CLI application (QuizApp class + argparse wiring)
├── questions.json       # question bank (source data — commit this)
├── scores.json           # runtime data (gitignored)
├── tests/
│   └── test_quiz.py     # pytest suite
├── README.md
└── requirements.txt
```

## Roadmap / possible extensions

- **Difficulty levels** — `--difficulty easy|medium|hard`, weighted scoring
- **Streak bonuses** — extra points for consecutive correct answers
- **Multiple question types** — true/false, fill-in-the-blank
- **Export** — `report --export csv` for spreadsheet analysis
- **Leaderboard** — multi-user high scores keyed by name

## License

MIT (or your license of choice) — update this section as needed.
