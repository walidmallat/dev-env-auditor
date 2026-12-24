# AGENTS.md

## 1. Project overview

**DevEnv Auditor** is a lightweight, cross-platform Python command-line application that inspects a developer's Python environment and reports useful information about its configuration and available tools.

The long-term goal is to help developers understand their environment, identify missing tools or configuration issues, and produce clear audit reports.

### Main objectives

- Inspect the active Python interpreter and version.
- Identify the operating system and active virtual environment.
- Check whether common commands and tools are available.
- Detect Python project configuration and dependency managers in later versions.
- Produce clear reports that can eventually be used locally and in CI/CD.

### Core principles

- Lightweight and easy to use.
- Cross-platform by design.
- Read-only: auditing must not silently modify the user's environment.
- Independent of any particular Python package manager.
- Simple to maintain, test, and extend.

The application must not require `uv`, Nix, Poetry, Conda, Pipenv, or PDM to be installed at runtime. It may detect these tools when they are available, but they are not mandatory application dependencies.

---

## 2. Coding style: write natural, human-maintained code

Write code that looks like it was carefully written and maintained by a practical software developer—not code that feels mechanically generated.

This means prioritizing clarity, sound engineering decisions, and consistency with the existing project over impressive-looking abstractions or excessive comments.

### Expectations

- Prefer straightforward functions for straightforward tasks.
- Do not introduce classes unless the problem genuinely benefits from state or object-oriented design.
- Avoid unnecessary layers, wrappers, factories, managers, registries, and generic frameworks.
- Do not create helper functions that merely rename a single obvious expression.
- Use clear, specific names that communicate intent.
- Keep functions focused and reasonably small, without splitting simple logic into too many fragments.
- Write comments only when they explain a non-obvious reason or decision. Do not comment every line.
- Add docstrings where they help someone understand a public function, module, or non-obvious behavior.
- Use type hints where they improve readability or make interfaces clearer.
- Follow normal Python conventions and PEP 8.
- Handle errors deliberately; do not add broad `try/except` blocks that hide problems.
- Prefer the standard library when it is sufficient.
- Avoid clever one-liners when ordinary code is easier to read.
- Avoid unnecessary defensive code for situations that cannot reasonably occur.
- Do not add dependencies, features, or configuration options without a concrete need.

### Do not

- Generate boilerplate simply to make the project look more complete.
- Add abstractions for hypothetical future requirements.
- Repeat the same information in comments, docstrings, and code.
- Use vague names such as `data`, `manager`, `processor`, or `handler` when a more precise name is available.
- Rewrite working code just to make it stylistically different.
- sacrifice correctness, readability, or maintainability in an attempt to make code appear "human".

The objective is professional, ordinary, maintainable code—not code that imitates a particular person or deliberately conceals how it was produced.

---

## 3. Target project structure

The following is the agreed long-term target structure:

```text
dev-env-auditor/
├── src/
│   └── dev_env_auditor/
│       ├── __init__.py
│       ├── cli.py
│       ├── checks/
│       │   ├── __init__.py
│       │   ├── environment.py
│       │   ├── configuration.py
│       │   ├── dependencies.py
│       │   └── quality.py
│       └── reports/
│           ├── __init__.py
│           ├── terminal.py
│           ├── json_report.py
│           ├── markdown.py
│           └── html.py
├── tests/
│   ├── test_environment.py
│   ├── test_configuration.py
│   ├── test_dependencies.py
│   └── test_reports.py
├── docs/
├── .github/
│   └── workflows/
│       └── tests.yml
├── .gitlab-ci.yml
├── .gitignore
├── .python-version
├── flake.nix
├── justfile
├── pyproject.toml
├── README.md
└── LICENSE
```

### Responsibilities

- `src/dev_env_auditor/__init__.py`: package-level information, including the version when appropriate.
- `src/dev_env_auditor/cli.py`: command-line interface, argument parsing, commands, and coordination.
- `checks/environment.py`: interpreter, Python version and implementation, operating system, virtual environment, PATH, and executable checks.
- `checks/configuration.py`: project configuration file discovery and basic validation.
- `checks/dependencies.py`: package manager and development dependency detection.
- `checks/quality.py`: code-quality and security tool detection.
- `reports/terminal.py`: readable terminal output.
- `reports/json_report.py`: JSON report generation.
- `reports/markdown.py`: Markdown report generation.
- `reports/html.py`: HTML report generation.
- `tests/`: automated tests, organized by the behavior being tested.
- `docs/`: user guides and technical documentation.
- `.github/workflows/tests.yml`: GitHub Actions workflow.
- `.gitlab-ci.yml`: GitLab CI/CD pipeline.
- `flake.nix`: reproducible development environment using Nix.
- `justfile`: common development commands.
- `pyproject.toml`: project metadata, dependencies, build configuration, and development tool configuration.
- `.python-version`: preferred Python version for development.
- `README.md`: project overview, installation, usage, and supported features.
- `.gitignore`: files that should not be tracked by Git.
- `LICENSE`: project license.

**Important:** this is a target structure, not a checklist of files to create immediately. Add files only when the current task requires them. For example, the first version does not need configuration, dependency, quality, or non-terminal report modules.

Do not add, remove, rename, or reorganize project files without a clear reason. If a structural change is genuinely useful, explain why before making it.

---

## 4. Technology and development environment

### Application

- Python 3.11 or later.
- Python standard library wherever practical.
- A lightweight CLI implementation.
- Cross-platform APIs and behavior.

### Development tools

- `uv` for Python development dependency and project management.
- Nix for a reproducible development environment.
- `just` for common development tasks.
- `pytest` for automated tests.
- Ruff for linting and formatting.
- Git and GitHub for version control.

### CI/CD and documentation

- GitHub Actions.
- GitLab CI/CD.
- Markdown documentation.
- Sphinx when the documentation needs justify it.

`uv` and Nix are tools used to develop DevEnv Auditor. They must not become mandatory runtime requirements for people using the application.

---

## 5. Cross-platform requirements

The long-term target platforms are:

- Linux
- Windows
- macOS

Implementation guidelines:

- Prefer standard-library APIs that work across platforms.
- Use `pathlib` for filesystem paths.
- Avoid hardcoded paths and assumptions about shell behavior.
- Account for differences between Windows and Unix-like systems.
- Check whether an external executable exists before trying to run it.
- Handle missing commands, permission errors, and unsupported behavior gracefully.
- Avoid shell commands when a direct Python API is suitable.

Development may initially happen in WSL/Linux. Do not claim that a platform is supported or tested until the relevant behavior has actually been verified on it.

---

## 6. Product roadmap

The roadmap describes the intended evolution of the product.

### V0.1 — Core CLI

- CLI entry point.
- Python interpreter and version detection.
- Python implementation detection.
- Operating system detection.
- Virtual environment detection.
- Basic PATH and executable availability checks.
- Basic pip and Git detection.
- Basic detection of optional package managers where practical.
- Human-readable terminal report.
- Initial automated tests.

### V0.2 — Project configuration

- Detect `pyproject.toml`.
- Detect `requirements.txt`.
- Detect `setup.cfg` and `setup.py`.
- Discover common lock files.
- Add basic project configuration checks.

### V0.3 — Dependency managers

Detect and inspect common Python dependency managers:

- pip
- uv
- Poetry
- Conda
- Pipenv
- PDM

### V0.4 — Quality and security tools

- Detect pytest.
- Detect Ruff.
- Detect Bandit.
- Add basic quality and security configuration checks.

### V0.5 — Reporting and CI/CD

- JSON reports.
- Markdown reports.
- HTML reports.
- GitHub Actions integration.
- GitLab CI/CD integration.

### V1.0 — Stabilization and release preparation

- Cross-platform validation.
- Improved error handling.
- User and technical documentation.
- Packaging and installation validation.
- Final automated tests.
- PyPI publication preparation.

---

## 7. Scope and version discipline

**Never implement the entire roadmap unless the user explicitly asks for it.**

The current task and the version named by the user define the scope.

- When asked to work on V0.1, implement V0.1 only.
- Do not start V0.2 or later features automatically.
- Do not create empty or placeholder modules for future versions.
- Do not add speculative features because they might be useful later.
- Keep future extensibility in mind without building infrastructure prematurely.

If a request is ambiguous about scope, ask one concise clarification before making substantial changes.

---

## 8. Testing

Use `pytest`.

Tests should:

- Verify observable behavior, not implementation details unnecessarily.
- Cover normal cases and meaningful edge cases.
- Be independent and repeatable.
- Avoid relying on the developer's actual machine configuration.
- Use `tmp_path` for temporary filesystem structures.
- Use `monkeypatch` to control environment variables, PATH, and platform-dependent behavior where appropriate.
- Avoid network access unless a task specifically requires it.

Do not change correct application behavior merely to make a test pass. Investigate whether the test or implementation is wrong.

---

## 9. Quality checks

Use Ruff for linting and formatting when configured.

Before considering a task complete:

1. Review the changes.
2. Run the relevant tests.
3. Run the configured Ruff checks.
4. Resolve issues introduced by the changes.
5. Report any checks that could not be run.

Never say that tests, linting, or commands passed unless they were actually executed and passed. Distinguish clearly between checks that were run, checks that failed, and checks that were not run.

---

## 10. Development workflow

For each task:

1. Inspect the repository and the relevant existing files.
2. Read these instructions and any more specific instructions that apply.
3. Confirm the requested version and scope.
4. Briefly outline the implementation approach when the task involves multiple files or meaningful design choices.
5. Modify only the files needed for the task.
6. Follow the existing structure and coding style.
7. Add or update tests when appropriate.
8. Run relevant tests and quality checks.
9. Review the final diff for unrelated changes.
10. Summarize what changed and any remaining limitations.

Preserve existing useful work. Do not replace entire files when a focused edit is sufficient.

Do not commit, push, publish a release, or change repository visibility unless the user explicitly asks.

---

## 11. Working with the user

The user wants to understand the engineering decisions, not just receive code.

- Explain important choices in clear, practical language.
- Explain unfamiliar Python concepts when they are relevant.
- Mention meaningful trade-offs without turning every task into a tutorial.
- Identify which files were created or modified and why.
- Keep explanations concise and avoid unnecessary theory.
- Do not assume that the user already knows every tool or concept.

When several approaches are reasonable, choose the simplest maintainable one and briefly explain the choice.

---

## 12. Security and repository hygiene

- Never hardcode credentials, passwords, API keys, or tokens.
- Do not include confidential professional or customer information.
- Use anonymized examples and test data.
- Keep virtual environments, caches, build outputs, and temporary files out of Git.
- Update `.gitignore` when new generated files need to be excluded.
- Do not run destructive commands or modify system configuration without explicit approval.
- Keep audit operations read-only.

Any future feature that repairs or changes the user's environment must be clearly separated from read-only auditing and must require explicit user action.

---

## Guiding principle

Build DevEnv Auditor one useful, tested step at a time.

Favor correctness, simplicity, portability, readability, and maintainability over unnecessary complexity.
