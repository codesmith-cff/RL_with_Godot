"""One-time setup: installs the Python packages for training the AI bird.

Run it once from this folder:

    python3 setup_ai.py      (Mac)
    python setup_ai.py       (Windows)

It creates a private folder called .venv with everything train.py and
watch.py need. It's safe to run again if something went wrong.

The AI packages need Python 3.10, 3.11 or 3.12. If you run this with a
different Python, it looks for one of those on your computer and uses it.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from course_tools import PROJECT_DIR, VENV_DIR, command, venv_python

# godot-rl 0.8.2 needs stable-baselines3 2.4.0, which needs numpy older than
# 2.0, and that numpy has no ready-made packages for Python 3.13 or newer.
SUPPORTED = [(3, 12), (3, 11), (3, 10)]   # best first
RECOMMENDED = "3.12"
DOWNLOAD_PAGE = "https://www.python.org/downloads/release/python-31210/"


def run(command: list) -> None:
    print("> " + " ".join(command))
    result = subprocess.run(command, cwd=PROJECT_DIR)
    if result.returncode != 0:
        print()
        print("Setup stopped because the command above failed.")
        print("If the error mentions the internet or a connection, check your")
        print("connection and run setup again. Otherwise, show the error to your teacher.")
        sys.exit(1)


def version_of(python: list):
    """The (major, minor) version of a Python command, or None if it doesn't run."""
    try:
        result = subprocess.run(
            [*python, "-c", "import sys; print(*sys.version_info[:2])"],
            capture_output=True, text=True, timeout=30,
        )
        major, minor = result.stdout.split()
        return int(major), int(minor)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def candidates(major: int, minor: int):
    """Places a Python of this version is usually installed."""
    if os.name == "nt":
        yield ["py", f"-{major}.{minor}"]
        folder = f"Python{major}{minor}"
        for base in (os.environ.get("LOCALAPPDATA", "") + r"\Programs\Python",
                     os.environ.get("ProgramFiles", r"C:\Program Files")):
            yield [str(Path(base) / folder / "python.exe")]
    else:
        found = shutil.which(f"python{major}.{minor}")
        if found:
            yield [found]
        yield [f"/Library/Frameworks/Python.framework/Versions/{major}.{minor}/bin/python{major}.{minor}"]


def find_python():
    """A command that runs a supported Python, or None."""
    if sys.version_info[:2] in SUPPORTED:
        return [sys.executable]
    for version in SUPPORTED:
        for python in candidates(*version):
            if version_of(python) == version:
                return python
    return None


def remove_unusable_venv() -> None:
    """Delete a .venv left by an earlier setup with an unsupported Python."""
    if not VENV_DIR.exists():
        return
    version = version_of([str(venv_python())])
    if version in SUPPORTED:
        return
    if version:
        print(f"Removing the old {VENV_DIR.name} folder (it was made with Python "
              f"{version[0]}.{version[1]}, which the AI packages don't support).")
    else:
        print(f"Removing the old {VENV_DIR.name} folder (it is broken or incomplete).")
    shutil.rmtree(VENV_DIR)


def main() -> None:
    python = find_python()
    if python is None:
        print(f"The AI packages need Python {RECOMMENDED}. (3.10 and 3.11 also work.)")
        print(f"You are running Python {sys.version.split()[0]}, and no Python "
              f"{RECOMMENDED}, 3.11 or 3.10 was found on this computer.")
        print()
        print(f"Install Python {RECOMMENDED} from this page (you can keep your other Python):")
        print(f"  {DOWNLOAD_PAGE}")
        print("Then run setup again.")
        sys.exit(1)

    if python != [sys.executable]:
        version = version_of(python)
        too = "new" if sys.version_info[:2] > max(SUPPORTED) else "old"
        print(f"You are running Python {sys.version.split()[0]}, which is too {too} "
              f"for the AI packages.")
        print(f"Using Python {version[0]}.{version[1]} instead: {' '.join(python)}")
        print()

    remove_unusable_venv()
    if not venv_python().exists():
        print(f"Creating {VENV_DIR.name} ...")
        run([*python, "-m", "venv", str(VENV_DIR)])

    venv = str(venv_python())
    run([venv, "-m", "pip", "install", "--upgrade", "pip"])
    run([venv, "-m", "pip", "install", "-r", "requirements.txt"])

    print()
    print("Checking the install ...")
    run([venv, "-c", "import godot_rl, stable_baselines3, torch; print('All packages load.')"])

    print()
    print("Setup complete! Next:")
    print(f"  {command('train.py')}   to train a bird")
    print(f"  {command('watch.py')}   to watch your newest saved bird")


if __name__ == "__main__":
    main()
