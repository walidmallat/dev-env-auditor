"""Plan-text report for the terminal."""

from dev_env_auditor import __version__

LABEL_WIDTH = 16


def describe_tool(tool: dict) -> str:
    if not tool["found"]:
        return "not found"
    version = tool["version"] or "version unknown"
    return f"{version} ({tool['path']})"


def format_report(env: dict, show_path: bool = False) -> str:
    python = env["python"]
    system = env["os"]
    venv = env["virtualenv"]
    pip = env["pip"]

    venv_rows = [("Active", "yes" if venv["active"] else "no")]
    if venv["active"]:
        venv_rows += [("Type", venv["kind"]), ("Path", venv["path"])]
    if venv["other_virtual_env"]:
        venv_rows.append(
            (
                "Warning",
                f"VIRTUAL_ENV is set to {venv['other_virtual_env']}, "
                "but the running interpreter does not belong to it",
            )
        )

    tool_rows = [
        ("pip", pip["version"] if pip["found"] else "not installed for this Python"),
        ("git", describe_tool(env["git"])),
    ]
    for tool in env["package_managers"]:
        tool_rows.append((tool["name"], describe_tool(tool)))

    sections = [
        (
            "Python:",
            [
                ("Executable", python["executable"] or "unknown"),
                ("Version", python["version"]),
                ("Implementation", python["implementation"]),
            ],
        ),
        (
            "Operating system:",
            [
                ("System", system["system"] or "unknown"),
                ("Release", system["release"] or "unknown"),
                ("Machine", system["machine"] or "unknown"),
            ],
        ),
        ("Virtual environment:", venv_rows),
        ("Tools:", tool_rows),
    ]

    lines = [f"DevEnv Auditor {__version__}", ""]
    for title, rows in sections:
        lines.append(title)
        for label, value in rows:
            lines.append(f" {label:<{LABEL_WIDTH}}{value}")
        lines.append("")

    lines += format_report_section(env["path"], show_path)
    return "\n".join(lines)


def format_report_section(entries: list[dict], show_path: bool) -> list[str]:
    """Summarise PATH, listing only problem entries unless show_path is set."""
    problems = [entry for entry in entries if entry["status"] != "ok"]
    lines = ["PATH:", f" {len(entries)} entries, {len(problems)} with problems"]
    if show_path:
        for entry in entries:
            marker = "" if entry["status"] == "ok" else f"  ({entry['status']})"
            lines.append(f" {entry['path']}{marker}")
    else:
        for entry in problems:
            lines.append(f" {entry['status']}: {entry['path']}")
        lines.append("  Use --show-path to list every entry.")
    return lines
