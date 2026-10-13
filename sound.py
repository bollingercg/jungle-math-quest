"""Tiny chiptune sound effects synthesized at startup (no audio files needed)."""
import array

import pygame

_sounds = {}

NOTES = {"C4": 262, "E4": 330, "G4": 392, "A4": 440, "C5": 523, "D5": 587, "E5": 659,
         "G5": 784, "A5": 880, "C6": 1047, "E6": 1319, "G6": 1568, "low": 140, "lower": 110}

RECIPES = {
    "click": [("C6", 0.03)],
    "correct": [("C5", 0.08), ("E5", 0.08), ("G5", 0.08), ("C6", 0.18)],
    "wrong": [("low", 0.14), ("lower", 0.22)],
    "relic": [("C5", 0.1), ("E5", 0.1), ("G5", 0.1), ("C6", 0.1), ("G5", 0.08), ("C6", 0.08), ("E6", 0.35)],
    "dig": [("G4", 0.05), ("C5", 0.05)],
    "bump": [("lower", 0.06)],
    "gate": [("C4", 0.12), ("G4", 0.12), ("C5", 0.12), ("G5", 0.12), ("C6", 0.12), ("G6", 0.4)],
}


def init():
    try:
        pygame.mixer.init(22050, -16, 1, 512)
        rate, fmt, channels = pygame.mixer.get_init()
        if fmt != -16:
            return
        for name, seq in RECIPES.items():
            _sounds[name] = _build(seq, rate, channels)
    except pygame.error:
        _sounds.clear()  # no audio device: play silently


def _build(seq, rate, channels, volume=0.22):
    buf = array.array("h")
    amp = int(32767 * volume)
    for note, dur in seq:
        freq = NOTES[note]
        n = int(rate * dur)
        period = rate / freq
        for i in range(n):
            env = 1.0 - i / n * 0.7
            v = amp if (i % period) < period / 2 else -amp
            buf.extend([int(v * env)] * channels)
    return pygame.mixer.Sound(buffer=buf.tobytes())


def play(name):
    s = _sounds.get(name)
    if s:
        s.play()
