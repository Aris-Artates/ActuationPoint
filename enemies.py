"""
ACTUATION POINT — enemies and spawning.

Enemy: position + payload stages + typed-progress state. Subclasses only
change movement/shape/damage; all matching logic is shared.

EnemyManager: pulls payloads from the level's spawn_pool (shuffled, cycled),
spawns on a timer that tightens as the level progresses, moves everything,
and reports baseline breaches (the player's firewall line) upward.
"""

import math
import random

from input_handler import to_stages

ARROW_DELTAS = {  # sniper grid: how each arrow token moves the crosshair
    "<up>": (0, -1), "<down>": (0, 1), "<left>": (-1, 0), "<right>": (1, 0),
}


class Enemy:
    kind = "drone"
    damage = 10          # HP the player loses if this reaches the baseline
    radius = 22          # collision/draw size hint for the renderer

    def __init__(self, x, y, stages, speed):
        self.x = x
        self.y = y
        self.spawn_x = x
        self.stages = stages          # list of token lists (1+ shield layers)
        self.stage_idx = 0
        self.token_idx = 0
        self.speed = speed            # px/sec descent
        self.age = 0.0
        self.alive = True
        self.flash_timer = 0.0        # >0: renderer draws the red miss flash

    # ---- payload progress -------------------------------------------------
    @property
    def tokens(self):
        return self.stages[self.stage_idx]

    def expected(self):
        """The next token this enemy will accept, or None if dead."""
        if not self.alive:
            return None
        return self.tokens[self.token_idx]

    def advance(self):
        """Register one correct token. Returns 'token' | 'stage' | 'dead'."""
        self.token_idx += 1
        if self.token_idx < len(self.tokens):
            return "token"
        # Stage complete: shield layer down.
        self.stage_idx += 1
        self.token_idx = 0
        if self.stage_idx < len(self.stages):
            return "stage"
        self.alive = False
        return "dead"

    def reset_progress(self):
        """Wrong keystroke: current stage's progress resets (stages already
        broken stay broken — bosses don't regrow shields)."""
        self.token_idx = 0
        self.flash_timer = 0.35

    def total_tokens(self):
        return sum(len(s) for s in self.stages)

    # ---- movement ---------------------------------------------------------
    def update(self, dt):
        self.age += dt
        self.y += self.speed * dt
        if self.flash_timer > 0:
            self.flash_timer -= dt


class Drone(Enemy):
    """Standard security drone: descends with a lateral sine sway."""
    kind = "drone"
    damage = 10

    def update(self, dt):
        super().update(dt)
        self.x = self.spawn_x + math.sin(self.age * 1.6) * 28


class IceWall(Enemy):
    """ICE barrier: slow, wide, hits the firewall harder."""
    kind = "ice"
    damage = 15
    radius = 30

    def __init__(self, x, y, stages, speed):
        super().__init__(x, y, stages, speed * 0.75)


class StealthSentry(Enemy):
    """Stealth sentry: drifts and fades in/out. Always targetable — the
    challenge is reading the payload during visibility windows."""
    kind = "sentry"
    damage = 12

    def update(self, dt):
        super().update(dt)
        self.x = self.spawn_x + math.sin(self.age * 0.7) * 60

    @property
    def visibility(self):
        """0.3..1.0 alpha factor for the renderer."""
        return 0.3 + 0.7 * abs(math.sin(self.age * 1.1))


class SniperSentry(Enemy):
    """Sniper-mode target: stationary on the targeting grid. Its payload is
    an arrow path + <enter>; the EnemyManager places it on the exact cell
    the path leads to from the crosshair's center start. Instead of
    descending, it charges a shot — if the charge completes, the player
    takes damage and it re-arms."""
    kind = "sniper"
    damage = 12
    CHARGE_TIME = 10.0

    def __init__(self, x, y, stages, speed):
        super().__init__(x, y, stages, 0.0)   # does not descend
        self.cell = (0, 0)                     # set by EnemyManager
        self.charge = 0.0
        self.charge_rate = max(speed, 0.4)

    def update(self, dt):
        self.age += dt
        if self.flash_timer > 0:
            self.flash_timer -= dt
        self.charge += dt * self.charge_rate
        # Game polls fired() each frame; charge resets there.

    def fired(self):
        if self.charge >= self.CHARGE_TIME:
            self.charge = 0.0
            return True
        return False


class Boss(Enemy):
    """Warden-class construct: huge, slow, multi-stage shields."""
    kind = "boss"
    damage = 25
    radius = 46

    def __init__(self, x, y, stages, speed):
        super().__init__(x, y, stages, speed * 0.6)

    def update(self, dt):
        super().update(dt)
        self.x = self.spawn_x + math.sin(self.age * 0.5) * 40


ENEMY_CLASSES = {
    "drone": Drone,
    "ice": IceWall,
    "sentry": StealthSentry,
    "sniper": SniperSentry,
    "boss": Boss,
}

BASE_SPEED = 26.0  # px/sec at level speed 1.0, before difficulty ramp

# Sniper targeting grid. Cell geometry lives here (not the renderer) because
# spawn placement needs pixel positions for lock beams and kill effects.
GRID_COLS, GRID_ROWS = 7, 5
GRID_START = (3, 2)      # crosshair home cell (center)
CELL_W, CELL_H = 100, 80
GRID_X0 = (1280 - GRID_COLS * CELL_W) // 2
GRID_Y0 = 110


def grid_center(cell):
    """Pixel center of a grid cell."""
    return (GRID_X0 + cell[0] * CELL_W + CELL_W // 2,
            GRID_Y0 + cell[1] * CELL_H + CELL_H // 2)


class EnemyManager:
    """Spawning, movement, and baseline collision for one level run."""

    def __init__(self, level, play_rect, baseline_y):
        self.level = level
        self.play_rect = play_rect
        self.baseline_y = baseline_y
        self.enemies = []
        self.spawned = 0
        self.destroyed = 0
        self.breached = 0
        self.elapsed = 0.0
        self.spawn_timer = 1.0  # short grace period before the first spawn

        self.enemy_cls = ENEMY_CLASSES[level["enemy_type"]]
        self.spawn_count = level["spawn_count"]
        self.survive_mode = level["win_condition"] == "survive_time"
        self.survive_seconds = level.get("survive_seconds", 0)
        self.max_concurrent = level.get(
            "max_concurrent", 3 if level["phase"] == 1 else 4)

        # Shuffled bag of payload specs; refilled when empty so long levels
        # cycle the whole pool instead of repeating one payload.
        self._bag = []

        # Sniper-mode crosshair state (grid cells).
        self.crosshair = list(GRID_START)

    # ---- difficulty ramp: speed up / spawn faster as the level progresses.
    def _progress(self):
        if self.survive_mode:
            return min(self.elapsed / max(self.survive_seconds, 1), 1.0)
        return min(self.spawned / max(self.spawn_count, 1), 1.0)

    def current_speed(self):
        return BASE_SPEED * self.level["speed"] * (1.0 + 0.4 * self._progress())

    def _spawn_interval(self):
        base = max(1.1, min(3.2, 2.6 / max(self.level["speed"], 0.1)))
        return base * (1.0 - 0.35 * self._progress())

    # ---- spawning ---------------------------------------------------------
    def _next_payload(self):
        if not self._bag:
            self._bag = list(self.level["spawn_pool"])
            random.shuffle(self._bag)
        return self._bag.pop()

    def _spawn(self):
        spec = self._next_payload()
        stages = to_stages(spec)
        margin = 90
        x = random.uniform(self.play_rect.left + margin,
                           self.play_rect.right - margin)
        enemy = self.enemy_cls(x, self.play_rect.top - 30, stages,
                               self.current_speed())
        if isinstance(enemy, SniperSentry):
            # Place the sentry on the exact cell its arrow path reaches from
            # the crosshair start, so the visual matches the required input.
            col, row = GRID_START
            for tok in stages[0]:
                dc, dr = ARROW_DELTAS.get(tok, (0, 0))
                col += dc
                row += dr
            enemy.cell = (max(0, min(GRID_COLS - 1, col)),
                          max(0, min(GRID_ROWS - 1, row)))
            enemy.x, enemy.y = grid_center(enemy.cell)
        self.enemies.append(enemy)
        self.spawned += 1

    def all_spawned(self):
        return not self.survive_mode and self.spawned >= self.spawn_count

    def field_clear(self):
        return not self.enemies

    # ---- sniper crosshair ---------------------------------------------
    def move_crosshair(self, token):
        dc, dr = ARROW_DELTAS.get(token, (0, 0))
        self.crosshair[0] = max(0, min(GRID_COLS - 1, self.crosshair[0] + dc))
        self.crosshair[1] = max(0, min(GRID_ROWS - 1, self.crosshair[1] + dr))

    def reset_crosshair(self):
        self.crosshair = list(GRID_START)

    # ---- per-frame update ---------------------------------------------
    def update(self, dt):
        """Move/spawn. Returns list of events: ('breach'|'fired', enemy)."""
        self.elapsed += dt
        events = []

        want_more = (self.survive_mode and self.elapsed < self.survive_seconds) \
            or (not self.survive_mode and self.spawned < self.spawn_count)
        if want_more and len(self.enemies) < self.max_concurrent:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self._spawn()
                self.spawn_timer = self._spawn_interval()

        for enemy in list(self.enemies):
            enemy.update(dt)
            if isinstance(enemy, SniperSentry):
                if enemy.fired():
                    events.append(("fired", enemy))
                continue
            if enemy.y + enemy.radius >= self.baseline_y:
                # Reached the firewall: player takes damage, enemy despawns.
                events.append(("breach", enemy))
                self.breached += 1
                self.enemies.remove(enemy)
        return events

    def remove(self, enemy):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
