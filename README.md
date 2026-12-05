# Flappy Bird AI: Starter Project

In this project you teach an AI bird to play Flappy Bird. You write the bird's movement, then train it, watch it, and make it smarter by changing what it sees and what it is rewarded for.

Before your first lesson, follow the steps below to get your computer ready. It takes about 20–30 minutes, mostly waiting for downloads. You only do it once.

## What you need

- A Mac or Windows computer
- An internet connection (setup downloads several hundred MB, so school or home Wi-Fi is better than a phone hotspot)
- About 2 GB of free disk space

## Step 1: Install Godot 4.6

1. Go to [godotengine.org/download](https://godotengine.org/download).
2. Download **Godot 4.6** (the standard version, **not** the .NET version).
3. On Windows, unzip it and put the Godot file somewhere easy to find. On Mac, drag Godot into your Applications folder.

## Step 2: Install Python

You need **Python 3.12**. Newer versions (3.13 and up) don't work with the AI tools yet, so don't use the big "Download" button on python.org: it gives you the newest version.

1. Go to the [Python 3.12.10 download page](https://www.python.org/downloads/release/python-31210/) and scroll down to **Files**.
2. Download the installer for your computer:
   - **Windows:** **Windows installer (64-bit)**. Use this one even on a laptop with a Snapdragon or other ARM chip: the AI tools don't have an ARM64 version.
   - **Mac:** **macOS 64-bit universal2 installer**.
3. Run the installer.
   - **Windows:** on the first screen, tick the box that says **Add python.exe to PATH** before you click Install.

Already have a different Python? That's fine: keep it and install 3.12 as well. Setup finds Python 3.12 by itself. (Python 3.10 and 3.11 also work, if you already have one of those.)

## Step 3: Put the project folder on your computer

You're probably reading this on the project's GitHub page. Download the project from there:

1. Near the top of the page, click the green **Code** button, then click **Download ZIP**.
2. Unzip the file you downloaded (`RL_with_Godot-main.zip`, usually in your Downloads folder):
   - **Windows:** right-click the `.zip` file, choose **Extract All**, then click **Extract**.
   - **Mac:** double-click the `.zip` file.
3. Move the unzipped folder somewhere you can find again, like your Documents folder.

If your teacher gave you the project another way (on a USB drive or a shared drive, for example), copy that folder to your Documents folder instead.

The folder you want is the one that contains `project.godot`, `setup_ai.py`, `train.py` and `watch.py`. On Windows, unzipping can put a folder inside another folder with the same name: open folders until you see those files.

## Step 4: Open a terminal in the project folder

All the commands in this project are typed in a terminal that is "inside" the project folder.

- **Windows:** open the project folder in File Explorer, right-click an empty space in the folder, and choose **Open in Terminal**.
- **Mac:** open the **Terminal** app. Type `cd ` (with a space after it), drag the project folder from Finder onto the Terminal window, then press Return.

To check you're in the right place, type `ls` (Mac) or `dir` (Windows) and press Enter. You should see `train.py` in the list.

## Step 5: Install the AI tools

In the terminal, type the command for your computer and press Enter:

| Mac | Windows |
|---|---|
| `python3 setup_ai.py` | `python setup_ai.py` |

Mac and Windows name Python differently: on a Mac it's always `python3`, on Windows it's `python`. The rest of this guide shows both.

This takes several minutes. You'll see a lot of text scroll past. It's finished when you see:

```text
Setup complete! Next:
```

If it stops with **"Setup stopped because the command above failed"**, check your internet connection and run the same command again. It picks up where it left off.

## Step 6: Open the project in Godot

1. Open Godot. The Project Manager appears.
2. Click **Import**. A file window opens.
3. Go into the project folder and choose the file called `project.godot`. It's the only file you need to pick.
4. Click **Import** (or **Import & Edit**).

The project now shows in Godot's list as **Flappy Bird AI Starter**. Next time, open it by double-clicking that name. The first time, Godot takes a little while to set the project up.

## Step 7: Check that everything works

This checks that Python and Godot can talk to each other. **The order matters: start the script first, then press Play.**

1. In the terminal, type the command for your computer and press Enter:

   | Mac | Windows |
   |---|---|
   | `python3 train.py` | `python train.py` |

2. Wait for this message:
   ```text
   Now press Play (F5) in the Godot editor.
   ```
3. In Godot, press **Play** (the ▶ button at the top right, or F5).
4. The terminal should say **`Connected to Godot.`**

You did it! Now stop the test:

5. Click on the terminal and press **Ctrl+C**. (Yes, Ctrl, on a Mac too.)
6. In Godot, press **Stop** (the ■ button, or F8).
7. The test made a folder called `saved_birds`. Delete it, so your first real bird starts fresh.

(Your bird can't flap yet, so it just falls. That's expected: you'll write its movement code in Lesson 1.)

## Commands you'll use in this course

Run these in a terminal opened in the project folder (Step 4). Always start the script first, then press Play in Godot.

| Mac | Windows | What it does |
|---|---|---|
| `python3 train.py` | `python train.py` | Trains a new bird |
| `python3 train.py --name tall_gap` | `python train.py --name tall_gap` | Trains a new bird and names its folder `tall_gap` |
| `python3 watch.py` | `python watch.py` | Watches your newest bird play |
| `python3 watch.py --rounds 5` | `python watch.py --rounds 5` | Watches 5 rounds, then shows the average |

Your birds are saved in the `saved_birds` folder. You can stop training at any time with Ctrl+C: your bird is saved first.

## If something goes wrong

| What you see | What to do |
|---|---|
| Mac: `command not found: python` | Use `python3`, not `python`. |
| Windows: `python` is not recognized, or the Microsoft Store opens | Try `py` in place of `python` (for example `py train.py`). If that doesn't work either, run the Python installer again and tick **Add python.exe to PATH**. |
| "The AI tools are not installed yet." | Run setup (Step 5). |
| "The AI packages need Python 3.12" | Install Python 3.12 (Step 2), then run setup again. |
| Setup fails with "No matching distribution found" or "ResolutionImpossible" | Your Python is too new. Install Python 3.12 (Step 2), then run setup again: it switches to 3.12 by itself. |
| The terminal says it can't find `setup_ai.py` or `train.py` | Your terminal isn't in the project folder. Do Step 4 again. |
| You pressed Play but the terminal never says "Connected to Godot." | You probably pressed Play first. Stop the game (F8), start the script, wait for the "Now press Play" message, then press Play. |
| "The game didn't connect within a minute" | The script waits about a minute for you to press Play. Run it again and press Play as soon as you see "Now press Play". |
| "Another training or watching script is still running." | Another terminal is still running `train.py` or `watch.py`: press Ctrl+C in it or close it, then try again. |
| The game runs really fast during training | That's normal. Training runs at 8× speed. `watch.py` plays at normal speed. |
| Setup fails on a school computer | The computer may block installing software. Tell your teacher. |

## Credits

This project uses the [Godot RL Agents](https://github.com/edbeeching/godot_rl_agents) plugin (in the `addons` folder), which connects Godot games to Python AI tools. Godot RL Agents is open source under the MIT license; see `LICENSE`.
