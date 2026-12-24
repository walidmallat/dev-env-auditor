"""Command-line entry point for DevEnv Auditor."""

import argparse

from dev_env_auditor import __version__
from dev_env_auditor.checks.environment import collect_environment
from dev_env_auditor.reports.terminal import format_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dev-env-auditor",
        description="Inspect the current Python development environment.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--show-path", action="store_true", help="list every PATH entry"
    )
    args = parser.parse_args(argv)

    print(format_report(collect_environment(), show_path=args.show_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
