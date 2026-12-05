"""One-time setup: installs the Python packages for training the AI bird.

Run it once from this folder:

    python3 setup_ai.py      (Mac)
    python setup_ai.py       (Windows)

It creates a private folder called .venv with everything train.py and
watch.py need. It's safe to run again if something went wrong.
"""

import subprocess
import sys
import venv

from course_tools import PROJECT_DIR, VENV_DIR, command, venv_python

MIN_PYTHON = (3, 10)


def run(command: list) -> None:
    print("> " + " ".join(command))
    result = subprocess.run(command, cwd=PROJECT_DIR)
    if result.returncode != 0:
        print()
        print("Setup stopped because the command above failed.")
        print("Check your internet connection, then run setup_ai.py again.")
        sys.exit(1)


def main() -> None:
    if sys.version_info < MIN_PYTHON:
        print(f"This needs Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer.")
        print(f"You are running Python {sys.version.split()[0]}.")
        sys.exit(1)

    if not venv_python().exists():
        print(f"Creating {VENV_DIR.name} ...")
        try:
            venv.create(VENV_DIR, with_pip=True)
        except Exception as error:
            print(f"Could not create {VENV_DIR.name}: {error}")
            print("On Linux you may need to install the python3-venv package first.")
            sys.exit(1)

    python = str(venv_python())
    run([python, "-m", "pip", "install", "--upgrade", "pip"])
    run([python, "-m", "pip", "install", "-r", "requirements.txt"])

    print()
    print("Checking the install ...")
    run([python, "-c", "import godot_rl, stable_baselines3, torch; print('All packages load.')"])

    print()
    print("Setup complete! Next:")
    print(f"  {command('train.py')}   to train a bird")
    print(f"  {command('watch.py')}   to watch your newest saved bird")


if __name__ == "__main__":
    main()
