# LOCKDOWN — Blackridge PD

A 2D top-down survival-horror shooter made with **Python + Pygame**.

## Game concept

An outbreak has torn through the Blackridge Police Department and you are the last
officer on the floor. The power is out, so your **flashlight** is the only light —
you can only see the slice of the room the beam is pointing at; everything else is
darkness. Fight the walkers and runners, **kill the boss (the Warden)** so it drops
the **keycard**, then grab the keycard and **reach the exit** to escape.

**Controls:** `WASD` move · mouse aim · left click shoot · `Esc` menu.

## How to run

Requires Python 3.8+ and Pygame.

```bash
pip install pygame
python lockdown.py
```

Keep the `assets/` folder next to `lockdown.py` — the game loads its sound effects
from `assets/sounds/`. (If the folder is missing, the game still runs, just silently.)

```
LOCKDOWN/
├── lockdown.py
├── README.md
└── assets/
    └── sounds/   shoot.wav  hit.wav  pickup.wav  hurt.wav  charge.wav  win.wav  lose.wav
```

## Custom classes (6)

| Class | Purpose |
| --- | --- |
| `Player` | You: WASD movement (wall-aware), mouse aiming, a fire-rate-limited pistol, health/ammo. |
| `Zombie` | Base enemy AI — sleeps until it sees or hears you, then chases and bites (Walker + Runner variants). |
| `Warden(Zombie)` | The **boss** — *inherits* `Zombie` and adds a telegraphed **charge attack** (stalk → windup → charge → slam → recover) plus a health bar, and drops the keycard when killed. |
| `Bullet` | A projectile that flies forward and dies on walls or timeout. |
| `Pickup` | Floor items — ammo, medkit and the keycard — each with its own effect. |
| `Particle` | Blood and muzzle-spark effects that drift and fade. |

## Additional features

- **Line-of-sight darkness** — a flashlight cone is the core mechanic; enemies lurk unseen in the dark.
- **A boss with a charge attack** built through class **inheritance**.
- **Sound-aware AI** — zombies wake when they see you *or* hear a gunshot nearby.
- **Randomized supplies** — besides the fixed pickups on the map, extra ammo and medkits spawn on random floor tiles every run, so no two attempts are the same.
- **Objective loop + HUD** — kill the boss for the keycard, then reach the (locking/unlocking) exit; the HUD shows health, ammo, the current objective and kills.
- **Effects** — particle blood and muzzle sparks, a red damage flash, bobbing pickups, and a custom crosshair.

## Assets (sound effects)

All sounds live in `assets/sounds/` as `.wav` files:

| File | When it plays |
| --- | --- |
| `shoot.wav` | firing the pistol |
| `hit.wav` | a bullet strikes a zombie |
| `pickup.wav` | collecting ammo / medkit / keycard |
| `hurt.wav` | you take damage |
| `charge.wav` | the Warden begins a charge |
| `win.wav` | you escape |
| `lose.wav` | you are overrun |

## Tweaking

The knobs live at the top of `lockdown.py`: `START_HP` / `START_AMMO`, the `KINDS`
table (each zombie's hp, speed, sight, damage, size), the `LEVEL` text map (add or
move `W` `R` `G` `A` `H` to change spawns), the `CHARGE_*` values (boss feel), and
`DARKNESS` / `LIGHT_LEN` (how dark it is and how far you can see).
