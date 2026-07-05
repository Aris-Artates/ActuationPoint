"""
ACTUATION POINT — all rendering.

Nothing in here mutates game state (except its own transient effects list).
The Game hands the Renderer a reference to itself each frame; the Renderer
reads state and draws. Fonts fall back to pygame's bundled default if no
system monospace font is available.
"""

import math
import random

import pygame

from enemies import (SniperSentry, GRID_COLS, GRID_ROWS,
                     GRID_X0, GRID_Y0, CELL_W, CELL_H)
from curriculum import PHASE_NAMES

W, H = 1280, 720
BASELINE_Y = 620

PAL = {
    "bg":      (7, 11, 18),
    "grid":    (16, 26, 40),
    "cyan":    (0, 229, 255),
    "magenta": (255, 46, 136),
    "amber":   (255, 179, 0),
    "green":   (57, 255, 136),
    "red":     (255, 51, 68),
    "ice":     (125, 211, 252),
    "purple":  (179, 136, 255),
    "dim":     (90, 107, 122),
    "white":   (232, 240, 248),
    "dark":    (13, 20, 30),
}

ENEMY_COLOR = {
    "drone": PAL["magenta"], "ice": PAL["ice"], "sentry": PAL["purple"],
    "sniper": PAL["purple"], "boss": PAL["red"],
}

# Display labels for special tokens (unicode arrows if the font has them,
# ASCII fallback otherwise — decided at init).
SPECIAL_LABELS = {
    "<up>": "↑", "<down>": "↓", "<left>": "←", "<right>": "→",
    "<home>": "HOME", "<end>": "END", "<pgup>": "PGUP", "<pgdn>": "PGDN",
    "<enter>": "ENT",
}
SPECIAL_LABELS.update({f"<f{i}>": f"F{i}" for i in range(1, 13)})
ASCII_ARROWS = {"<up>": "^", "<down>": "v", "<left>": "<-", "<right>": "->"}


def _font(size, bold=False):
    """System monospace with graceful fallback to pygame's default font."""
    try:
        f = pygame.font.SysFont("consolas,couriernew,dejavusansmono", size,
                                bold=bold)
        if f:
            return f
    except Exception:
        pass
    return pygame.font.Font(None, size + 4)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.world = pygame.Surface((W, H))       # shaken, then blitted
        self.f_tiny = _font(13)
        self.f_small = _font(16)
        self.f_pay = _font(20, bold=True)
        self.f_hud = _font(22)
        self.f_mid = _font(28, bold=True)
        self.f_big = _font(40, bold=True)
        self.f_title = _font(64, bold=True)

        # If the payload font can't render arrow glyphs, use ASCII labels.
        self.labels = dict(SPECIAL_LABELS)
        try:
            metrics = self.f_pay.metrics("↑")
            if not metrics or metrics[0] is None:
                self.labels.update(ASCII_ARROWS)
        except Exception:
            self.labels.update(ASCII_ARROWS)

        self.effects = []
        self.shake_t = 0.0
        self.time = 0.0
        # Ambient "data rain" motes.
        self.motes = [[random.uniform(0, W), random.uniform(0, H),
                       random.uniform(12, 55)] for _ in range(46)]
        self.scanlines = self._make_scanlines()
        self.bg = self._make_bg()

    # ------------------------------------------------------------------
    # static surfaces
    # ------------------------------------------------------------------
    def _make_scanlines(self):
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        for y in range(0, H, 3):
            pygame.draw.line(s, (0, 0, 0, 28), (0, y), (W, y))
        return s

    def _make_bg(self):
        s = pygame.Surface((W, H))
        s.fill(PAL["bg"])
        for x in range(0, W, 64):
            pygame.draw.line(s, PAL["grid"], (x, 0), (x, H))
        for y in range(0, H, 64):
            pygame.draw.line(s, PAL["grid"], (0, y), (W, y))
        return s

    # ------------------------------------------------------------------
    # effects (transient visuals only — no gameplay meaning)
    # ------------------------------------------------------------------
    def add_kill(self, x, y, color):
        self.effects.append({"t": "ring", "x": x, "y": y, "age": 0.0,
                             "dur": 0.45, "color": color})
        for _ in range(10):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(90, 260)
            self.effects.append({"t": "shard", "x": x, "y": y, "age": 0.0,
                                 "dur": 0.5, "color": color,
                                 "vx": math.cos(ang) * spd,
                                 "vy": math.sin(ang) * spd})

    def add_spark(self, x, y):
        self.effects.append({"t": "spark", "x": x, "y": y, "age": 0.0,
                             "dur": 0.18, "color": PAL["green"]})

    def add_stage_break(self, x, y):
        self.effects.append({"t": "ring", "x": x, "y": y, "age": 0.0,
                             "dur": 0.6, "color": PAL["cyan"]})

    def add_breach(self, x):
        self.effects.append({"t": "breach", "x": x, "y": BASELINE_Y,
                             "age": 0.0, "dur": 0.7, "color": PAL["red"]})

    def add_popup(self, x, y, text, color):
        self.effects.append({"t": "pop", "x": x, "y": y, "age": 0.0,
                             "dur": 0.8, "color": color, "text": text})

    def shake(self, amount=6):
        self.shake_t = max(self.shake_t, amount / 22.0)

    def update(self, dt):
        self.time += dt
        self.shake_t = max(0.0, self.shake_t - dt)
        for fx in list(self.effects):
            fx["age"] += dt
            if fx["age"] >= fx["dur"]:
                self.effects.remove(fx)
        for m in self.motes:
            m[1] += m[2] * dt
            if m[1] > H:
                m[0], m[1] = random.uniform(0, W), -4

    def _draw_effects(self, s):
        for fx in self.effects:
            k = fx["age"] / fx["dur"]
            if fx["t"] == "ring":
                r = int(8 + k * 46)
                w = max(1, int(4 * (1 - k)))
                pygame.draw.circle(s, fx["color"],
                                   (int(fx["x"]), int(fx["y"])), r, w)
            elif fx["t"] == "shard":
                x = fx["x"] + fx["vx"] * fx["age"]
                y = fx["y"] + fx["vy"] * fx["age"]
                pygame.draw.line(s, fx["color"], (x, y),
                                 (x + fx["vx"] * 0.03, y + fx["vy"] * 0.03), 2)
            elif fx["t"] == "spark":
                r = int(3 + k * 8)
                x, y = int(fx["x"]), int(fx["y"])
                pygame.draw.line(s, fx["color"], (x - r, y), (x + r, y), 1)
                pygame.draw.line(s, fx["color"], (x, y - r), (x, y + r), 1)
            elif fx["t"] == "breach":
                a = int(180 * (1 - k))
                glow = pygame.Surface((160, 60), pygame.SRCALPHA)
                pygame.draw.ellipse(glow, (*fx["color"], a), glow.get_rect())
                s.blit(glow, (fx["x"] - 80, fx["y"] - 30))
            elif fx["t"] == "pop":
                surf = self.f_small.render(fx["text"], True, fx["color"])
                surf.set_alpha(int(255 * (1 - k)))
                s.blit(surf, (fx["x"] - surf.get_width() // 2,
                              fx["y"] - 30 - k * 26))

    # ------------------------------------------------------------------
    # token labels & payload rendering
    # ------------------------------------------------------------------
    def _label(self, tok):
        if len(tok) == 1:
            return "·" if tok == " " else tok
        return self.labels.get(tok, tok)  # chords ("C-c") display verbatim

    def _draw_payload(self, s, enemy, cx, top_y):
        """The floating payload string: done tokens dim, next token amber,
        pending tokens bright. Chords/specials render as bordered chips."""
        tokens = enemy.tokens
        pieces = []
        total_w = 0
        for i, tok in enumerate(tokens):
            label = self._label(tok)
            atomic = len(tok) > 1
            if i < enemy.token_idx:
                color = PAL["dim"]
            elif i == enemy.token_idx:
                color = PAL["amber"]
            else:
                color = PAL["white"]
            surf = self.f_pay.render(label, True, color)
            w = surf.get_width() + (12 if atomic else 0)
            pieces.append((surf, atomic, color, w))
            total_w += w + 2

        # Keep long payloads fully on-screen even at the field edges.
        cx = max(total_w // 2 + 12, min(W - total_w // 2 - 12, cx))
        x = cx - total_w // 2
        y = top_y
        box = pygame.Rect(x - 8, y - 4, total_w + 16,
                          self.f_pay.get_height() + 8)
        panel = pygame.Surface(box.size, pygame.SRCALPHA)
        panel.fill((*PAL["dark"], 215))
        s.blit(panel, box.topleft)
        if enemy.flash_timer > 0:  # wrong-key flash
            pygame.draw.rect(s, PAL["red"], box, 2)

        for i, (surf, atomic, color, w) in enumerate(pieces):
            if atomic:
                chip = pygame.Rect(x, y - 2, w, self.f_pay.get_height() + 4)
                pygame.draw.rect(s, color, chip, 1, border_radius=4)
                s.blit(surf, (x + 6, y))
            else:
                s.blit(surf, (x, y))
            if i == enemy.token_idx:  # underline the token to type next
                pygame.draw.line(s, PAL["amber"],
                                 (x, box.bottom - 3), (x + w - 2, box.bottom - 3), 2)
            x += w + 2

    # ------------------------------------------------------------------
    # enemies
    # ------------------------------------------------------------------
    def _draw_enemy(self, s, enemy, locked):
        x, y = int(enemy.x), int(enemy.y)
        color = ENEMY_COLOR[enemy.kind]
        if enemy.flash_timer > 0:
            color = PAL["red"]

        if enemy.kind == "drone":
            pygame.draw.circle(s, color, (x, y), enemy.radius, 2)
            a = enemy.age * 5
            for i in range(4):  # spinning rotor cross
                ang = a + i * math.pi / 2
                pygame.draw.line(s, color, (x, y),
                                 (x + math.cos(ang) * enemy.radius,
                                  y + math.sin(ang) * enemy.radius), 1)
            pygame.draw.circle(s, PAL["white"], (x, y), 3)

        elif enemy.kind == "ice":
            rect = pygame.Rect(x - 65, y - 22, 130, 44)
            pygame.draw.rect(s, color, rect, 2, border_radius=3)
            for bx in range(rect.left + 26, rect.right, 26):  # brick seams
                pygame.draw.line(s, color, (bx, rect.top), (bx, rect.bottom), 1)
            pygame.draw.line(s, color, (rect.left, rect.centery),
                             (rect.right, rect.centery), 1)

        elif enemy.kind == "sentry":
            alpha = int(255 * enemy.visibility)  # phase in/out
            tmp = pygame.Surface((enemy.radius * 2 + 4,) * 2, pygame.SRCALPHA)
            r = enemy.radius
            pts = [(r + 2, 2), (2 * r + 2, r + 2), (r + 2, 2 * r + 2), (2, r + 2)]
            pygame.draw.polygon(tmp, (*color, alpha), pts, 2)
            pygame.draw.circle(tmp, (*PAL["white"], alpha), (r + 2, r + 2), 3)
            s.blit(tmp, (x - r - 2, y - r - 2))

        elif enemy.kind == "sniper":
            r = enemy.radius
            pygame.draw.polygon(s, color,
                                [(x, y - r), (x + r, y + r), (x - r, y + r)], 2)
            pygame.draw.circle(s, color, (x, y + 4), 4)
            # Charge bar: when full, the sentry fires at the player.
            frac = min(enemy.charge / enemy.CHARGE_TIME, 1.0)
            bar = pygame.Rect(x - 26, y + r + 6, 52, 5)
            pygame.draw.rect(s, PAL["dim"], bar, 1)
            fill = PAL["red"] if frac > 0.75 else PAL["amber"]
            pygame.draw.rect(s, fill,
                             (bar.x + 1, bar.y + 1, int(50 * frac), 3))

        elif enemy.kind == "boss":
            r = enemy.radius
            pts = [(x + math.cos(a) * r, y + math.sin(a) * r)
                   for a in [i * math.pi / 3 + enemy.age * 0.4 for i in range(6)]]
            pygame.draw.polygon(s, color, pts, 3)
            pygame.draw.circle(s, color, (x, y), r // 2, 1)
            # Shield-stage pips under the hull.
            n = len(enemy.stages)
            for i in range(n):
                pip = PAL["dim"] if i < enemy.stage_idx else PAL["cyan"]
                pygame.draw.circle(s, pip, (x - (n - 1) * 7 + i * 14, y + r + 10), 4,
                                   0 if i >= enemy.stage_idx else 1)
            tag = self.f_tiny.render(
                f"SHIELD {enemy.stage_idx + 1}/{n}", True, PAL["cyan"])
            s.blit(tag, (x - tag.get_width() // 2, y + r + 18))

        if locked:  # targeting brackets + pulse ring on the locked enemy
            r = enemy.radius + 10 + math.sin(self.time * 8) * 3
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cx0, cy0 = x + sx * r, y + sy * r
                    pygame.draw.line(s, PAL["amber"], (cx0, cy0),
                                     (cx0 - sx * 10, cy0), 2)
                    pygame.draw.line(s, PAL["amber"], (cx0, cy0),
                                     (cx0, cy0 - sy * 10), 2)


    def _draw_sniper_grid(self, s, manager):
        for c in range(GRID_COLS):
            for r in range(GRID_ROWS):
                cell = pygame.Rect(GRID_X0 + c * CELL_W, GRID_Y0 + r * CELL_H,
                                   CELL_W - 4, CELL_H - 4)
                pygame.draw.rect(s, PAL["grid"], cell, 1)
        # Crosshair at its current cell.
        cx = GRID_X0 + manager.crosshair[0] * CELL_W + CELL_W // 2
        cy = GRID_Y0 + manager.crosshair[1] * CELL_H + CELL_H // 2
        pygame.draw.circle(s, PAL["green"], (cx, cy), 16, 1)
        pygame.draw.line(s, PAL["green"], (cx - 24, cy), (cx + 24, cy), 1)
        pygame.draw.line(s, PAL["green"], (cx, cy - 24), (cx, cy + 24), 1)

    # ------------------------------------------------------------------
    # PLAY scene
    # ------------------------------------------------------------------
    def draw_play(self, game):
        s = self.world
        s.blit(self.bg, (0, 0))
        for m in self.motes:
            pygame.draw.line(s, PAL["grid"], (m[0], m[1]), (m[0], m[1] + 5), 1)

        manager = game.manager
        if game.level["enemy_type"] == "sniper":
            self._draw_sniper_grid(s, manager)

        # Firewall baseline + player turret.
        pulse = 120 + int(60 * math.sin(self.time * 3))
        pygame.draw.line(s, (0, pulse, pulse + 60), (0, BASELINE_Y), (W, BASELINE_Y), 2)
        tag = self.f_tiny.render("FIREWALL", True, PAL["dim"])
        s.blit(tag, (10, BASELINE_Y + 6))
        px = W // 2
        pygame.draw.polygon(s, PAL["cyan"],
                            [(px - 22, BASELINE_Y + 34), (px + 22, BASELINE_Y + 34),
                             (px, BASELINE_Y + 4)], 2)
        pygame.draw.circle(s, PAL["cyan"], (px, BASELINE_Y + 22), 5, 1)

        # Targeting beam from turret to the locked enemy.
        if game.locked and game.locked.alive:
            lx, ly = int(game.locked.x), int(game.locked.y)
            pygame.draw.line(s, (*PAL["amber"][:3],), (px, BASELINE_Y + 4), (lx, ly), 1)

        for enemy in manager.enemies:
            self._draw_enemy(s, enemy, enemy is game.locked)

        self._draw_effects(s)
        self._draw_hud(s, game)

        # Payloads render last — on top of the HUD — because reading the
        # next token is gameplay-critical. Clamped below the top bar so
        # enemies entering from above the screen stay readable.
        for enemy in manager.enemies:
            self._draw_payload(s, enemy, int(enemy.x),
                               max(int(enemy.y) - enemy.radius - 34, 50))
        s.blit(self.scanlines, (0, 0))

        # Screen shake: offset the composed world surface.
        off = (0, 0)
        if self.shake_t > 0:
            amp = self.shake_t * 22
            off = (random.uniform(-amp, amp), random.uniform(-amp, amp))
        self.screen.fill((0, 0, 0))
        self.screen.blit(self.world, off)

    def _draw_hud(self, s, game):
        stats = game.stats
        # Top bar.
        pygame.draw.rect(s, PAL["dark"], (0, 0, W, 46))
        pygame.draw.line(s, PAL["grid"], (0, 46), (W, 46))
        name = self.f_hud.render(
            f"{game.level_id} · {game.level['name']}", True, PAL["cyan"])
        s.blit(name, (14, 11))

        score = self.f_hud.render(f"SCORE {stats.score:>7}", True, PAL["white"])
        s.blit(score, (W // 2 - 180, 11))
        mult = stats.multiplier()
        combo_col = PAL["amber"] if mult > 1 else PAL["dim"]
        combo = self.f_hud.render(
            f"COMBO {stats.combo:>3}  x{mult}", True, combo_col)
        s.blit(combo, (W // 2 + 60, 11))

        # HP bar.
        frac = max(game.hp, 0) / game.max_hp
        col = PAL["green"] if frac > 0.5 else (
            PAL["amber"] if frac > 0.25 else PAL["red"])
        bar = pygame.Rect(W - 250, 14, 200, 18)
        pygame.draw.rect(s, PAL["dim"], bar, 1)
        pygame.draw.rect(s, col, (bar.x + 2, bar.y + 2,
                                  int((bar.w - 4) * frac), bar.h - 4))
        s.blit(self.f_tiny.render("HULL", True, PAL["dim"]), (W - 250, 34))

        # Objective readout.
        m = game.manager
        if m.survive_mode:
            left = max(0, m.survive_seconds - m.elapsed)
            obj = f"SURVIVE {int(left // 60)}:{int(left % 60):02d}"
        else:
            obj = f"TARGETS {m.destroyed}/{m.spawn_count}"
        s.blit(self.f_hud.render(obj, True, PAL["white"]), (W - 250, 52))

        # Live metrics + control hints.
        line = (f"WPM {stats.wpm:5.1f}   ACC {stats.accuracy * 100:5.1f}%   "
                f"BEST COMBO {stats.best_combo}")
        s.blit(self.f_small.render(line, True, PAL["dim"]), (14, H - 26))
        hint = self.f_small.render("BKSP release lock · ESC pause", True, PAL["dim"])
        s.blit(hint, (W - hint.get_width() - 14, H - 26))

        acc_target = game.level.get("accuracy_target")
        if acc_target:
            col = PAL["green"] if stats.accuracy >= acc_target else PAL["red"]
            t = self.f_small.render(
                f"ACC TARGET {acc_target * 100:.0f}%", True, col)
            s.blit(t, (14, 52))

    # ------------------------------------------------------------------
    # helper: wrapped text
    # ------------------------------------------------------------------
    def _wrap(self, text, font, width):
        words, lines, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if font.size(trial)[0] <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def _center(self, s, surf, y):
        s.blit(surf, (W // 2 - surf.get_width() // 2, y))

    # ------------------------------------------------------------------
    # MENU scene
    # ------------------------------------------------------------------
    def draw_menu(self, game):
        s = self.world
        s.blit(self.bg, (0, 0))
        for m in self.motes:
            pygame.draw.line(s, PAL["grid"], (m[0], m[1]), (m[0], m[1] + 5), 1)

        self._center(s, self.f_title.render("ACTUATION POINT", True, PAL["cyan"]), 30)
        self._center(s, self.f_small.render(
            "corne // dvorak infiltration trainer", True, PAL["dim"]), 96)

        mgr = game.level_mgr
        # Build display rows: phase headers + levels.
        rows = []
        last_phase = None
        for lid in mgr.order:
            ph = mgr.levels[lid]["phase"]
            if ph != last_phase:
                rows.append(("header", ph))
                last_phase = ph
            rows.append(("level", lid))
        sel_row = next(i for i, r in enumerate(rows)
                       if r == ("level", mgr.order[game.menu_index]))

        visible = 15
        top = max(0, min(sel_row - visible // 2, len(rows) - visible))
        y = 140
        for row in rows[top:top + visible]:
            if row[0] == "header":
                s.blit(self.f_small.render(PHASE_NAMES[row[1]], True,
                                           PAL["magenta"]), (140, y + 4))
            else:
                lid = row[1]
                level = mgr.levels[lid]
                unlocked = mgr.is_unlocked(lid)
                rec = mgr.records.get(lid)
                selected = lid == mgr.order[game.menu_index]
                if selected:
                    pygame.draw.rect(s, (22, 36, 52), (130, y - 2, 700, 28))
                    pygame.draw.rect(s, PAL["cyan"], (130, y - 2, 700, 28), 1)
                if not unlocked:
                    col, status = PAL["dim"], "LOCKED"
                elif rec and rec["completed"]:
                    col, status = PAL["green"], "CLEAR"
                else:
                    col, status = PAL["white"], "READY"
                s.blit(self.f_hud.render(f"{lid:<6}{level['name']}", True, col),
                       (150, y))
                s.blit(self.f_small.render(status, True, col), (700, y + 4))
            y += 30

        # Detail panel for the selected level.
        lid = mgr.order[game.menu_index]
        level = mgr.levels[lid]
        panel = pygame.Rect(860, 140, 380, 450)
        pygame.draw.rect(s, PAL["dark"], panel)
        pygame.draw.rect(s, PAL["grid"], panel, 1)
        y = panel.y + 14
        s.blit(self.f_mid.render(level["name"], True, PAL["cyan"]), (panel.x + 14, y))
        y += 44
        for line in self._wrap(level["brief"], self.f_small, panel.w - 28):
            s.blit(self.f_small.render(line, True, PAL["white"]), (panel.x + 14, y))
            y += 20
        y += 12
        for line in self._wrap("TRAINS: " + level["skill"], self.f_small,
                               panel.w - 28):
            s.blit(self.f_small.render(line, True, PAL["amber"]), (panel.x + 14, y))
            y += 20
        rec = mgr.records.get(lid)
        if rec and rec["completed"]:
            y += 12
            for txt in (f"BEST ACC   {rec['best_accuracy'] * 100:.1f}%",
                        f"BEST WPM   {rec['best_wpm']:.1f}",
                        f"BEST SCORE {rec['best_score']}"):
                s.blit(self.f_small.render(txt, True, PAL["green"]),
                       (panel.x + 14, y))
                y += 20

        self._center(s, self.f_small.render(
            "↑/↓ select · ENTER jack in · ESC quit", True, PAL["dim"]), H - 40)
        s.blit(self.scanlines, (0, 0))
        self.screen.blit(self.world, (0, 0))

    # ------------------------------------------------------------------
    # BRIEF / DEBRIEF / GAME OVER / PAUSE scenes
    # ------------------------------------------------------------------
    def draw_brief(self, game):
        s = self.world
        s.blit(self.bg, (0, 0))
        level = game.level
        self._center(s, self.f_small.render(
            PHASE_NAMES[level["phase"]], True, PAL["magenta"]), 150)
        self._center(s, self.f_big.render(
            f"{game.level_id} · {level['name']}", True, PAL["cyan"]), 185)
        y = 280
        for line in self._wrap(level["brief"], self.f_hud, 760):
            self._center(s, self.f_hud.render(line, True, PAL["white"]), y)
            y += 30
        y += 24
        for line in self._wrap("TRAINS: " + level["skill"], self.f_small, 700):
            self._center(s, self.f_small.render(line, True, PAL["amber"]), y)
            y += 22
        y += 24
        wc = level["win_condition"]
        if wc == "survive_time":
            goal = f"OBJECTIVE: survive {level['survive_seconds']}s"
        elif wc == "accuracy_threshold":
            goal = (f"OBJECTIVE: clear {level['spawn_count']} targets at "
                    f"{level['accuracy_target'] * 100:.0f}%+ accuracy")
        else:
            goal = f"OBJECTIVE: clear {level['spawn_count']} targets"
        self._center(s, self.f_hud.render(goal, True, PAL["green"]), y)
        self._center(s, self.f_small.render(
            "ENTER jack in · ESC abort", True, PAL["dim"]), H - 80)
        s.blit(self.scanlines, (0, 0))
        self.screen.blit(self.world, (0, 0))

    def draw_debrief(self, game):
        s = self.world
        s.blit(self.bg, (0, 0))
        ok = game.debrief["success"]
        title = "MISSION COMPLETE" if ok else "MISSION FAILED"
        self._center(s, self.f_big.render(
            title, True, PAL["green"] if ok else PAL["red"]), 120)
        if game.debrief.get("reason"):
            self._center(s, self.f_hud.render(
                game.debrief["reason"], True, PAL["amber"]), 180)

        st = game.stats
        rows = [
            ("ACCURACY", f"{st.accuracy * 100:.1f}%"),
            ("WPM", f"{st.wpm:.1f}"),
            ("SCORE", f"{st.score}"),
            ("BEST COMBO", f"{st.best_combo}"),
            ("TARGETS DOWN", f"{st.destroyed}"),
            ("FIREWALL BREACHES", f"{st.breached}"),
            ("TIME", f"{st.elapsed:.1f}s"),
        ]
        y = 250
        for label, val in rows:
            s.blit(self.f_hud.render(label, True, PAL["dim"]), (W // 2 - 220, y))
            surf = self.f_hud.render(val, True, PAL["white"])
            s.blit(surf, (W // 2 + 220 - surf.get_width(), y))
            y += 36

        if ok:
            hint = "ENTER next mission · R retry · ESC menu"
        else:
            hint = "R retry · ESC menu"
        self._center(s, self.f_small.render(hint, True, PAL["dim"]), H - 80)
        s.blit(self.scanlines, (0, 0))
        self.screen.blit(self.world, (0, 0))

    def draw_game_over(self, game):
        s = self.world
        s.blit(self.bg, (0, 0))
        self._center(s, self.f_title.render(
            "CONNECTION SEVERED", True, PAL["red"]), 200)
        self._center(s, self.f_hud.render(
            "The mainframe traced you. Hull integrity zero.", True, PAL["white"]), 300)
        st = game.stats
        self._center(s, self.f_hud.render(
            f"SCORE {st.score}   ACC {st.accuracy * 100:.1f}%   WPM {st.wpm:.1f}",
            True, PAL["dim"]), 360)
        self._center(s, self.f_small.render(
            "ENTER retry · ESC menu", True, PAL["dim"]), H - 100)
        s.blit(self.scanlines, (0, 0))
        self.screen.blit(self.world, (0, 0))

    def draw_pause(self):
        # Drawn over the last play frame.
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))
        surf = self.f_big.render("LINK SUSPENDED", True, PAL["cyan"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 300))
        hint = self.f_small.render("ESC resume · Q abort to menu", True, PAL["dim"])
        self.screen.blit(hint, (W // 2 - hint.get_width() // 2, 370))
