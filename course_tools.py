"""Shared helpers for setup_ai.py, train.py and watch.py.

Students don't need to read or change this file.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
VENV_DIR = PROJECT_DIR / ".venv"
BIRDS_DIR = PROJECT_DIR / "saved_birds"
WORLD_SCENE = PROJECT_DIR / "sprites" / "world.tscn"
BIRD_SCENE = PROJECT_DIR / "sprites" / "bird.tscn"

# The game runs 60 physics steps per second at normal speed.
TICKS_PER_SECOND = 60


def command(script: str) -> str:
    """The command a student types to run a script on this computer.

    Macs call Python `python3`; Windows calls it `python`.
    """
    python = "python" if os.name == "nt" else "python3"
    return f"{python} {script}"


def venv_python() -> Path:
    if os.name == "nt":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def use_project_python() -> None:
    """Re-run the calling script with the project's own Python (.venv).

    This lets students type `python3 train.py` (Mac) or `python train.py`
    (Windows) without activating anything.
    """
    if Path(sys.prefix).resolve() == VENV_DIR.resolve():
        return

    python = venv_python()
    if not python.exists():
        print("The AI tools are not installed yet.")
        print("Run this first:  " + command("setup_ai.py"))
        sys.exit(1)

    # -u prints progress immediately instead of in delayed batches.
    child = subprocess.Popen([str(python), "-u", *sys.argv])
    while True:
        try:
            sys.exit(child.wait())
        except KeyboardInterrupt:
            # Ctrl+C reaches the child too. Wait for it to save and finish.
            continue


def _read_scene_number(scene: Path, name: str, default: int) -> int:
    try:
        text = scene.read_text(encoding="utf-8")
    except OSError:
        return default
    match = re.search(rf"^{name} = (\d+)", text, re.MULTILINE)
    return int(match.group(1)) if match else default


def action_repeat() -> int:
    """Physics steps per AI decision, as set on the Sync node in world.tscn."""
    # 8 is the Sync node's default when the scene doesn't set a value.
    return _read_scene_number(WORLD_SCENE, "action_repeat", 8)


def round_time_limit() -> float:
    """Seconds before a round ends on its own (reset_after in bird.tscn)."""
    return _read_scene_number(BIRD_SCENE, "reset_after", 1000) / TICKS_PER_SECOND


def decisions_to_seconds(decisions: float) -> float:
    """Convert a number of AI decisions into seconds of normal-speed game time."""
    return decisions * action_repeat() / TICKS_PER_SECOND


def stop_when_game_closes() -> None:
    """Make godot_rl notice when the game window is closed.

    godot_rl 0.8.2 keeps waiting forever (at full CPU) if the game closes
    during training. This replaces its receive function with one that raises
    ConnectionError instead, so train.py and watch.py can save and exit.
    """
    from godot_rl.core.godot_env import GodotEnv

    def receive_exactly(connection, length: int) -> bytes:
        data = bytearray()
        while len(data) < length:
            chunk = connection.recv(length - len(data))
            if not chunk:
                raise ConnectionError("the game was closed")
            data.extend(chunk)
        return bytes(data)

    def _get_data(self):
        length = int.from_bytes(receive_exactly(self.connection, 4), "little")
        return receive_exactly(self.connection, length).decode()

    GodotEnv._get_data = _get_data


def start_game_message() -> None:
    print()
    print("=" * 60)
    print("  Now press Play (F5) in the Godot editor.")
    print("  Keep the game window open while this runs.")
    print("=" * 60)
    print()


PORT_IN_USE_HELP = (
    "Another training or watching script is still running.\n"
    "Close its terminal window (or press Ctrl+C in it), then try again."
)

NO_GAME_HELP = (
    "The game didn't connect within a minute, so the script stopped.\n"
    "Run the script again, wait for the \"Now press Play\" message,\n"
    "then press Play (F5) in Godot straight away.\n"
    "If that doesn't work, check that no other training or watching\n"
    "script is running in another terminal window."
)


def connection_help(error: OSError) -> str:
    """Explain why the script couldn't connect to the game."""
    # TimeoutError is a kind of OSError, so check for it first.
    if isinstance(error, TimeoutError):
        return NO_GAME_HELP
    return PORT_IN_USE_HELP
