"""
ACTUATION POINT — input normalization.

Two jobs live here:

1. tokenize / to_stages: turn curriculum payload specs into ordered lists of
   canonical tokens (see curriculum.py header for the spec grammar).
2. InputHandler.match_action: turn a pygame KEYDOWN event into the same
   canonical token space, so matching is a string comparison.

CANONICAL TOKENS
  printable char   the literal character: "a", "{", "=", " "
  chord            "C-c", "G-space", "A-tab" — modifier prefix + lowercase
                   pygame key name ("C-S-z" if Ctrl+Shift were ever needed)
  special          "<up>" "<down>" "<left>" "<right>" "<home>" "<end>"
                   "<pgup>" "<pgdn>" "<enter>" "<f1>".."<f12>"

HARDWARE CONTRACT: the Corne's firmware does all layer switching. We listen
only to what the OS delivers. When the user holds their SYM thumb key and
taps the A-position, the firmware sends "(" and event.unicode == "(" — the
game never knows (or cares) which physical key produced it. Likewise the
GACS home-row mods: holding E past the tapping term makes the firmware send
a real Ctrl-down, so pygame.key.get_mods() sees KMOD_CTRL exactly as if a
normal Ctrl key were held. No layer simulation happens here.
"""

import re
import pygame

# Chords ("C-x", "G-x", "A-x", "S-x", optionally stacked "C-S-x") or
# angle-bracket specials. Used to decide whether a payload part is one
# atomic token or a run of printable characters.
_ATOMIC_RE = re.compile(r"^(?:(?:[CGAS]-)+\S+|<[A-Za-z0-9]+>)$")


def _normalize_atomic(tok: str) -> str:
    """Canonicalize case: '<UP>' -> '<up>', 'A-Tab' -> 'A-tab'."""
    if tok.startswith("<"):
        return tok.lower()
    head, _, key = tok.rpartition("-")
    return head.upper() + "-" + key.lower()


def tokenize(spec) -> list:
    """One payload spec (str or list of parts) -> ordered token list."""
    if isinstance(spec, str):
        parts = spec.split(" ")
        if parts and all(_ATOMIC_RE.match(p) for p in parts):
            # "C-c C-v" / "<up> <enter>": spaces separate atomic tokens
            # and are not themselves typed.
            return [_normalize_atomic(p) for p in parts]
        # Ordinary text: every character (spaces included) is one token.
        return list(spec)
    tokens = []
    for part in spec:  # explicit token list, e.g. ["<right>", "<enter>"]
        if _ATOMIC_RE.match(part):
            tokens.append(_normalize_atomic(part))
        else:
            tokens.extend(list(part))
    return tokens


def to_stages(spec) -> list:
    """Any payload spec -> list of stages, each a token list.

    Plain payloads become a single stage; {"stages": [...]} dicts (boss
    shield layers) become one stage per entry.
    """
    if isinstance(spec, dict):
        return [tokenize(s) for s in spec["stages"]]
    return [tokenize(spec)]


class InputHandler:
    """Normalizes pygame KEYDOWN events into canonical tokens."""

    # Non-printable keys with dedicated tokens. Arrows/Home/End/PgUp/PgDn
    # arrive from the keyboard's NAV layer (left thumb hold), F-keys from
    # the FN layer's left-hand grid — but by the time they reach us they
    # are ordinary OS key events.
    SPECIAL_KEYS = {
        pygame.K_UP: "<up>", pygame.K_DOWN: "<down>",
        pygame.K_LEFT: "<left>", pygame.K_RIGHT: "<right>",
        pygame.K_HOME: "<home>", pygame.K_END: "<end>",
        pygame.K_PAGEUP: "<pgup>", pygame.K_PAGEDOWN: "<pgdn>",
        pygame.K_RETURN: "<enter>", pygame.K_KP_ENTER: "<enter>",
    }
    SPECIAL_KEYS.update({
        getattr(pygame, f"K_F{i}"): f"<f{i}>" for i in range(1, 13)
    })

    # The FN layer's right-hand numpad may emit keypad scancodes (KC_P7...)
    # rather than top-row digits. Map them explicitly so both firmwares
    # produce identical tokens, independent of NumLock/unicode quirks.
    KEYPAD_KEYS = {
        pygame.K_KP0: "0", pygame.K_KP1: "1", pygame.K_KP2: "2",
        pygame.K_KP3: "3", pygame.K_KP4: "4", pygame.K_KP5: "5",
        pygame.K_KP6: "6", pygame.K_KP7: "7", pygame.K_KP8: "8",
        pygame.K_KP9: "9", pygame.K_KP_PLUS: "+", pygame.K_KP_MINUS: "-",
        pygame.K_KP_MULTIPLY: "*", pygame.K_KP_DIVIDE: "/",
        pygame.K_KP_PERIOD: ".",
    }

    # Bare modifier presses produce no token: holding a GACS home-row mod
    # (firmware Ctrl-down) must not register as an attempt by itself.
    MODIFIER_KEYCODES = {
        pygame.K_LCTRL, pygame.K_RCTRL, pygame.K_LSHIFT, pygame.K_RSHIFT,
        pygame.K_LALT, pygame.K_RALT, pygame.K_LMETA, pygame.K_RMETA,
        pygame.K_CAPSLOCK, pygame.K_NUMLOCK, pygame.K_MODE,
    }

    # pygame-ce and pygame 2 both alias KMOD_GUI to KMOD_META; fall back
    # for older builds.
    KMOD_GUI = getattr(pygame, "KMOD_GUI", pygame.KMOD_META)

    def match_action(self, event):
        """KEYDOWN event -> canonical token, or None if it isn't an action.

        None means "not part of the matching game at all" (bare modifiers).
        Esc and Backspace are also None here — the Game layer owns them
        (pause / release-lock) so they never count as misses.
        """
        if event.type != pygame.KEYDOWN:
            return None
        if event.key in self.MODIFIER_KEYCODES:
            return None
        if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            return None

        # --- Chords first: with Ctrl held, event.unicode is a control
        # character, so the chord check must precede the printable check.
        mods = pygame.key.get_mods()
        has_ctrl = mods & pygame.KMOD_CTRL
        has_gui = mods & self.KMOD_GUI
        has_alt = mods & pygame.KMOD_ALT
        if has_ctrl or has_gui or has_alt:
            prefix = []
            if has_ctrl:
                prefix.append("C")
            if has_gui:
                prefix.append("G")
            if has_alt:
                prefix.append("A")
            # Shift only matters inside a chord (C-S-z style); alone it just
            # shapes event.unicode and is handled by the printable path.
            if mods & pygame.KMOD_SHIFT:
                prefix.append("S")
            # pygame.key.name gives the base key ("c", "tab", "space"),
            # which matches the curriculum's chord notation after
            # normalization ("A-Tab" -> "A-tab").
            return "-".join(prefix) + "-" + pygame.key.name(event.key)

        if event.key in self.SPECIAL_KEYS:
            return self.SPECIAL_KEYS[event.key]
        if event.key in self.KEYPAD_KEYS:
            return self.KEYPAD_KEYS[event.key]

        # --- Printable characters. event.unicode already reflects Shift
        # (home-row-mod Shift included) and whatever layer the firmware
        # was on: "(" from SYM, "7" from FN, "a" from base — all equal here.
        ch = event.unicode
        if ch and len(ch) == 1 and (ch == " " or ch.isprintable()) and ch != "\t":
            return ch
        return None
