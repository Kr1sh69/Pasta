"""
LOCKDOWN - Blackridge PD   (single file; run: pip install pygame, then python lockdown.py)
Escape a dark precinct - your flashlight is the only light. Shoot walkers and runners,
kill the boss (the Warden) to drop the keycard, then reach the exit.
Controls: WASD move - mouse aim - click shoot - Esc menu.
Custom classes: Player, Zombie, Warden(Zombie) boss+charge, Bullet, Pickup, Particle.
Sound effects load from assets/sounds/*.wav; effects: particles, hurt flash, darkness.
"""

import os
import math
import random
import pygame

TILE = 32
COLS, ROWS = 30, 17
PLAY_W, PLAY_H = COLS * TILE, ROWS * TILE
SCREEN_W, SCREEN_H = PLAY_W, PLAY_H + 52
FPS = 60
PLAYER_SPEED, PLAYER_R = 225, 13
START_HP, START_AMMO = 100, 14
BULLET_SPEED, BULLET_LIFE = 640, 0.9
FIRE_COOLDOWN = 0.12
NOISE_RADIUS = 300
LIGHT_LEN, SPREAD, DARKNESS = 320, 0.42, 230
CHARGE_COOLDOWN, CHARGE_RANGE = 3.5, 430          # Warden: wait time, trigger range
CHARGE_WINDUP, CHARGE_TIME, CHARGE_RECOVER = 0.5, 0.55, 0.8
CHARGE_MULT, SLAM_DAMAGE = 3.4, 26                # lunge speed x base, slam hit
SOLID = "#o"

# each zombie kind: hp, speed, sight, damage-per-second, radius
KINDS = {
    "W": {"hp": 3,  "speed": 120,  "sight": 190,  "dmg": 42, "r": 13},
    "R": {"hp": 2,  "speed": 110, "sight": 240,  "dmg": 32, "r": 11},
    "G": {"hp": 32, "speed": 85,  "sight": 9999, "dmg": 45, "r": 22},
}

OFFICER_BLUE = (60, 211, 240)
BULLET_TRAIL = (250, 220, 120)
BLOOD = (150, 20, 25)
DOOR_OPEN, DOOR_LOCKED = (90, 225, 120), (215, 60, 55)
ZOMBIE_COLORS = {"W": (84, 118, 70), "R": (120, 150, 62), "G": (120, 58, 58)}
PICKUP_COLORS = {"A": (210, 180, 70), "H": (225, 225, 225), "K": (110, 220, 255)}

# the floor as text (edit to add zombies/items):
# # wall  o crate  . floor  P player  E exit  W walker  R runner  G Warden  A ammo  H medkit
LEVEL = [
    "#############EE###############",
    "#............................#",
    "#..oo..................oo....#",
    "#..oo..................oo....#",
    "#............................#",
    "#.....W..............R.......#",
    "#............................#",
    "#.........ooooooooo..........#",
    "#............................#",
    "#.............G..............#",
    "#...A..............H.........#",
    "#.......W............R.......#",
    "#..oo..................oo....#",
    "#..oo..................oo....#",
    "#............................#",
    "#.............P..............#",
    "##############################",
]
assert len(LEVEL) == ROWS and all(len(r) == COLS for r in LEVEL), "bad map size"

pygame.mixer.pre_init(22050, -16, 1)
pygame.init()
AUDIO = pygame.mixer.get_init() is not None
WIN = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("LOCKDOWN - Blackridge PD")
pygame.mouse.set_visible(False)
SMALL_FONT, MEDIUM_FONT = pygame.font.SysFont(None, 20), pygame.font.SysFont(None, 26)
BIG_FONT, TITLE_FONT = pygame.font.SysFont(None, 42), pygame.font.SysFont(None, 88)
world = pygame.Surface((PLAY_W, PLAY_H))

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
SOUNDS = {}

def load_sounds():                              # load the sound effects from assets/sounds/
    if not AUDIO: return
    for name in ("shoot", "hit", "pickup", "hurt", "charge", "win", "lose"):
        try:
            SOUNDS[name] = pygame.mixer.Sound(os.path.join(ASSET_DIR, "sounds", name + ".wav"))
        except Exception:
            SOUNDS[name] = None                 # missing file -> that effect is silent
def play(name):
    s = SOUNDS.get(name)
    if s is not None: s.play()

load_sounds()

def rect_hits_wall(rect):
    x0, x1 = max(rect.left // TILE, 0), min((rect.right - 1) // TILE, COLS - 1)
    y0, y1 = max(rect.top // TILE, 0), min((rect.bottom - 1) // TILE, ROWS - 1)
    for ty in range(y0, y1 + 1):
        for tx in range(x0, x1 + 1):
            if g["grid"][ty][tx] in SOLID: return True
    return False
def move_entity(pos, r, step):
    if step.x and not rect_hits_wall(pygame.Rect(round(pos.x + step.x) - r, round(pos.y) - r, r * 2, r * 2)): pos.x += step.x
    if step.y and not rect_hits_wall(pygame.Rect(round(pos.x) - r, round(pos.y + step.y) - r, r * 2, r * 2)): pos.y += step.y
def solid_at(x, y):
    tx, ty = int(x // TILE), int(y // TILE)
    if not (0 <= tx < COLS and 0 <= ty < ROWS): return True
    return g["grid"][ty][tx] in SOLID

class Particle:
    def __init__(self, pos, vel, life, color, radius):
        self.pos, self.vel = pygame.Vector2(pos), pygame.Vector2(vel)
        self.life, self.max_life, self.color, self.radius = life, life, color, radius
    def update(self, dt):
        self.pos += self.vel * dt
        self.vel *= 0.86
        self.life -= dt
        return self.life > 0
    def draw(self):
        r = max(1, int(self.radius * self.life / self.max_life))
        pygame.draw.circle(world, self.color, self.pos, r)
    @staticmethod
    def burst(pos, n, color, spd=(20, 140), life=(0.25, 0.6), rad=(2, 4)):
        out = []
        for _ in range(n):
            a = random.uniform(0, 6.283)
            v = pygame.Vector2(math.cos(a), math.sin(a)) * random.uniform(*spd)
            out.append(Particle(pos, v, random.uniform(*life), color, random.randint(*rad)))
        return out
class Bullet:
    def __init__(self, pos, vel):
        self.pos, self.vel, self.life = pygame.Vector2(pos), pygame.Vector2(vel), BULLET_LIFE
    def update(self, dt):
        self.pos += self.vel * dt
        self.life -= dt
        return self.life > 0 and not solid_at(self.pos.x, self.pos.y)
    def draw(self):
        pygame.draw.line(world, BULLET_TRAIL, self.pos, self.pos - self.vel * 0.02, 3)
class Pickup:
    def __init__(self, pos, kind):
        self.pos, self.kind = pygame.Vector2(pos), kind
    def apply(self, player):
        if self.kind == "A": player.ammo = min(36, player.ammo + 8)
        elif self.kind == "H": player.hp = min(100, player.hp + 30)
        return self.kind
    def draw(self, t):
        y = self.pos.y + math.sin(t * 4) * 2
        pygame.draw.rect(world, PICKUP_COLORS[self.kind], (self.pos.x - 7, y - 5, 14, 10))
        pygame.draw.rect(world, (25, 25, 25), (self.pos.x - 7, y - 5, 14, 10), 2)
class Player:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.hp, self.ammo, self.angle = START_HP, START_AMMO, 0.0
        self.fire_cd, self.hurt_flash = 0.0, 0.0
    def update(self, dt):
        self.fire_cd = max(0.0, self.fire_cd - dt)
        self.hurt_flash = max(0.0, self.hurt_flash - dt)
        keys = pygame.key.get_pressed()
        step = pygame.Vector2(keys[pygame.K_d] - keys[pygame.K_a], keys[pygame.K_s] - keys[pygame.K_w])
        if step.length_squared() > 0: move_entity(self.pos, PLAYER_R, step.normalize() * PLAYER_SPEED * dt)
        aim = pygame.Vector2(pygame.mouse.get_pos()) - self.pos
        self.angle = math.atan2(aim.y, aim.x)
    def shoot(self):
        if self.ammo <= 0 or self.fire_cd > 0: return None
        self.ammo -= 1
        self.fire_cd = FIRE_COOLDOWN
        d = pygame.Vector2(math.cos(self.angle), math.sin(self.angle))
        return Bullet(self.pos + d * (PLAYER_R + 7), d * BULLET_SPEED)
    def hurt(self, amount):
        self.hp -= amount
        self.hurt_flash = 0.15
    def draw(self):
        tip = self.pos + pygame.Vector2(math.cos(self.angle), math.sin(self.angle)) * (PLAYER_R + 10)
        pygame.draw.line(world, (200, 200, 190), self.pos, tip, 4)
        pygame.draw.circle(world, OFFICER_BLUE, self.pos, PLAYER_R)
        pygame.draw.circle(world, (22, 36, 62), self.pos, PLAYER_R, 2)
class Zombie:
    def __init__(self, pos, kind):
        s = KINDS[kind]
        self.pos, self.kind = pygame.Vector2(pos), kind
        self.hp, self.r, self.speed = s["hp"], s["r"], s["speed"]
        self.sight, self.dmg = s["sight"], s["dmg"]
        self.aggro, self.flash = (kind == "G"), 0.0
    def hit(self, dmg):
        self.hp -= dmg
        self.aggro, self.flash = True, 0.1
        return self.hp <= 0
    def update(self, dt, player):
        self.flash = max(0.0, self.flash - dt)
        dist = self.pos.distance_to(player.pos)
        if dist < self.sight: self.aggro = True
        if self.aggro and dist > 1: move_entity(self.pos, self.r, (player.pos - self.pos).normalize() * self.speed * dt)
        if dist < self.r + PLAYER_R: player.hurt(self.dmg * dt)
    def draw(self):
        col = (235, 235, 235) if self.flash > 0 else ZOMBIE_COLORS[self.kind]
        pygame.draw.circle(world, col, self.pos, self.r)
        pygame.draw.circle(world, (25, 32, 22), self.pos, self.r, 2)
class Warden(Zombie):
    def __init__(self, pos):
        super().__init__(pos, "G")
        self.max_hp = self.hp
        self.state, self.timer, self.charge_cd = "stalk", 0.0, CHARGE_COOLDOWN
        self.charge_dir, self.slammed = pygame.Vector2(1, 0), False
    def update(self, dt, player):
        self.flash = max(0.0, self.flash - dt)
        dist = self.pos.distance_to(player.pos)
        if self.state == "stalk":
            if dist > 1: move_entity(self.pos, self.r, (player.pos - self.pos).normalize() * self.speed * dt)
            self.charge_cd -= dt
            if self.charge_cd <= 0 and dist < CHARGE_RANGE:
                self.state, self.timer, self.slammed = "windup", CHARGE_WINDUP, False
                self.charge_dir = (player.pos - self.pos).normalize() if dist > 0 else pygame.Vector2(1, 0)
                play("charge")
        elif self.state == "windup":
            self.timer -= dt
            if self.timer <= 0: self.state, self.timer = "charge", CHARGE_TIME
        elif self.state == "charge":
            before = self.pos.copy()
            move_entity(self.pos, self.r, self.charge_dir * self.speed * CHARGE_MULT * dt)
            self.timer -= dt
            if dist < self.r + PLAYER_R and not self.slammed:
                player.hurt(SLAM_DAMAGE)
                self.state, self.timer, self.slammed = "recover", CHARGE_RECOVER, True
            elif (self.pos - before).length() < 0.5 or self.timer <= 0: self.state, self.timer = "recover", CHARGE_RECOVER
        elif self.state == "recover":
            self.timer -= dt
            if self.timer <= 0: self.state, self.charge_cd = "stalk", CHARGE_COOLDOWN
        if dist < self.r + PLAYER_R: player.hurt(self.dmg * dt)
    def draw(self):
        if self.state == "windup": pygame.draw.circle(world, (255, 150, 90), self.pos, self.r + 3)   # telegraph glow
        col = (235, 235, 235) if self.flash > 0 else ZOMBIE_COLORS["G"]
        pygame.draw.circle(world, col, self.pos, self.r)
        pygame.draw.circle(world, (30, 12, 12), self.pos, self.r, 2)
        bar = 64 * max(0, self.hp) / self.max_hp
        pygame.draw.rect(world, (40, 20, 20), (self.pos.x - 32, self.pos.y - self.r - 13, 64, 6))
        pygame.draw.rect(world, (220, 60, 50), (self.pos.x - 32, self.pos.y - self.r - 13, bar, 6))

high_scores = []


def record_score(kills):
    """Keep the five best completed rounds for this session."""
    high_scores.append(kills)
    high_scores.sort(reverse=True)
    del high_scores[5:]


g = {"state": "MENU", "state_t": 0.0}

def scatter_pickups(grid, ppos, kind, n):       # drop n pickups on random floor tiles
    out = []
    for _ in range(n):
        for _try in range(40):
            tx, ty = random.randint(1, COLS - 2), random.randint(1, ROWS - 2)
            if grid[ty][tx] != ".": continue
            pos = pygame.Vector2(tx * TILE + 16, ty * TILE + 16)
            if pos.distance_to(pygame.Vector2(ppos)) < 80: continue   # not on top of the player
            out.append(Pickup(pos, kind))
            break
    return out

def new_game():
    grid = [list(row) for row in LEVEL]
    zombies, pickups, doors = [], [], []
    ppos = (PLAY_W / 2, PLAY_H / 2)
    for ty in range(ROWS):
        for tx in range(COLS):
            ch, cx, cy = grid[ty][tx], tx * TILE + 16, ty * TILE + 16
            if ch == "P": ppos = (cx, cy)
            elif ch == "G": zombies.append(Warden((cx, cy)))
            elif ch in "WR": zombies.append(Zombie((cx, cy), ch))
            elif ch in "AH": pickups.append(Pickup((cx, cy), ch))
            elif ch == "E": doors.append(pygame.Rect(tx * TILE, ty * TILE, TILE, TILE))
            if ch not in "#o": grid[ty][tx] = "."
    pickups += scatter_pickups(grid, ppos, "A", random.randint(2, 4))   # extra ammo, random spots
    pickups += scatter_pickups(grid, ppos, "H", random.randint(1, 3))   # extra medkits, random spots
    g["grid"], g["zombies"], g["pickups"], g["doors"] = grid, zombies, pickups, doors
    g["bullets"], g["particles"] = [], []
    g["key"], g["kills"], g["time"], g["hurt_cd"] = False, 0, 0.0, 0.0
    g["player"] = Player(ppos)
    g["state"] = "PLAY"
def fire():
    p = g["player"]
    b = p.shoot()
    if b is None: return
    g["bullets"].append(b)
    play("shoot")
    d = pygame.Vector2(math.cos(p.angle), math.sin(p.angle))
    g["particles"] += Particle.burst(p.pos + d * (PLAYER_R + 10), 4, (255, 220, 140), (40, 120), (0.05, 0.15), (1, 2))
    for z in g["zombies"]:
        if p.pos.distance_to(z.pos) < NOISE_RADIUS: z.aggro = True

def update_play(dt):
    p = g["player"]
    g["time"] += dt
    hp_before = p.hp
    p.update(dt)
    for z in g["zombies"]:
        z.update(dt, p)
    g["hurt_cd"] = max(0.0, g["hurt_cd"] - dt)
    if p.hp < hp_before and g["hurt_cd"] == 0:
        play("hurt")
        g["hurt_cd"] = 0.45
    if p.hp <= 0:
        g["state"], g["state_t"] = "DEAD", 0.0
        record_score(g["kills"])
        play("lose")
        return
    for b in g["bullets"][:]:
        if not b.update(dt):
            g["bullets"].remove(b)
            continue
        for z in g["zombies"]:
            if b.pos.distance_to(z.pos) < z.r + 3:
                g["particles"] += Particle.burst(b.pos, 6, BLOOD)
                if z.hit(1):
                    g["zombies"].remove(z)
                    g["kills"] += 1
                    g["particles"] += Particle.burst(z.pos, 14, BLOOD)
                    if isinstance(z, Warden): g["pickups"].append(Pickup(z.pos, "K"))
                play("hit")
                g["bullets"].remove(b)
                break
    for it in g["pickups"][:]:
        if p.pos.distance_to(it.pos) < PLAYER_R + 12:
            if it.apply(p) == "K": g["key"] = True
            g["pickups"].remove(it)
            play("pickup")
    g["particles"] = [pt for pt in g["particles"] if pt.update(dt)]
    if g["key"]:
        pr = pygame.Rect(round(p.pos.x) - PLAYER_R, round(p.pos.y) - PLAYER_R, PLAYER_R * 2, PLAYER_R * 2).inflate(10, 10)
        if any(pr.colliderect(d) for d in g["doors"]):
            g["state"], g["state_t"] = "WIN", 0.0
            record_score(g["kills"])
            play("win")

def draw_world():
    p = g["player"]
    for ty in range(ROWS):
        for tx in range(COLS):
            ch = g["grid"][ty][tx]
            rect = pygame.Rect(tx * TILE, ty * TILE, TILE, TILE)
            if ch in "#E": col = (66, 60, 54)
            elif ch == "o": col = (86, 62, 40)
            else: col = (30, 28, 26)
            pygame.draw.rect(world, col, rect)
            if ch != ".": pygame.draw.rect(world, (28, 25, 22), rect, 2)
    for d in g["doors"]:
        pygame.draw.rect(world, (44, 48, 58), d)
        pygame.draw.rect(world, DOOR_OPEN if g["key"] else DOOR_LOCKED, (d.x + 6, d.centery - 2, d.w - 12, 4))
    for it in g["pickups"]:
        it.draw(g["time"])
    for z in g["zombies"]:
        z.draw()
    for b in g["bullets"]:
        b.draw()
    for pt in g["particles"]:
        pt.draw()
    p.draw()
    ov = pygame.Surface((PLAY_W, PLAY_H), pygame.SRCALPHA)      # darkness + flashlight
    ov.fill((8, 8, 18, DARKNESS))
    cone = [p.pos]
    for k in range(9):
        a = p.angle - SPREAD + 2 * SPREAD * k / 8
        cone.append(p.pos + pygame.Vector2(math.cos(a), math.sin(a)) * LIGHT_LEN)
    pygame.draw.polygon(ov, (0, 0, 0, 0), cone)
    pygame.draw.circle(ov, (0, 0, 0, 0), p.pos, 60)
    world.blit(ov, (0, 0))

def draw_hud():
    p = g["player"]
    pygame.draw.rect(WIN, (14, 13, 15), (0, PLAY_H, SCREEN_W, SCREEN_H - PLAY_H))
    y = PLAY_H + 14
    frac = max(0, p.hp / 100)
    pygame.draw.rect(WIN, (50, 25, 25), (52, y, 180, 16))
    pygame.draw.rect(WIN, (int(210 - 130 * frac), int(60 + 150 * frac), 60), (52, y, int(180 * frac), 16))
    WIN.blit(MEDIUM_FONT.render("HP", True, (200, 195, 180)), (16, y))
    WIN.blit(MEDIUM_FONT.render(f"AMMO {p.ammo}", True, (210, 195, 150)), (250, y))
    obj = "REACH THE EXIT" if g["key"] else "KILL THE WARDEN"
    WIN.blit(MEDIUM_FONT.render(obj, True, (110, 230, 130) if g["key"] else (120, 200, 255)), (440, y))
    WIN.blit(SMALL_FONT.render(f"KILLS {g['kills']}", True, (150, 145, 135)), (880, y + 2))

def center_text(font, txt, col, cy):
    surf = font.render(txt, True, col)
    WIN.blit(surf, (SCREEN_W / 2 - surf.get_width() / 2, cy))

def draw_frame():
    state = g["state"]
    if state == "MENU":
        WIN.fill((13, 12, 15))
        center_text(TITLE_FONT, "LOCKDOWN", (200, 55, 45), 150)
        center_text(SMALL_FONT, "BLACKRIDGE PD    /    2026", (170, 165, 150), 535)
        center_text(MEDIUM_FONT, "BLACKRIDGE POLICE DEPARTMENT", (170, 165, 150), 230)
        center_text(SMALL_FONT, "WASD move   -   mouse aim   -   click shoot   -   Esc menu", (140, 136, 125), 290)
        if math.sin(pygame.time.get_ticks() / 300) > -0.3: center_text(BIG_FONT, "CLICK TO START", (225, 215, 190), 400)
    else:
        draw_world()
        WIN.fill((0, 0, 0))
        WIN.blit(world, (0, 0))
        if g["player"].hurt_flash > 0:
            flash = pygame.Surface((PLAY_W, PLAY_H), pygame.SRCALPHA)
            flash.fill((150, 0, 0, int(g["player"].hurt_flash * 400)))
            WIN.blit(flash, (0, 0))
        draw_hud()
        if state == "DEAD":
            center_text(TITLE_FONT, "YOU WERE OVERRUN", (210, 50, 40), 200)
            center_text(MEDIUM_FONT, "Click - retry     Esc - menu", (200, 190, 175), 300)
        elif state == "WIN":
            center_text(TITLE_FONT, "YOU ESCAPED", (120, 230, 140), 200)
            center_text(MEDIUM_FONT, f"Kills {g['kills']}     Click - menu", (200, 195, 180), 300)
        if state in ("DEAD", "WIN"):
            pygame.draw.rect(WIN, (17, 20, 27), (232, 358, 496, 96), border_radius=8)
            center_text(SMALL_FONT, "SESSION HIGH SCORES   /   KILLS", (160, 202, 220), 376)
            scores = "     ".join(f"#{i}  {v}" for i, v in enumerate(high_scores, 1))
            center_text(MEDIUM_FONT, scores, (242, 217, 153), 409)
    m = pygame.mouse.get_pos()
    pygame.draw.line(WIN, (230, 220, 185), (m[0] - 12, m[1]), (m[0] + 12, m[1]), 1)
    pygame.draw.line(WIN, (230, 220, 185), (m[0], m[1] - 12), (m[0], m[1] + 12), 1)

def main():
    clock = pygame.time.Clock()
    run = True
    while run:
        dt = min(clock.tick(FPS) / 1000, 0.033)
        state = g["state"]
        for event in pygame.event.get():
            if event.type == pygame.QUIT: run = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if state == "MENU": new_game()
                elif state == "PLAY" and event.button == 1: fire()
                elif state == "DEAD": new_game()
                elif state == "WIN": g["state"] = "MENU"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if state in ("PLAY", "DEAD"): g["state"] = "MENU"
        if g["state"] == "PLAY": update_play(dt)
        draw_frame()
        pygame.display.update()
    pygame.quit()

if __name__ == "__main__": main()
