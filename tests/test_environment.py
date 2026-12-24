import importlib.metadata
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from dev_env_auditor.checks import environment


@pytest.fixture
def no_env_markers(monkeypatch):
    """Remove variables that the host shell may have set."""
    monkeypatch.delenv("VIRTUAL_ENV", raising=False)
    monkeypatch.delenv("CONDA_PREFIX", raising=False)


def fake_run(stdout="", stderr="", returncode=0):
    def run(command, **kwargs):
        return subprocess.CompletedProcess(command, returncode, stdout, stderr)

    return run


############
## Python ##
############
def test_python_info_describes_running_interpreter(monkeypatch):
    monkeypatch.setattr(sys, "executable", "/opt/python/bin/python3")
    monkeypatch.setattr(platform, "python_version", lambda: "3.13.1")
    monkeypatch.setattr(platform, "python_implementation", lambda: "PyPy")

    assert environment.python_info() == {
        "executable": "/opt/python/bin/python3",
        "version": "3.13.1",
        "implementation": "PyPy",
    }


def test_python_info_handles_missing_executable(monkeypatch):
    monkeypatch.setattr(sys, "executable", "")

    assert environment.python_info()["executable"] is None


############
## OS     ##
############
def test_os_info(monkeypatch):
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(platform, "release", lambda: "11")
    monkeypatch.setattr(platform, "machine", lambda: "AMD64")

    assert environment.os_info() == {
        "system": "Windows",
        "release": "11",
        "machine": "AMD64",
    }


##########################
## Virtual environments ##
##########################


def test_no_virtualenv(monkeypatch, tmp_path, no_env_markers):
    monkeypatch.setattr(sys, "prefix", str(tmp_path))
    monkeypatch.setattr(sys, "base_prefix", str(tmp_path))

    info = environment.virtualenv_info()

    assert info["active"] is False
    assert info["kind"] is None
    assert info["other_virtual_env"] is None


def test_venv_detected_from_running_interpreter(monkeypatch, tmp_path, no_env_markers):
    venv = tmp_path / ".venv"
    monkeypatch.setattr(sys, "prefix", str(venv))
    monkeypatch.setattr(sys, "base_prefix", str(tmp_path / "base"))
    monkeypatch.setenv("VIRTUAL_ENV", str(venv))

    info = environment.virtualenv_info()

    assert info["active"] is True
    assert info["kind"] == "venv"
    assert info["path"] == str(venv)
    assert info["other_virtual_env"] is None


def test_activated_venv_not_used_by_interpreter(monkeypatch, tmp_path, no_env_markers):
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "system"))
    monkeypatch.setattr(sys, "base_prefix", str(tmp_path / "system"))
    monkeypatch.setenv("VIRTUAL_ENV", str(tmp_path / ".venv"))

    info = environment.virtualenv_info()

    assert info["active"] is False
    assert info["other_virtual_env"] == str(tmp_path / ".venv")


def test_conda_env_detected(monkeypatch, tmp_path, no_env_markers):
    conda_env = tmp_path / "envs" / "work"
    monkeypatch.setattr(sys, "prefix", str(conda_env))
    monkeypatch.setattr(sys, "base_prefix", str(conda_env))
    monkeypatch.setenv("CONDA_PREFIX", str(conda_env))

    info = environment.virtualenv_info()

    assert info["active"] is True
    assert info["kind"] == "conda"


def test_conda_env_ignored_when_interpreter_is_elsewhere(
    monkeypatch, tmp_path, no_env_markers
):
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "system"))
    monkeypatch.setattr(sys, "base_prefix", str(tmp_path / "system"))
    monkeypatch.setenv("CONDA_PREFIX", str(tmp_path / "envs" / "work"))

    assert environment.virtualenv_info()["active"] is False


##########################
## pip                  ##
##########################


def test_pip_found(monkeypatch):
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "24.2")

    assert environment.pip_info() == {"found": True, "version": "24.2"}


def test_pip_missing(monkeypatch):
    def not_installed(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", not_installed)

    assert environment.pip_info() == {"found": False, "version": None}


##########################
## Executable on PATH   ##
##########################


def test_find_tool_reads_version(monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/git")
    monkeypatch.setattr(subprocess, "run", fake_run(stdout="git version 2.43.0\n"))

    assert environment.find_tool("git") == {
        "name": "git",
        "found": True,
        "path": "/usr/bin/git",
        "version": "git version 2.43.0",
    }


def test_find_tool_does_not_run_missing_tool(monkeypatch):
    def failed_if_called(*args, **kwargs):
        raise AssertionError("a missing tool must not be executed")

    monkeypatch.setattr(shutil, "which", lambda name: None)
    monkeypatch.setattr(subprocess, "run", failed_if_called)

    tool = environment.find_tool("poetry")

    assert tool["found"] is False
    assert tool["path"] is None


def test_find_tool_real_path_lookup(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))

    assert environment.find_tool("definitely-not-a-real-tool")["found"] is False


def test_optional_package_managers_missing(monkeypatch, tmp_path):
    monkeypatch.setenv("PATH", str(tmp_path))

    tools = [environment.find_tool(n) for n in environment.OPTIONAL_PACKAGE_MANAGERS]

    assert [tool["found"] for tool in tools] == [False] * len(tools)


def test_version_read_from_stderr(monkeypatch):
    monkeypatch.setattr(subprocess, "run", fake_run(stderr="tool 1.0\nextra\n"))

    assert environment.read_version(["tool", "--version"]) == "tool 1.0"


@pytest.mark.parametrize(
    "error", [OSError("permission denied"), subprocess.TimeoutExpired("tool", 10)]
)
def test_version_is_none_when_command_cannot_run(monkeypatch, error):
    def run(*args, **kwargs):
        raise error

    monkeypatch.setattr(subprocess, "run", run)

    assert environment.read_version(["tool", "--version"]) is None


def test_version_is_none_when_command_fails(monkeypatch):
    monkeypatch.setattr(subprocess, "run", fake_run(stdout="usage: ...", returncode=2))

    assert environment.read_version(["tool", "--version"]) is None


##########################
## PATH                 ##
##########################
def test_path_entries_flag_missing_directories(monkeypatch, tmp_path):
    existing = tmp_path / "bin"
    existing.mkdir()
    missing = tmp_path / "gone"
    monkeypatch.setenv("PATH", os.pathsep.join([str(existing), "", str(missing)]))

    assert environment.path_entries() == [
        {"path": str(existing), "status": "ok"},
        {"path": str(missing), "status": "missing"},
    ]


def test_path_entry_that_cannot_be_inspected(monkeypatch, tmp_path):
    def denied(path):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(Path, "is_dir", denied)
    monkeypatch.setenv("PATH", str(tmp_path))

    assert environment.path_entries() == [
        {"path": str(tmp_path), "status": "inaccessible"}
    ]


def test_path_entries_with_empty_path(monkeypatch):
    monkeypatch.setenv("PATH", "")

    assert environment.path_entries() == []
