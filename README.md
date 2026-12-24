# DevEnv Auditor
A small command-line tool that inspects your Python development environment and and prints a readable report. It only reads information and never changes your environement.

## What it reports (v0.1)

- The Python executable, version and implementation (CPython, PyPy, ...)
- The operating system and machine architecture
- Whether a virtual environment (venv or conda) is active, plus a warning when `VIRTUAL_ENV` points to an environment the running interpreter doesn't belong to 
- Whether pip is installed for the running interpreter
- Whether Git is available
- Whether the optional package manger uv, Poetry, Conda, Pipenv and PDM are on `PATH`
- `PATH` entries, flagging directories that are missing or cannot be accessed

The report describes the interpreter that runs DevEnv Auditor. Run it from the environment you want to inspect.


## Requirements:

Python 3.11 or later. There are no runtime dependencies.

## Development setup

The project uses [uv](https://docs.astral.sh/uv/) for development:

```sh
uv sync
uv run dev-env-auditor
uv run dev-env-auditor --show-path
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Without uv, a regular virtual environment works too:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e .
dev-env-auditor
```

## platform support

Development and testing currently happen on Linux (WSl). Windows and macOS are targets but have not been verified yet.
