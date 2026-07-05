"""
ACTUATION POINT — tiny procedural sound bank.

No asset files, no numpy: square-wave blips synthesized as raw signed-16-bit
mono bytes and handed to pygame.mixer.Sound(buffer=...). If the mixer can't
initialize (no audio device, dummy driver), every play() becomes a no-op —
the game must never require sound.
"""

import struct

import pygame

SAMPLE_RATE = 22050


def _square(freq, ms, volume=0.18, decay=True):
    """Synth one square-wave tone as a pygame Sound."""
    n = int(SAMPLE_RATE * ms / 1000)
    period = max(int(SAMPLE_RATE / max(freq, 1)), 2)
    amp = int(32767 * volume)
    frames = bytearray()
    for i in range(n):
        env = (1.0 - i / n) if decay else 1.0
        val = int(amp * env) if (i % period) < period // 2 else -int(amp * env)
        frames += struct.pack("<h", val)
    return pygame.mixer.Sound(buffer=bytes(frames))


class SoundBank:
    def __init__(self):
        self.ok = False
        self.sounds = {}
        try:
            pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 256)
            pygame.mixer.init()
            self.sounds = {
                "hit": _square(1250, 22, 0.10),        # correct keystroke tick
                "stage": _square(720, 90, 0.16),       # shield layer down
                "kill": _square(920, 130, 0.16),       # enemy destroyed
                "miss": _square(180, 90, 0.16),        # wrong keystroke buzz
                "breach": _square(110, 220, 0.22),     # firewall hit
                "ui": _square(840, 35, 0.10),          # menu move/confirm
                "win": _square(1040, 260, 0.14),       # level complete
                "lose": _square(140, 420, 0.18),       # game over
            }
            self.ok = True
        except Exception:
            self.ok = False  # fail gracefully: silent game

    def play(self, name):
        if self.ok and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass
