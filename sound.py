"""Tiny chiptune sound effects synthesized at startup (no audio files needed)."""
import array
import math
import random

import pygame

_sounds = {}
_animals = {}
_last_animal = None
_ambient = None          # reserved channel so animal calls never cut off game sounds
_rain_ch = None          # reserved channel for the looping rain
_weather = {}
animals_on = True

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
        for name, make in ANIMALS.items():
            _animals[name] = _pack(make(rate), channels)
        _weather["rain"] = _pack(_rain_loop(rate), channels, 0.12)
        _weather["thunder"] = _pack(_thunder(rate), channels, 0.5)
        global _ambient, _rain_ch
        pygame.mixer.set_reserved(2)
        _ambient = pygame.mixer.Channel(0)
        _rain_ch = pygame.mixer.Channel(1)
    except pygame.error:
        _sounds.clear()  # no audio device: play silently
        _animals.clear()
        _weather.clear()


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


# ------------------------------------------------------------ jungle animals
def _seg(rate, dur, f0, f1=None, wave="sine", vib=(0, 0), am=(0, 0), noise=0.0):
    """One gliding tone from f0 to f1 Hz, with optional vibrato, tremolo and breathiness."""
    f1 = f0 if f1 is None else f1
    n = int(rate * dur)
    atk, rel = max(1, int(rate * 0.008)), max(1, int(rate * min(0.04, dur / 3)))
    vr, vd = vib
    ar, ad = am
    out, phase = [], 0.0
    for i in range(n):
        t = i / rate
        f = f0 + (f1 - f0) * i / n
        if vd:
            f *= 1 + vd * math.sin(2 * math.pi * vr * t)
        phase = (phase + f / rate) % 1.0
        if wave == "square":
            v = 1.0 if phase < 0.5 else -1.0
        elif wave == "saw":
            v = 2 * phase - 1
        else:
            v = math.sin(2 * math.pi * phase)
        if noise:
            v = v * (1 - noise) + random.uniform(-1, 1) * noise
        if ad:
            v *= 1 - ad * (0.5 + 0.5 * math.sin(2 * math.pi * ar * t))
        out.append(v * min(1.0, i / atk, (n - i) / rel))
    return out


def _gap(rate, dur):
    return [0.0] * int(rate * dur)


def _frog(rate):
    ribbit = (_seg(rate, 0.06, 210, 250, "square", am=(70, 0.9)) + _gap(rate, 0.04)
              + _seg(rate, 0.12, 250, 190, "square", am=(60, 0.9)))
    return ribbit + _gap(rate, 0.3) + ribbit


def _monkey(rate):
    out = []
    for k in range(3):    # ooh ooh ooh ...
        out += _seg(rate, 0.12, 420 + k * 40, 620 + k * 40, "saw") + _gap(rate, 0.05)
    for k in range(2):    # ... aah aah!
        out += _seg(rate, 0.2, 950, 720, "saw", vib=(14, 0.03)) + _gap(rate, 0.06)
    return out


def _parrot(rate):
    squawk = (_seg(rate, 0.06, 900, 1600, "saw", vib=(35, 0.06), noise=0.25)
              + _seg(rate, 0.2, 1600, 950, "saw", vib=(35, 0.06), noise=0.25))
    return squawk + _gap(rate, 0.14) + squawk


def _songbird(rate):
    out = []
    for _ in range(5):
        out += _seg(rate, 0.045, 2600, 3800) + _gap(rate, 0.03)
    return out + _seg(rate, 0.18, 3500, 2300, vib=(30, 0.04))


def _toucan(rate):
    out = []
    for _ in range(3):    # croaky "rrk rrk rrk"
        out += _seg(rate, 0.11, 520, 430, "square", am=(48, 0.9)) + _gap(rate, 0.1)
    return out


def _elephant(rate):
    return (_seg(rate, 0.1, 260, 470, "saw", noise=0.1)
            + _seg(rate, 0.7, 470, 380, "saw", vib=(7, 0.04), noise=0.15))


# ---------------------------------------------------- autumn hollow critters
def _owl(rate):
    hoo = _seg(rate, 0.28, 400, 350, vib=(5, 0.01), noise=0.05)
    short = _seg(rate, 0.13, 390, 360, noise=0.05)
    return hoo + _gap(rate, 0.25) + short + _gap(rate, 0.08) + short + _gap(rate, 0.08) + hoo


def _crow(rate):
    caw = _seg(rate, 0.22, 760, 560, "saw", vib=(25, 0.05), noise=0.35)
    return caw + _gap(rate, 0.18) + caw + _gap(rate, 0.18) + caw


def _cricket(rate):
    out = []
    for _ in range(3):    # chirp-chirp-chirp, pause
        for _ in range(3):
            out += _seg(rate, 0.035, 4300, 4200, am=(90, 0.8)) + _gap(rate, 0.02)
        out += _gap(rate, 0.22)
    return out


def _wolf(rate):
    return (_seg(rate, 0.35, 280, 560, vib=(5, 0.02))
            + _seg(rate, 0.9, 560, 470, vib=(5, 0.03))
            + _seg(rate, 0.35, 470, 300, vib=(5, 0.03)))


def _ghost(rate):
    # a friendly "oooOOOooo"
    return (_seg(rate, 0.5, 230, 420, vib=(6, 0.04), noise=0.08, am=(3, 0.3))
            + _seg(rate, 0.7, 420, 210, vib=(6, 0.04), noise=0.08, am=(3, 0.3)))


def _cat(rate):
    return (_seg(rate, 0.08, 420, 700, "saw")
            + _seg(rate, 0.3, 700, 520, "saw", vib=(9, 0.03)))


# ------------------------------------------------------ lunar base chatter
# There are no animals on the moon, so the background sounds are radio beeps
# and the hum of a rover.
def _beep(rate):
    return (_seg(rate, 0.09, 880, wave="square") + _gap(rate, 0.06)
            + _seg(rate, 0.09, 880, wave="square") + _gap(rate, 0.06)
            + _seg(rate, 0.2, 1320, wave="square"))


def _static(rate):
    burst = _seg(rate, 0.16, 1800, 1800, noise=0.9, am=(45, 0.7))
    return burst + _gap(rate, 0.07) + burst + _gap(rate, 0.12) + _seg(rate, 0.1, 1800, 1800, noise=0.9, am=(45, 0.7))


def _ping(rate):
    ping = _seg(rate, 0.5, 1200, 1170)
    return ping + [v * 0.35 for v in _gap(rate, 0.25) + ping]


def _radio(rate):
    return (_seg(rate, 0.14, 500, 800, "square", noise=0.1) + _gap(rate, 0.05)
            + _seg(rate, 0.14, 800, 500, "square", noise=0.1) + _gap(rate, 0.05)
            + _seg(rate, 0.2, 650, 650, "square", noise=0.1))


def _rover(rate):
    return _seg(rate, 0.8, 90, 120, "saw", am=(14, 0.5), noise=0.2)


def _comms(rate):
    return sum((_seg(rate, 0.07, f, f, wave="square") + _gap(rate, 0.03) for f in (1000, 1250, 1500, 2000)), [])


# ------------------------------------------------------------- training camp
def _whistle(rate):
    return (_seg(rate, 0.12, 2500, 2700, vib=(40, 0.04), noise=0.1) + _gap(rate, 0.08)
            + _seg(rate, 0.4, 2700, 2600, vib=(40, 0.04), noise=0.1))


def _cheer(rate):
    return (_seg(rate, 0.3, 300, 420, noise=0.85, am=(7, 0.35))
            + _seg(rate, 0.5, 420, 360, noise=0.85, am=(7, 0.35)))


def _bounce(rate):
    out = []
    for gap, pitch in ((0.26, 150), (0.2, 135), (0.15, 120), (0.1, 110), (0.06, 100)):
        out += _seg(rate, 0.05, pitch, pitch * 0.6) + _gap(rate, gap)
    return out


def _clap(rate):
    out = []
    for _ in range(4):
        out += _seg(rate, 0.04, 1500, 1500, noise=1.0) + _gap(rate, 0.14)
    return out


# --------------------------------------------------------------- transit city
def _mix(*parts):
    """Play several tones at once (a chord), scaled so they don't clip."""
    n = max(len(p) for p in parts)
    return [sum(p[i] for p in parts if i < len(p)) / len(parts) for i in range(n)]


def _honk(rate):
    beep = _mix(_seg(rate, 0.16, 350, 350, "square"), _seg(rate, 0.16, 440, 440, "square"))
    return beep + _gap(rate, 0.08) + beep


def _bell(rate):
    ding = _mix(_seg(rate, 0.35, 1320, 1300, am=(9, 0.6)), _seg(rate, 0.35, 2640, 2600, am=(9, 0.6)))
    return ding + _gap(rate, 0.05) + ding


def _train(rate):
    horn = _mix(_seg(rate, 0.7, 277, 270, "saw"), _seg(rate, 0.7, 349, 342, "saw"),
                _seg(rate, 0.7, 415, 408, "saw"))
    clack = []
    for _ in range(4):
        clack += _seg(rate, 0.03, 180, 120, noise=0.9) + _gap(rate, 0.09)
    return horn + _gap(rate, 0.1) + clack


def _jet(rate):
    return _seg(rate, 1.2, 900, 300, noise=0.9, am=(1.5, 0.5))


def _pigeon(rate):
    coo = _seg(rate, 0.18, 330, 380, vib=(18, 0.05)) + _seg(rate, 0.3, 380, 300, vib=(18, 0.05))
    return coo + _gap(rate, 0.15) + coo


def _crosswalk(rate):
    out = []
    for _ in range(6):
        out += _seg(rate, 0.03, 2000, 2000, "square") + _gap(rate, 0.12)
    return out


ANIMALS = {"frog": _frog, "monkey": _monkey, "parrot": _parrot,
           "songbird": _songbird, "toucan": _toucan, "elephant": _elephant,
           "owl": _owl, "crow": _crow, "cricket": _cricket, "wolf": _wolf,
           "ghost": _ghost, "cat": _cat,
           "beep": _beep, "static": _static, "ping": _ping, "radio": _radio, "rover": _rover, "comms": _comms,
           "whistle": _whistle, "cheer": _cheer, "bounce": _bounce, "clap": _clap,
           "honk": _honk, "bell": _bell, "train": _train, "jet": _jet, "pigeon": _pigeon,
           "crosswalk": _crosswalk}


def _pack(samples, channels, volume=0.2):
    amp = 32767 * volume
    buf = array.array("h")
    for v in samples:
        buf.extend([int(v * amp)] * channels)
    return pygame.mixer.Sound(buffer=buf.tobytes())


def animal(name=None, volume=1.0, pool=None):
    """Play an animal call, picked at random from `pool` (default: all of them)
    and never the same one twice in a row."""
    global _last_animal
    if not (animals_on and _animals):
        return
    if name is None:
        name = random.choice([a for a in (pool or _animals) if a != _last_animal])
    _last_animal = name
    s = _animals[name]
    s.set_volume(volume)
    _ambient.play(s)


def toggle_animals():
    """Turn the background sounds (animals, rain and thunder) on or off."""
    global animals_on
    animals_on = not animals_on
    if not animals_on and _ambient:
        _ambient.stop()
        _rain_ch.stop()
    return animals_on


# ---------------------------------------------------------------- weather
def _rain_loop(rate, dur=2.0):
    """Hissing pink-ish noise with the odd louder patter; loops seamlessly."""
    out, lo = [], 0.0
    for _ in range(int(rate * dur)):
        w = random.uniform(-1, 1)
        lo = lo * 0.6 + w * 0.4          # soften the hiss a little
        v = lo * 0.7 + (random.uniform(-1, 1) if random.random() < 0.002 else 0)
        out.append(max(-1.0, min(1.0, v)))
    return out


def _thunder(rate, dur=2.2):
    """A deep rumble: heavily smoothed noise with a crack up front."""
    out, lo, lo2 = [], 0.0, 0.0
    n = int(rate * dur)
    for i in range(n):
        t = i / n
        lo = lo * 0.985 + random.uniform(-1, 1) * 0.15
        lo2 = lo2 * 0.9 + lo * 0.1
        env = min(1.0, t * 40) * (1 - t) ** 1.6 * (0.7 + 0.3 * math.sin(t * 23))
        crack = random.uniform(-1, 1) * max(0.0, 1 - t * 12) * 0.5
        out.append(max(-1.0, min(1.0, (lo2 * 6 + crack) * env)))
    return out


def rain(level):
    """Keep the rain loop playing at a volume matching how hard it's raining."""
    snd = _weather.get("rain")
    if not snd:
        return
    if not animals_on or level < 0.02:
        if _rain_ch.get_busy():
            _rain_ch.stop()
        return
    if not _rain_ch.get_busy():
        _rain_ch.play(snd, loops=-1)
    _rain_ch.set_volume(level)


def thunder(volume=1.0):
    snd = _weather.get("thunder")
    if snd and animals_on:
        snd.set_volume(volume)
        snd.play()
