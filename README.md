# Version control | LOCKDOWN and the recipe lab

[Live portfolio](https://kr1sh69.github.io/Pasta/) · [Game source](LOCKDOWN/) · [Seven Git tasks](#seven-git-tasks) · [Additional Python exercises](practice/) · [Portfolio files](docs/) · [Production line](https://github.com/Kr1sh69/MES)

![LOCKDOWN start screen](evidence/menu.png)

## Previous semester project

LOCKDOWN is a Python and Pygame survival game set in Blackridge Police Department. You start with 14 rounds and a flashlight. A shot can save you in the corridor ahead while alerting a walker behind you. Defeat the Warden, collect his keycard and find the exit.

The Warden extends the ordinary enemy class. His windup gives you time to dodge a charge. Wall collisions, a limited field of view and random supply locations make the same map play differently each round.

| Git reference | Change to inspect |
|---|---|
| [original](https://github.com/Kr1sh69/Pasta/tree/original/LOCKDOWN) | Uploaded game and all seven WAV files |
| [game-v1](https://github.com/Kr1sh69/Pasta/compare/original...game-v1) | Walker speed increases from 60 to 120 pixels per second |
| [game-v2](https://github.com/Kr1sh69/Pasta/compare/game-v1...game-v2) | The officer changes from dark blue to cyan |
| [game-v3](https://github.com/Kr1sh69/Pasta/compare/game-v2...game-v3) | The landing screen gains a 2026 footer |
| [Integrated game](LOCKDOWN/lockdown.py) | The best five kill counts appear after [defeat](evidence/scores.png) or [escape](evidence/win.png). Closing the game clears the session. |

![A walker in the beam](evidence/play.png)

### Run and verify

Use Python 3.12. Run the following in the root of a clone on master, main or pesto.

```sh
python -m pip install -r requirements.txt
python check_game.py
python LOCKDOWN/lockdown.py
```

Click to start. Move with WASD, aim with the mouse, fire with a left click and return to the menu with Escape. The test drives selected game states directly and renders the result screens. It does not play an entire round. Use `python check_game.py --capture` to recreate the screenshots.

## Seven Git tasks

The [course exercise](https://advancedprogrammingsrh.github.io/version-control.html) uses pancakes. This repository keeps the existing spaghetti recipe and original Pasta history. The local exercise started with git init -b master my-recipes, then imported the existing Pasta commit.

| Step | Action | Check |
|---|---|---|
| 1 | Initialise my-recipes and import the previous recipe | Original Pasta commit 556dbc5 |
| 2 | Stage and commit pancakes.txt | [Basic batter](https://github.com/Kr1sh69/Pasta/commit/96f11f81bb451d316f6dae7efd9bbfbf85fb3837) |
| 3 | Add chocolate chips and commit | [Recipe change](https://github.com/Kr1sh69/Pasta/commit/b84f085410391c6295b721d5388c4466eac2a53c) |
| 4 | Create vegan and substitute banana, oat milk and dairy-free chocolate | [Vegan version](https://github.com/Kr1sh69/Pasta/tree/vegan) |
| 5 | Switch to master and check that egg and milk remain | [Before the merge](evidence/before-merge.txt) |
| 6 | Merge vegan with --no-ff and inspect both parents | [Merge](https://github.com/Kr1sh69/Pasta/commit/e3cbb3ea19333e7005fba375ef9b8e0fc16f75e5) |
| 7 | Delete the tracked recipe, restore it with git restore and compare hashes | [Local terminal record](evidence/recovery.txt) |

The terminal record uses local commit IDs. GitHub recreated those commits through its Git API, so commit metadata and IDs differ. The restored file’s blob hash stays identical. To inspect the published graph from a fresh clone, run `git log --oneline --graph --all`. To inspect just the gameplay changes, run `git diff origin/original origin/game-v3 -- LOCKDOWN/lockdown.py`.

## Portfolio and course checklist

Open [docs/index.html](docs/index.html) locally after downloading the project. Its second page covers my interests in automation and vision, the pen exercise and the [DiscLine brake disc project](https://kr1sh69.github.io/inkline/).

- [Calendar](https://advancedprogrammingsrh.github.io/module.html), weeks 1–2. One-page game description, two-page portfolio, profile, screenshots and three Git versions.
- [Tools](https://advancedprogrammingsrh.github.io/tools.html). Speed, colour and session high scores are integrated into the game.
- Weeks 4–5. See [MES](https://github.com/Kr1sh69/MES) for the golden barrel merge, motor-power dashboard and [31 worked exercises](https://github.com/Kr1sh69/MES/tree/main/exercises).
- Week 6. The portfolio identifies brake discs as the next product. The final project remains separate.
- [Additional Python practice](practice/). Eleven groups covering 33 prompts, including local setup directions.

The original game was provided by the student. ChatGPT/Codex assisted with revisions, Git operations, checks, portfolio drafting and exercise explanations.
