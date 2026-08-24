# Programming Quantum Computers — Chapter Quiz (Personal Study Tool)

A local-only app with 4-choice quizzes covering four chapters — `Teleportation`,
`One Qubit`, `Multi Qubit`, and `Arithmetic` — 30 questions each (120 total).
Not intended for distribution.

## Setup

```bash
cd quiz_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python3 app.py
```

Open http://127.0.0.1:5001 in your browser.

## Usage

- On the home screen, pick a chapter (or all chapters combined) to start the quiz. Question order is fixed each time (some questions refer to the result of a previous one).
- Click an option to answer. Correctness and an explanation are shown immediately.
- Wrong answers are automatically logged to `quiz.db` (SQLite).
- Use "Mistake History" in the header to review the questions you've gotten wrong most often (it can also be cleared).
- Switch between Japanese / English / Thai from the top-right of the header. Question text, options, explanations, and the UI all display in the selected language.

## Data layout

- `data/ch1.yaml` – `data/ch4.yaml`: question data (YAML). 30 questions each, with `ja`/`en`/`th` translations.
- `static/images/ch1-4/`: figures extracted from the textbook PDF.
- `quiz.db`: SQLite database auto-generated at runtime (wrong-answer log). Excluded via `.gitignore`.

<img width="826" height="617" alt="image" src="https://github.com/user-attachments/assets/edda2895-bfcf-4656-9a05-6bfe7715d45f" />

