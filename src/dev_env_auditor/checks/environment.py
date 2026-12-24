"""Checks for Python interpreter, OS, PATH and common tools."""

import importlib.metadata
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

VERSION_TIMEOUT_SECONDS = 10
OPTIONAL_PACKAGE_MANAGERS = ("uv", "poetry", "conda", "pipenv", "pdm")


def python_info() -> dict:
    return {
        # sys.executable can be empty or None when Python is embedded.
        "executable": sys.executable or None,
        "version": platform.python_version(),
        "implementation": platform.python_implementation(),
    }


def os_info() -> dict:
    return {
        "system": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
    }


def virtualenv_info() -> dict:
    info = {
        "active": False,
        "kind": None,
        "path": None,
        "other_virtual_env": None,
    }

    if sys.prefix != sys.base_prefix:
        info.update(active=True, kind="venv", path=sys.prefix)
    else:
        conda_prefix = os.environ.get("CONDA_PREFIX")
        if conda_prefix and _same_path(conda_prefix, sys.prefix):
            info.update(active=True, kind="conda", path=conda_prefix)

    virtual_env = os.environ.get("VIRTUAL_ENV")
    if virtual_env and not _same_path(virtual_env, sys.prefix):
        info["other_virtual_env"] = virtual_env

    return info


def _same_path(first: str, second: str) -> bool:
    return Path(first).resolve() == Path(second).resolve()


def pip_info() -> dict:
    """Return the pip version available to the current python interpreter."""
    try:
        version = importlib.metadata.version("pip")
    except importlib.metadata.PackageNotFoundError:
        return {"found": False, "version": None}
    return {"found": True, "version": version}


def find_tool(name: str) -> dict:
    path = shutil.which(name)
    if path is None:
        return {
            "name": name,
            "found": False,
            "path": None,
            "version": None,
        }
    return {
        "name": name,
        "found": True,
        "path": path,
        "version": read_version([path, "--version"]),
    }


def read_version(command: list[str]) -> str | None:
    """Run a version command and return the first line of the output.
    Returns None if the command can't be run, times out or fails;
    """
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=VERSION_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None

    if result.returncode != 0:
        return None
    # Some older tools print their version on stderr
    output = result.stdout.strip() or result.stderr.strip()
    return output.splitlines()[0] if output else None


def path_entries() -> dict:
    entries = []
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if not entry:
            continue
        # Before python 3.12, is_dir() raises instead of returning false when
        # it is denied access (common with Windows paths mounted in WSL)
        try:
            status = "ok" if Path(entry).is_dir() else "missing"
        except PermissionError:
            status = "inaccessible"
        entries.append({"path": entry, "status": status})
    return entries


def collect_environment() -> dict:
    return {
        "python": python_info(),
        "os": os_info(),
        "virtualenv": virtualenv_info(),
        "pip": pip_info(),
        "git": find_tool("git"),
        "package_managers": [find_tool(name) for name in OPTIONAL_PACKAGE_MANAGERS],
        "path": path_entries(),
    }
