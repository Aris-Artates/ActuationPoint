"""
=============================================================================
 ACTUATION POINT  //  a Corne+Dvorak infiltration typing trainer
=============================================================================

You are an infiltration robot hacking a corporate mainframe. Security
constructs descend toward your firewall, each carrying a payload string.
Type the payload — letters, symbols, modifier chords, arrows — to destroy
them before they breach the line.

The curriculum trains a 46-key Corne split keyboard running Dvorak with
GACS home-row mods and NAV/SYM/FN thumb layers. The game listens ONLY to
OS-level output — your firmware does the layer switching, exactly like real
typing. Any keyboard works, but the drills mirror that keymap.

HOW TO RUN
    pip install pygame        (Python <=3.13; on 3.14+ use: pip install pygame-ce)
    python ghost_protocol.py

CONTROLS
    Menu       ↑/↓ select level · ENTER jack in · ESC quit
    In game    just type the payloads
               first keystroke of a payload LOCKS the nearest matching enemy
               BACKSPACE releases the lock · ESC pauses
    Sniper     arrows walk the crosshair, ENTER executes
    Debrief    ENTER next · R retry · ESC menu

NOTES
    * Progress saves to actuation_save.json next to this file.
    * Levels unlock in order; accuracy-gate levels require a minimum
      accuracy to pass.
    * GUI/Alt chord levels (3.1c/3.1d): the OS may intercept Win+V,
      Alt+Tab, etc. The game auto-pauses when it loses focus.
    * Wrong keystroke = combo break + that enemy's progress resets.

MODULES
    ghost_protocol.py  Game: main loop, states, targeting/lock logic
    curriculum.py      pure data: every level and payload pool
    input_handler.py   pygame events -> canonical tokens; payload tokenizer
    enemies.py         Enemy subclasses + EnemyManager (spawning/collision)
    renderer.py        all drawing
    levels.py          progression, stats, JSON save
    audio.py           procedural beeps (optional; silent if no audio)
=============================================================================
"""

import sys

import pygame

from audio import SoundBank
from curriculum import LEVELS
from enemies import EnemyManager, SniperSentry, ARROW_DELTAS
from input_handler import InputHandler
from levels import LevelManager, SessionStats, validate_curriculum
from renderer import Renderer, W, H, BASELINE_Y, PAL

FPS = 60
MAX_HP = 100
# If True, a wrong keystroke also drops the target lock. The default keeps
# the lock so you can immediately retry the payload (progress still resets).
UNLOCK_ON_MISS = False


class Game:
    """Main loop, scene state machine, and the targeting/lock mechanic."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("ACTUATION POINT // corne·dvorak trainer")
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.input = InputHandler()
        self.sound = SoundBank()
        self.level_mgr = LevelManager()

        self.state = "menu"     # menu|brief|play|pause|debrief|gameover
        self.menu_index = self.level_mgr.order.index(
            self.level_mgr.first_incomplete())

        # Per-run state (populated by start_level).
        self.level_id = None
        self.level = None
        self.manager = None
        self.stats = SessionStats()
        self.hp = MAX_HP
        self.max_hp = MAX_HP
        self.locked = None      # enemy currently receiving input
        self.debrief = {}

    # ------------------------------------------------------------------
    # level lifecycle
    # ------------------------------------------------------------------
    def start_level(self, level_id):
        self.level_id = level_id
        self.level = LEVELS[level_id]
        play_rect = pygame.Rect(30, 56, W - 60, BASELINE_Y - 56)
        self.manager = EnemyManager(self.level, play_rect, BASELINE_Y)
        self.stats = SessionStats()
        self.hp = MAX_HP
        self.locked = None
        self.renderer.effects.clear()
        self.state = "play"

    def finish_level(self, success, reason=""):
        self.debrief = {"success": success, "reason": reason}
        if success:
            self.level_mgr.complete(self.level_id, self.stats)
            self.sound.play("win")
        else:
            self.sound.play("lose")
        self.state = "debrief"

    # ------------------------------------------------------------------
    # targeting mechanic
    # ------------------------------------------------------------------
    def handle_token(self, token):
        """Route one canonical input token into the lock/match system."""
        # Locked target gets first claim on every keystroke.
        if self.locked and self.locked.alive:
            if self.locked.expected() == token:
                self._hit(self.locked, token)
            else:
                self._miss(self.locked)
            return

        # No lock: the first keystroke of a payload acquires one. Among all
        # enemies whose NEXT expected token matches, lock the one closest to
        # the firewall (largest y) — the most dangerous target.
        candidates = [e for e in self.manager.enemies if e.expected() == token]
        if candidates:
            target = max(candidates, key=lambda e: e.y)
            self.locked = target
            self._hit(target, token)
        else:
            self._miss(None)  # stray keystroke: nothing matches

    def _hit(self, enemy, token):
        self.stats.hits += 1
        self.stats.combo += 1
        self.stats.best_combo = max(self.stats.best_combo, self.stats.combo)
        mult = self.stats.multiplier()
        self.stats.score += 10 * mult
        self.renderer.add_spark(enemy.x, enemy.y)
        self.sound.play("hit")

        # Sniper mode: correct arrows also walk the crosshair on the grid.
        if isinstance(enemy, SniperSentry) and token in ARROW_DELTAS:
            self.manager.move_crosshair(token)

        result = enemy.advance()
        if result == "stage":
            self.renderer.add_stage_break(enemy.x, enemy.y)
            self.sound.play("stage")
        elif result == "dead":
            # Kill bonus scales with payload size, level speed, and combo —
            # the score = accuracy x speed x combo idea, per kill.
            bonus = int(enemy.total_tokens() * 5 * (1 + self.level["speed"])) * mult
            self.stats.score += bonus
            self.stats.destroyed += 1
            self.manager.destroyed += 1
            self.manager.remove(enemy)
            self.renderer.add_kill(enemy.x, enemy.y, (0, 229, 255))
            self.renderer.add_popup(enemy.x, enemy.y, f"+{bonus}", PAL["green"])
            self.sound.play("kill")
            self.locked = None
            if isinstance(enemy, SniperSentry):
                self.manager.reset_crosshair()

    def _miss(self, enemy):
        self.stats.misses += 1
        self.stats.combo = 0
        self.sound.play("miss")
        self.renderer.shake(2)
        if enemy is not None:
            enemy.reset_progress()  # flashes red via flash_timer
            if isinstance(enemy, SniperSentry):
                self.manager.reset_crosshair()
            if UNLOCK_ON_MISS:
                self.locked = None

    # ------------------------------------------------------------------
    # per-frame updates
    # ------------------------------------------------------------------
    def update_play(self, dt):
        self.stats.elapsed += dt
        for kind, enemy in self.manager.update(dt):
            if kind == "breach":
                self.hp -= enemy.damage
                self.stats.breached += 1
                self.renderer.add_breach(enemy.x)
                self.renderer.shake(8)
                self.sound.play("breach")
                if enemy is self.locked:
                    self.locked = None
            elif kind == "fired":  # sniper sentry finished charging
                self.hp -= enemy.damage
                self.renderer.add_popup(enemy.x, enemy.y, "SNIPED", PAL["red"])
                self.renderer.shake(8)
                self.sound.play("breach")

        if self.locked and not self.locked.alive:
            self.locked = None

        if self.hp <= 0:
            self.sound.play("lose")
            self.state = "gameover"
            return

        # Win conditions.
        m = self.manager
        if m.survive_mode:
            if m.elapsed >= m.survive_seconds:
                self.finish_level(True)
        elif m.all_spawned() and m.field_clear():
            target = self.level.get("accuracy_target")
            if target and self.stats.accuracy < target:
                self.finish_level(
                    False,
                    f"accuracy {self.stats.accuracy * 100:.1f}% — "
                    f"needed {target * 100:.0f}%")
            else:
                self.finish_level(True)

    # ------------------------------------------------------------------
    # event handling per state
    # ------------------------------------------------------------------
    def handle_event(self, ev):
        if ev.type == pygame.QUIT:
            return False

        # Auto-pause when the OS steals focus (Alt-Tab, Win+V popups...).
        if self.state == "play" and ev.type == getattr(
                pygame, "WINDOWFOCUSLOST", pygame.USEREVENT - 1):
            self.state = "pause"
            return True

        if ev.type != pygame.KEYDOWN:
            return True

        if self.state == "menu":
            if ev.key == pygame.K_ESCAPE:
                return False
            if ev.key == pygame.K_UP:
                self.menu_index = max(0, self.menu_index - 1)
                self.sound.play("ui")
            elif ev.key == pygame.K_DOWN:
                self.menu_index = min(len(self.level_mgr.order) - 1,
                                      self.menu_index + 1)
                self.sound.play("ui")
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                lid = self.level_mgr.order[self.menu_index]
                if self.level_mgr.is_unlocked(lid):
                    self.level_id = lid
                    self.level = LEVELS[lid]
                    self.state = "brief"
                    self.sound.play("ui")
                else:
                    self.sound.play("miss")

        elif self.state == "brief":
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.start_level(self.level_id)
            elif ev.key == pygame.K_ESCAPE:
                self.state = "menu"

        elif self.state == "play":
            if ev.key == pygame.K_ESCAPE:
                self.state = "pause"
            elif ev.key == pygame.K_BACKSPACE:
                self.locked = None  # manual lock release (thumb cluster key)
            else:
                token = self.input.match_action(ev)
                if token is not None:
                    self.handle_token(token)

        elif self.state == "pause":
            if ev.key == pygame.K_ESCAPE:
                self.state = "play"
            elif ev.key == pygame.K_q:
                self.state = "menu"

        elif self.state == "debrief":
            if ev.key == pygame.K_r:
                self.start_level(self.level_id)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.debrief["success"]:
                    nxt = self.level_mgr.next_level_id(self.level_id)
                    if nxt and self.level_mgr.is_unlocked(nxt):
                        self.level_id = nxt
                        self.level = LEVELS[nxt]
                        self.menu_index = self.level_mgr.order.index(nxt)
                        self.state = "brief"
                    else:
                        self.state = "menu"
                else:
                    self.start_level(self.level_id)
            elif ev.key == pygame.K_ESCAPE:
                self.state = "menu"

        elif self.state == "gameover":
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.start_level(self.level_id)
            elif ev.key == pygame.K_ESCAPE:
                self.state = "menu"

        return True

    # ------------------------------------------------------------------
    # main loop
    # ------------------------------------------------------------------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            for ev in pygame.event.get():
                running = self.handle_event(ev)
                if not running:
                    break

            self.renderer.update(dt)
            if self.state == "play":
                self.update_play(dt)

            if self.state == "menu":
                self.renderer.draw_menu(self)
            elif self.state == "brief":
                self.renderer.draw_brief(self)
            elif self.state in ("play", "pause"):
                self.renderer.draw_play(self)
                if self.state == "pause":
                    self.renderer.draw_pause()
            elif self.state == "debrief":
                self.renderer.draw_debrief(self)
            elif self.state == "gameover":
                self.renderer.draw_game_over(self)

            pygame.display.flip()

        pygame.quit()


def main():
    problems = validate_curriculum()
    if problems:
        print("Curriculum validation failed:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    Game().run()


if __name__ == "__main__":
    main()
