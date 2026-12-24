from dev_env_auditor import cli
from dev_env_auditor.reports.terminal import format_report, format_report_section


def sample_environment():
    return {
        "python": {
            "executable": "/home/dev/project/.venv/bin/python",
            "version": "3.12.3",
            "implementation": "CPython",
        },
        "os": {"system": "Linux", "release": "6.6.0", "machine": "x86_64"},
        "virtualenv": {
            "active": True,
            "kind": "venv",
            "path": "/hom/dev/project/.venv",
            "other_virtual_env": None,
        },
        "pip": {"found": True, "version": "24.2"},
        "git": {
            "name": "git",
            "found": True,
            "path": "/usr/bin/git",
            "version": "git version 2.43.0",
        },
        "package_managers": [
            {"name": "uv", "found": True, "path": "/usr/local/bin/uv", "version": None},
            {"name": "poetry", "found": False, "path": None, "version": None},
        ],
        "path": [
            {"path": "/usr/bin", "status": "ok"},
            {"path": "/opt/old/bin", "status": "missing"},
            {"path": "/mnt/c/locked", "status": "inaccessible"},
        ],
    }


def test_report_contains_collected_information():
    report = format_report(sample_environment())

    assert "/home/dev/project/.venv/bin/python" in report
    assert "3.12.3" in report
    assert "Linux" in report
    assert "git version 2.43.0 (/usr/bin/git)" in report
    assert "version unknown (/usr/local/bin/uv)" in report
    assert "3 entries, 2 with problems" in report
    assert "missing: /opt/old/bin" in report
    assert "inaccessible: /mnt/c/locked" in report


def test_report_shows_missing_tools():
    env = sample_environment()
    env["pip"] = {"found": False, "version": None}

    report = format_report(env)

    assert "not installed for this Python" in report
    poetry_line = next(line for line in report.splitlines() if "poetry" in line)
    assert "not found" in poetry_line


def test_report_shows_unknown_for_empty_os_fields():
    env = sample_environment()
    env["os"] = {"system": "", "release": "", "machine": ""}

    report = format_report(env)

    for label in ("System", "Release", "Machine"):
        line = next(line for line in report.splitlines() if label in line)
        assert line.split() == [label, "unknown"]


def test_report_warns_about_unused_virtual_env():
    env = sample_environment()
    env["virtualenv"] = {
        "active": False,
        "kind": None,
        "path": None,
        "other_virtual_env": "/home/dev/other/.venv",
    }

    report = format_report(env)

    assert "Warning" in report
    assert "/home/dev/other/.venv" in report


def test_path_section_without_problem():
    entries = [{"path": "/usr/bin", "status": "ok"}]

    lines = format_report_section(entries, show_path=False)

    assert lines[1] == " 1 entries, 0 with problems"
    assert not any("/usr/bin/" in line for line in lines)


def test_report_lists_every_path_entry_when_asked():
    report = format_report(sample_environment(), show_path=True)

    assert "/usr/bin" in report
    assert "/opt/old/bin  (missing)" in report


def test_cli_prints_report(monkeypatch, capsys):
    monkeypatch.setattr(cli, "collect_environment", sample_environment)

    assert cli.main([]) == 0
    assert "DevEnv Auditor" in capsys.readouterr().out
