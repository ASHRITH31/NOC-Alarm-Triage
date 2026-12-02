# NOC Alarm Triage

Build a local, vendor-neutral alarm correlation tool for optical and subsea
transport networks. Correlate synthetic alarms on a shared topology and
explain each incident's suspected root cause, confidence, affected services,
and suggested action.

## Stack and commands

Use Python 3.11, Streamlit, pandas, Plotly, and pytest. The project uses
synthetic data and runs without a database, external APIs, or machine learning.

- Install dependencies with `python -m pip install -r requirements.txt`.
- Run tests with `python -m pytest`.
- Once the UI stage is implemented, launch it with `streamlit run app.py`.

## Code conventions

Use descriptive names, type hints on public functions, and straightforward
data structures. Keep topology and correlation logic independent of Streamlit.
Keep correlation pure and deterministic and seed the synthetic generator.
Keep secrets and personal data out of the repository.

## Working rules

- Propose a short plan for each stage and wait for approval before editing code.
- Make small commits with clear messages, one per meaningful step. Run pytest
  before every commit and show the diff for the main commits.
- After each stage, append an entry to `docs/evidence/log.md` with the stage,
  date, request, model, reasoning effort, rationale, outcome, and commit hash.
  Ask the user for the model or effort if unavailable. Never guess either.
- Report real results. If a test fails, fix the implementation unless the
  test expectation is clearly wrong.
- Push each commit to `origin main`. If a push fails due to credentials,
  stop and tell the user so they can push from GitHub Desktop. Do not retry
  in a loop. Do not use the `gh` CLI.
