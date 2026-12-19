"""Run without a monitor. Use --capture to export the tested screens."""
import os
import random
import sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from LOCKDOWN import lockdown as game


def capture(label):
    game.draw_frame()
    if "--capture" in sys.argv:
        game.pygame.image.save(game.WIN, str(Path(__file__).parent / "evidence" / (label + ".png")))


assert game.KINDS["W"]["speed"] == 120
assert game.OFFICER_BLUE == (60, 211, 240)
assert len(game.SOUNDS) == 7
random.seed(42)
capture("menu")
game.new_game()
game.update_play(1/60)
capture("play")
p = game.g["player"]
game.fire()
assert p.ammo == game.START_AMMO - 1
game.g["kills"] = 3
p.hp = 0
game.update_play(1/60)
assert game.g["state"] == "DEAD" and game.high_scores == [3]
capture("scores")
game.new_game()
game.g["player"].pos.update(game.g["doors"][0].center)
game.update_play(0)
assert game.g["state"] == "PLAY"
game.g["key"] = True
game.update_play(0)
assert game.g["state"] == "WIN" and game.high_scores == [3, 0]
capture("win")
for n in [2, 4, 1, 5, 6]:
    game.record_score(n)
assert game.high_scores == [6, 5, 4, 3, 2]
game.pygame.quit()
print("PASS: variants, sounds, shot, defeat, locked exit, escape, session ranking")
