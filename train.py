"""Train the AI bird.

    python train.py                      train a new bird
    python train.py --name tall_gap      give this training run a name
    python train.py --decisions 50000    train for a different length
    python train.py --from saved_birds/bird/bird_50000_decisions.zip
                                         keep training a saved bird

On a Mac, type python3 instead of python.

After starting this script, press Play (F5) in the Godot editor.
A copy of the bird is saved every few thousand decisions in saved_birds/,
so a good bird is never lost. Press Ctrl+C (or close the game) to stop
early: the bird is saved before the script ends.
"""

import course_tools

course_tools.use_project_python()

import argparse
import time
from collections import deque
from datetime import datetime
from pathlib import Path

from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.vec_env.vec_monitor import VecMonitor

from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

course_tools.stop_when_game_closes()

# ---------------------------------------------------------------------------
# Training settings (teacher-tested). With PPO's defaults (n_steps 64,
# ent_coef 0.0001) a bird with four observations did not learn to pass pipes
# in 420,000 decisions. With these it passed several pipes after ~80,000.
N_STEPS = 512          # decisions collected before each learning update
BATCH_SIZE = 64        # N_STEPS must divide evenly by this
ENT_COEF = 0.01        # encourages the bird to keep trying new things
LEARNING_RATE = 0.0003
# ---------------------------------------------------------------------------

REPORT_EVERY = 2_000   # decisions between progress lines
RECENT_ROUNDS = 20     # rounds averaged in each progress line


def parse_args():
    parser = argparse.ArgumentParser(description="Train the AI bird.")
    parser.add_argument("--name", default="bird",
                        help="name of the folder in saved_birds/ for this run (default: bird)")
    parser.add_argument("--decisions", type=int, default=100_000,
                        help="how many decisions to train for (default: 100000)")
    parser.add_argument("--save-every", type=int, default=10_000,
                        help="save a copy of the bird every this many decisions (default: 10000)")
    parser.add_argument("--from", dest="from_bird", default=None,
                        help="a saved bird (.zip) to keep training instead of starting fresh")
    return parser.parse_args()


def new_run_folder(name: str) -> Path:
    """Make a new folder, never reusing an old one, so no bird is overwritten."""
    course_tools.BIRDS_DIR.mkdir(exist_ok=True)
    folder = course_tools.BIRDS_DIR / name
    number = 2
    while folder.exists():
        folder = course_tools.BIRDS_DIR / f"{name}_{number}"
        number += 1
    folder.mkdir()
    return folder


def bird_path(folder: Path, decisions: int) -> Path:
    return folder / f"bird_{decisions}_decisions.zip"


class Progress(BaseCallback):
    """Prints progress and saves a copy of the bird every so often."""

    def __init__(self, folder: Path, save_every: int):
        super().__init__()
        self.folder = folder
        self.save_every = save_every
        self.recent = deque(maxlen=RECENT_ROUNDS)
        self.rounds = 0
        self.started = time.time()
        self.last_saved = None

    def _on_training_start(self) -> None:
        start = self.num_timesteps
        self.next_save = (start // self.save_every + 1) * self.save_every
        self.next_report = (start // REPORT_EVERY + 1) * REPORT_EVERY

    def save(self) -> Path:
        path = bird_path(self.folder, self.num_timesteps)
        if self.last_saved != path:
            self.model.save(path)
            self.last_saved = path
            print(f"  Saved {path.relative_to(course_tools.PROJECT_DIR)}")
        return path

    def _on_step(self) -> bool:
        for info in self.locals["infos"]:
            if "episode" in info:
                self.rounds += 1
                self.recent.append(info["episode"]["l"])

        if self.num_timesteps >= self.next_report:
            self.next_report += REPORT_EVERY
            minutes = (time.time() - self.started) / 60
            line = f"Decisions: {self.num_timesteps:>8,} | rounds: {self.rounds:>5,} | {minutes:5.1f} min"
            if self.recent:
                average = sum(self.recent) / len(self.recent)
                seconds = course_tools.decisions_to_seconds(average)
                line += f" | average survival (last {len(self.recent)} rounds): {seconds:5.1f} s"
            print(line)

        if self.num_timesteps >= self.next_save:
            self.next_save += self.save_every
            self.save()
        return True


def write_run_info(folder: Path, args, start_decisions: int) -> None:
    lines = [
        f"Started: {datetime.now():%Y-%m-%d %H:%M}",
        f"Started from: {args.from_bird or 'a new, untrained bird'}",
        f"Decisions already trained: {start_decisions:,}",
        f"Decisions this run: {args.decisions:,}",
        f"Settings: n_steps={N_STEPS}, batch_size={BATCH_SIZE}, ent_coef={ENT_COEF}, "
        f"learning_rate={LEARNING_RATE}, action_repeat={course_tools.action_repeat()}",
        "",
        "Write what you changed before this run (observations, rewards, game settings):",
        "",
    ]
    (folder / "run_info.txt").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    if args.from_bird and not Path(args.from_bird).exists():
        print(f"Can't find the saved bird: {args.from_bird}")
        return

    course_tools.start_game_message()
    try:
        env = VecMonitor(StableBaselinesGodotEnv(env_path=None))
    except OSError as error:
        print(course_tools.connection_help(error))
        return
    print("Connected to Godot.")

    if args.from_bird:
        try:
            model = PPO.load(args.from_bird, env=env)
        except ValueError:
            print()
            print("This bird can't be trained in your game as it is now.")
            print("It was trained with a different number of observations (or actions)")
            print("than get_obs() / get_action_space() give now. Start a new bird instead.")
            env.close()
            return
        print(f"Continuing to train {args.from_bird}")
    else:
        model = PPO(
            "MultiInputPolicy",
            env,
            n_steps=N_STEPS,
            batch_size=BATCH_SIZE,
            ent_coef=ENT_COEF,
            learning_rate=LEARNING_RATE,
            verbose=0,
        )

    folder = new_run_folder(args.name)
    start_decisions = model.num_timesteps
    write_run_info(folder, args, start_decisions)
    print(f"Saving birds to {folder.relative_to(course_tools.PROJECT_DIR)}/")
    print("Training... press Ctrl+C to stop early (your bird will be saved).")
    print()

    progress = Progress(folder, args.save_every)
    stopped_early = False
    try:
        model.learn(
            total_timesteps=args.decisions,
            callback=progress,
            reset_num_timesteps=False,
        )
    except KeyboardInterrupt:
        stopped_early = True
        print("\nStopped by Ctrl+C.")
    except (ConnectionError, OSError, ValueError) as error:
        # Closing the game window ends the connection mid-step.
        stopped_early = True
        print(f"\nThe game stopped ({type(error).__name__}).")

    print()
    final = progress.save() if model.num_timesteps > start_decisions else None
    try:
        env.close()
    except Exception:
        pass

    print()
    print("Training stopped early." if stopped_early else "Training finished.")
    if final:
        print(f"Newest bird: {final.relative_to(course_tools.PROJECT_DIR)}")
        print("Watch it with:  " + course_tools.command("watch.py"))
    print("Remember to stop the game in Godot (F8) if it is still running.")


if __name__ == "__main__":
    main()
