"""Watch a saved AI bird play.

    python watch.py                     watch your newest saved bird
    python watch.py saved_birds/bird/bird_50000_decisions.zip
                                        watch a particular bird
    python watch.py --rounds 5          watch 5 rounds, then show a summary
    python watch.py --fast              watch at training speed

On a Mac, type python3 instead of python.

After starting this script, press Play (F5) in the Godot editor.
Press Ctrl+C to stop. To compare birds fairly, watch each one for the same
number of rounds and compare the averages.
"""

import course_tools

course_tools.use_project_python()

import argparse
from pathlib import Path

from stable_baselines3 import PPO
from stable_baselines3.common.vec_env.vec_monitor import VecMonitor

from godot_rl.wrappers.stable_baselines_wrapper import StableBaselinesGodotEnv

course_tools.stop_when_game_closes()


def parse_args():
    parser = argparse.ArgumentParser(description="Watch a saved AI bird play.")
    parser.add_argument("bird", nargs="?", default=None,
                        help="the saved bird (.zip) to watch (default: your newest saved bird)")
    parser.add_argument("--rounds", type=int, default=0,
                        help="stop after this many rounds and show a summary (default: keep going)")
    parser.add_argument("--fast", action="store_true",
                        help="play at training speed instead of normal speed")
    return parser.parse_args()


def newest_bird():
    birds = list(course_tools.BIRDS_DIR.glob("**/*.zip"))
    return max(birds, key=lambda path: path.stat().st_mtime) if birds else None


def print_summary(times: list) -> None:
    if not times:
        return
    print()
    print(f"Rounds watched: {len(times)}")
    print(f"Average survival: {sum(times) / len(times):.1f} s")
    print(f"Best: {max(times):.1f} s   Worst: {min(times):.1f} s")


def main() -> None:
    args = parse_args()

    if args.bird:
        bird = Path(args.bird)
        if not bird.exists():
            print(f"Can't find the saved bird: {args.bird}")
            return
    else:
        bird = newest_bird()
        if bird is None:
            print("There are no saved birds yet. Train one first:  "
                  + course_tools.command("train.py"))
            return

    print(f"Watching: {bird}")
    course_tools.start_game_message()
    try:
        env = VecMonitor(StableBaselinesGodotEnv(env_path=None))
    except OSError as error:
        print(course_tools.connection_help(error))
        return

    try:
        model = PPO.load(bird, env=env)
    except ValueError:
        print()
        print("This bird can't play your game as it is now.")
        print("It was trained with a different number of observations (or actions)")
        print("than get_obs() / get_action_space() give now.")
        env.close()
        return

    if not args.fast:
        env.envs[0].call("set_normal_speed")

    limit = course_tools.round_time_limit()
    times = []
    obs = env.reset()
    print("Playing... press Ctrl+C to stop.")
    print()
    try:
        while not args.rounds or len(times) < args.rounds:
            action, _ = model.predict(obs, deterministic=True)
            obs, _, dones, infos = env.step(action)
            if dones[0] and "episode" in infos[0]:
                episode = infos[0]["episode"]
                seconds = course_tools.decisions_to_seconds(episode["l"])
                times.append(seconds)
                note = "  (reached the time limit)" if seconds >= limit - 0.5 else ""
                print(f"Round {len(times)}: survived {seconds:5.1f} s, "
                      f"total reward {episode['r']:7.1f}{note}")
    except KeyboardInterrupt:
        print("\nStopped by Ctrl+C.")
    except (ConnectionError, OSError, ValueError):
        print("\nThe game stopped.")

    print_summary(times)
    try:
        env.close()
    except Exception:
        pass


if __name__ == "__main__":
    main()
