"""Question generators for Jungle Relic Quest.

Most questions have a whole-number answer typed on the keypad. Factors &
multiples questions can also be a list of numbers, a list of factor pairs, or
a choice (yes / no, prime / composite / neither): see Question.kind.
Level 1 = Explorer (easier), level 2 = Expert (harder).
"""
import random
import re
from dataclasses import dataclass, field

import banks


@dataclass
class Question:
    topic: str
    prompt: str
    answer: object        # int; "yes" / "prime"... for a choice; frozenset for list and pairs
    unit: str = ""
    hint: str = ""
    explain: str = ""
    diagram: dict = field(default_factory=dict)
    kind: str = "number"  # number | list | pairs | choice
    choices: tuple = ()   # the buttons for a choice question
    shown: str = ""       # how to write the answer out, if not just str(answer)

    @property
    def answer_text(self):
        return self.shown or str(self.answer)


TOPICS = ("division", "perimeter", "area", "radius", "units", "equations", "factors")
# Bonus topic for the Challenge Relic dig sites (never in the final mixed challenge).
CHALLENGE_TOPIC = "remainders"

TOPIC_INFO = {
    "division": ("Division", "Division splits things into EQUAL groups. Think: what times the divisor makes the total?"),
    "perimeter": ("Perimeter", "Perimeter is the distance all the way AROUND a shape. Add up every side!"),
    "area": ("Area", "Area is how many squares cover the INSIDE of a shape. Length x width!"),
    "radius": ("Radius & Diameter", "Radius: center to edge. Diameter: all the way across. Diameter = 2 x radius!"),
    "units": ("Measurement Units", "Big unit to small unit: MULTIPLY. Small unit to big unit: DIVIDE! 1 ft = 12 in, 1 hr = 60 min, 1 lb = 16 oz, 1 gal = 4 qt."),
    "equations": ("Times As Many & Equations", "'Times as many' means MULTIPLY. 'More than' means ADD. A letter like x stands for the unknown number!"),
    "factors": ("Factors & Multiples", "Factors go INTO a number. Multiples come OUT of a number when you multiply it."),
    "remainders": ("Remainder Challenge", "Sometimes things don't split evenly! The REMAINDER is what's left over. It is always smaller than the number you divide by."),
}

ITEMS = ["gold coins", "jade beads", "arrowheads", "clay beads", "shiny gems",
         "bananas", "seashells", "dinosaur teeth"]
GROUPS = ["baskets", "backpacks", "crates", "explorers", "monkeys", "boxes"]
NAMES = ["Mia", "Jayla", "Mateo", "Priya", "Sam", "Leo", "Ava", "Kai"]


def _a(word):
    return f"{'an' if word[0] in 'aeiou' else 'a'} {word}"


def _sum_text(parts):
    return " + ".join(str(p) for p in parts)


# ---------------------------------------------------------------- division
def _place_parts(n):
    """Split n by place value: 172 -> [100, 70, 2] (zeros dropped)."""
    parts, place = [], 1
    while n:
        if n % 10:
            parts.append(n % 10 * place)
        n, place = n // 10, place * 10
    return parts[::-1]


def _and_list(nums):
    words = [f"{v:,}" for v in nums]
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + (", and " if len(words) > 2 else " and ") + words[-1]


def _split_hint(a, b, q):
    """Break-apart hint: 516 ÷ 3 -> 'Split 516 into 300, 210, and 6.'"""
    chunks = [b * p for p in _place_parts(q)]
    if len(chunks) < 2:
        return f"Think of a times fact: {b} × ? = {a:,}"
    return (f"Split {a:,} into {_and_list(chunks)}. Divide each part by {b}, "
            f"then add the answers!")


def _split_explain(a, b, q):
    parts = _place_parts(q)
    if len(parts) < 2:
        return f"{a:,} ÷ {b} = {q:,}, because {b} × {q:,} = {a:,}."
    steps = ", ".join(f"{b * p:,} ÷ {b} = {p:,}" for p in parts)
    return f"{steps}. Add them: {_sum_text(f'{p:,}' for p in parts)} = {q:,}. So {a:,} ÷ {b} = {q:,}."


SHARE_STORIES = [  # (story with {a} {b}, unit word for the answer)
    ("{a} explorers need to cross the river. Each raft carries {b} explorers. How many rafts do they need?", "rafts"),
    ("The team packs {a} snacks into {b} equal bags for the hike. How many snacks go in each bag?", ""),
    ("{b} friends share {a} stickers equally. How many stickers does each friend get?", ""),
    ("A trail is {a} steps long. Markers are placed every {b} steps. How many markers are there?", ""),
    ("{a} lanterns hang in {b} equal rows. How many lanterns are in each row?", ""),
]


def division(level, rng=random):
    if level == 1:
        kind = rng.choice(["fact", "fact", "share", "share", "missing", "break", "big"])
        b, q = rng.randint(2, 9), rng.randint(2, 10)
    else:
        kind = rng.choice(["fact", "share", "missing", "big", "split", "split", "near", "near", "story"])
        b, q = rng.randint(3, 12), rng.randint(3, 12)
    a = b * q
    item, group = rng.choice(ITEMS), rng.choice(GROUPS)

    if kind in ("big", "break"):  # 2-digit ÷ 1-digit, like 72 ÷ 6
        b = rng.randint(2, 9)
        q = rng.choice([n for n in range(11, 30 if level == 2 else 20) if b * n < 100])
        a = b * q
        if kind == "big":
            story, _ = rng.choice(SHARE_STORIES)
            prompt = story.format(a=a, b=b)
        else:
            prompt = "Crack the code on the stone tablet! Break the big number into friendly parts."
        return Question(
            "division", prompt, q,
            hint=_split_hint(a, b, q) if kind == "break" else f"How many groups of {b} make {a}? "
                 + _split_hint(a, b, q),
            explain=_split_explain(a, b, q),
            diagram={"kind": "tablet", "text": f"{a} ÷ {b} = ?"},
        )

    if kind in ("split", "story"):  # 3-digit ÷ 1-digit, like 248 ÷ 4 or 516 ÷ 3
        b = rng.randint(2, 9)
        q = rng.choice([n for n in range(21, 200) if 100 <= b * n <= 999 and n % 10])
        a = b * q
        if kind == "story":
            story, _ = rng.choice(SHARE_STORIES)
            prompt = story.format(a=a, b=b)
        else:
            prompt = "Crack the code on the stone tablet! Split the number into place-value parts."
        return Question(
            "division", prompt, q,
            hint=_split_hint(a, b, q),
            explain=_split_explain(a, b, q),
            diagram={"kind": "tablet", "text": f"{a} ÷ {b} = ?"},
        )

    if kind == "near":  # 4-digit ÷ 1-digit near a round number, like 2,360 ÷ 8
        b = rng.randint(3, 9)
        rnd_q = rng.choice([100, 200, 300, 400, 500])
        k = rng.randint(1, 9) * rng.choice([1, -1])
        q = rnd_q + k
        a = b * q
        while a < 1000:  # keep it a 4-digit number
            rnd_q, q, a = rnd_q + 100, q + 100, a + 100 * b
        more = k > 0
        return Question(
            "division",
            "A huge number is carved on the stone tablet! Use a nearby round number to crack it.",
            q,
            hint=(f"{b} × {rnd_q} = {b * rnd_q:,}. Is {a:,} a little more or a little less? "
                  f"How many more (or fewer) groups of {b} is that?"),
            explain=(f"{b} × {rnd_q} = {b * rnd_q:,}. {a:,} is {abs(a - b * rnd_q)} "
                     f"{'more' if more else 'less'}, which is {abs(k)} group{'s' if abs(k) != 1 else ''} of {b}. "
                     f"{rnd_q} {'+' if more else '-'} {abs(k)} = {q}."),
            diagram={"kind": "tablet", "text": f"{a:,} ÷ {b} = ?"},
        )

    small = a <= 60 and b <= 8 and q <= 12
    groups = {"kind": "groups", "total": a, "groups": b, "each": q, "rem": 0}
    explain = f"{a} ÷ {b} = {q}, because {b} × {q} = {a}."

    if kind == "fact":
        return Question(
            "division",
            "Crack the secret code carved on the stone tablet!",
            q,
            hint=f"How many groups of {b} make {a}? Think of a times fact: {b} × ? = {a}",
            explain=explain,
            diagram={"kind": "tablet", "text": f"{a} ÷ {b} = ?"},
        )
    if kind == "missing":
        return Question(
            "division",
            "The temple door has a missing number! What number goes in the box?",
            q,
            hint=f"A missing factor? Use division! {a} ÷ {b} = ?",
            explain=f"{q} × {b} = {a}, so the missing number is {q}.",
            diagram={"kind": "tablet", "text": f"? × {b} = {a}"},
        )
    # share
    return Question(
        "division",
        f"You dug up {a} {item}! Share them equally into {b} {group}. "
        f"How many go in each one?",
        q,
        hint=f"Think: {b} × ? = {a}. Or count by {b}s until you reach {a}!",
        explain=explain,
        diagram=groups if small else {"kind": "tablet", "text": f"{a} ÷ {b} = ?"},
    )


# ----------------------------------------- remainders (Challenge Relics only)
def _rem_diagram(a, b, q, r):
    if a <= 60 and b <= 8 and q <= 12:
        return {"kind": "groups", "total": a, "groups": b, "each": q, "rem": r}
    return {"kind": "tablet", "text": f"{a:,} ÷ {b} = ? R ?"}


def remainders(level, rng=random):
    """Division that doesn't come out even. Many are two-part (Part A, Part B)."""
    kinds = ["qr", "qr", "left_over", "each_rem", "cartons", "leftover_units"]
    kind = rng.choice(kinds)
    if level == 1:
        b, q = rng.randint(3, 6), rng.randint(2, 12)
    else:
        b = rng.randint(3, 9)
        q = rng.choice([rng.randint(11, 40), rng.randint(20, 99), rng.randint(100, 199)])
    r = rng.randint(1, b - 1)
    a = b * q + r
    item, group = rng.choice(ITEMS), rng.choice(GROUPS)
    diagram = _rem_diagram(a, b, q, r)
    fit = f"{b} × {q} = {b * q:,}."
    explain = f"{a:,} ÷ {b} = {q} R {r}, because {b} × {q} = {b * q:,} and {b * q:,} + {r} = {a:,}."

    if kind == "qr":  # 47 ÷ 5 = 9 R2, typed as two parts
        return [
            Question(
                "remainders",
                f"Part A: Divide {a:,} by {b}. It won't come out even! "
                f"What is the QUOTIENT (the whole number part)?",
                q, "",
                f"Find the biggest number of {b}s that fit in {a:,} without going over. "
                + (f"Start with {b} × {q // 10 * 10} = {b * (q // 10 * 10):,}. How many more {b}s fit?"
                   if q >= 10 else f"Count by {b}s, but don't go past {a}!"),
                f"{fit} One more {b} would be {b * (q + 1):,}, too big! So the quotient is {q}.",
                diagram,
            ),
            Question(
                "remainders",
                f"Part B: {a:,} ÷ {b} = {q} R ?  What is the REMAINDER?",
                r, "",
                f"{fit} How far is {b * q:,} from {a:,}?",
                explain,
                diagram,
            ),
        ]
    if kind == "left_over":
        return Question(
            "remainders",
            f"You found {a:,} {item}. You split them equally into {b} {group}. "
            f"How many are LEFT OVER?",
            r, "",
            f"Find the biggest number of {b}s that fit in {a:,}: {fit} Then {a:,} - {b * q:,} = ?",
            explain + f" That means {r} left over!",
            diagram,
        )
    if kind == "each_rem":
        return Question(
            "remainders",
            f"You found {a:,} {item}. You split them equally into {b} {group}. "
            f"How many go in EACH one? (Some are left over!)",
            q, "",
            f"Find the biggest number of {b}s that fit in {a:,}: {b} × ? is close to {a:,} but not over.",
            explain + f" Each gets {q}, with {r} left over.",
            diagram,
        )
    if kind == "cartons":  # fill completely vs. need to hold them all
        size = rng.choice([6, 8, 10, 12]) if level == 2 else rng.choice([4, 5, 6])
        full = rng.randint(3, 9) if level == 1 else rng.randint(6, 15)
        extra = rng.randint(1, size - 1)
        eggs = size * full + extra
        name = rng.choice(NAMES)
        thing, box = rng.choice([("eggs", "cartons"), ("cupcakes", "boxes"), ("apples", "crates"),
                                 ("crayons", "packs"), ("tennis balls", "cans")])
        return [
            Question(
                "remainders",
                f"Part A: {name} packs {eggs} {thing} into {box} that hold {size} each. "
                f"How many {box} can {name} fill COMPLETELY?",
                full, box,
                f"{size} × {full} = {size * full}. Can another one be filled with the "
                f"{extra} left over?",
                f"{eggs} ÷ {size} = {full} R {extra}. Only {full} {box} are full.",
                {"kind": "tablet", "text": f"{eggs} ÷ {size} = ? R ?"},
            ),
            Question(
                "remainders",
                f"Part B: How many {box} does {name} need to hold ALL {eggs} {thing}?",
                full + 1, box,
                f"{full} {box} hold {size * full} {thing}. The {extra} leftover {thing} need a box too!",
                f"{eggs} ÷ {size} = {full} R {extra}. The {extra} extra need one more, so {full} + 1 = {full + 1}.",
                {"kind": "tablet", "text": f"{eggs} ÷ {size} = ? R ?"},
            ),
        ]
    # leftover units: 50 inches = 4 feet 2 inches, 135 minutes = 2 hours 15 minutes
    big, small, f, story = rng.choice([
        ("feet", "inches", 12, "A rope is {n} inches long."),
        ("hours", "minutes", 60, "A movie is {n} minutes long."),
        ("hours", "minutes", 60, "The hike takes {n} minutes."),
        ("pounds", "ounces", 16, "A pumpkin weighs {n} ounces."),
        ("yards", "feet", 3, "A banner is {n} feet long."),
    ])
    whole = rng.randint(2, 4) if level == 1 else rng.randint(3, 9)
    extra = rng.randint(1, f - 1)
    n = whole * f + extra
    fact = {"inches": "12 inches = 1 foot", "minutes": "60 minutes = 1 hour",
            "ounces": "16 ounces = 1 pound", "feet": "3 feet = 1 yard"}[small]
    return [
        Question(
            "remainders",
            f"Part A: {story.format(n=n)} That's ___ {big} ___ {small}. How many whole {big.upper()}?",
            whole, big,
            f"{fact}. Divide {n} by {f}: {f} × {whole} = {f * whole}.",
            f"{n} ÷ {f} = {whole} R {extra}. That's {whole} whole {big}.",
            {"kind": "units", "text": f"{n} {_ABBR[small]} = ? {_ABBR[big]} ? {_ABBR[small]}",
             "fact": fact},
        ),
        Question(
            "remainders",
            f"Part B: {n} {small} = {whole} {big} and how many {small.upper()}?",
            extra, small,
            f"The remainder is the leftover {small}! {n} - {f * whole} = ?",
            f"{n} ÷ {f} = {whole} R {extra}, so {n} {small} = {whole} {big} {extra} {small}.",
            {"kind": "units", "text": f"{n} {_ABBR[small]} = {whole} {_ABBR[big]} ? {_ABBR[small]}",
             "fact": fact},
        ),
    ]


# --------------------------------------------------------------- perimeter
RECT_PLACES = [
    "A rope fence goes around the dig site.",
    "An old stone wall goes around the temple garden.",
    "A golden border goes around an ancient map.",
    "Vines grow all the way around a secret trapdoor.",
]


def perimeter(level, rng=random):
    kinds = ["rect", "rect", "square", "tri"]
    if level == 2:
        kinds += ["missing", "missing", "poly"]
    kind = rng.choice(kinds)
    unit = rng.choice(["m", "ft"])

    if kind == "rect":
        if level == 1:
            w, h = rng.randint(4, 12), rng.randint(2, 8)
        else:
            w, h = rng.randint(8, 25), rng.randint(4, 18)
        if h >= w:
            w, h = h + 1, w
        p = 2 * (w + h)
        labels = ({"top": w, "bottom": w, "left": h, "right": h} if level == 1
                  else {"top": w, "left": h})
        hint = ("Walk all the way around! Add all 4 sides." if level == 1 else
                f"Opposite sides of a rectangle are equal. Add {w} + {h} + {w} + {h}.")
        return Question(
            "perimeter",
            f"{rng.choice(RECT_PLACES)} What is the PERIMETER?",
            p, unit, hint,
            f"{_sum_text([w, h, w, h])} = {p} {unit}",
            {"kind": "rect", "w": w, "h": h, "labels": labels, "unit": unit, "style": "wall"},
        )
    if kind == "square":
        s = rng.randint(2, 12) if level == 1 else rng.randint(6, 25)
        return Question(
            "perimeter",
            "This square courtyard needs a new wall around it. "
            "How long is the wall? (Find the perimeter.)",
            4 * s, unit,
            f"A square has 4 EQUAL sides. {s} + {s} + {s} + {s}, or 4 × {s}.",
            f"4 × {s} = {4 * s} {unit}",
            {"kind": "rect", "w": s, "h": s, "labels": {"top": s}, "unit": unit,
             "style": "wall", "note": "All sides equal!"},
        )
    if kind == "tri":
        top = 12 if level == 1 else 25
        while True:
            a, b, c = (rng.randint(3, top) for _ in range(3))
            if a + b > c and a + c > b and b + c > a:
                break
        p = a + b + c
        return Question(
            "perimeter",
            "Explorers hiked around this triangle-shaped trail. How far did they walk?",
            p, unit, "Add the lengths of all 3 sides!",
            f"{_sum_text([a, b, c])} = {p} {unit}",
            {"kind": "tri", "sides": (a, b, c), "unit": unit},
        )
    if kind == "missing":
        w, h = rng.randint(6, 20), rng.randint(3, 15)
        if h >= w:
            w, h = h + 1, w
        p = 2 * (w + h)
        return Question(
            "perimeter",
            f"The fence around this rectangle is {p} {unit} long. "
            f"How long is the side marked '?'",
            h, unit,
            f"Two sides (one long + one short) make HALF the perimeter. "
            f"{p} ÷ 2 = {p // 2}. Then {p // 2} - {w} = ?",
            f"{p} ÷ 2 = {p // 2}, and {p // 2} - {w} = {h} {unit}",
            {"kind": "rect", "w": w, "h": h, "labels": {"top": w, "left": "?"},
             "unit": unit, "style": "wall"},
        )
    # regular polygon
    n, name = rng.choice([(5, "pentagon"), (6, "hexagon"), (8, "octagon")])
    s = rng.randint(3, 12)
    return Question(
        "perimeter",
        f"This magic {name} stone has {n} EQUAL sides. What is its perimeter?",
        n * s, "cm",
        f"Count the sides: there are {n}. Each is {s} cm. {n} × {s} = ?",
        f"{n} × {s} = {n * s} cm",
        {"kind": "poly", "n": n, "side": s, "unit": "cm"},
    )


# -------------------------------------------------------------------- area
def area(level, rng=random):
    kinds = ["grid", "grid", "square", "missing", "frame"]
    if level == 2:
        kinds += ["plain", "plain", "missing", "frame"]
    kind = rng.choice(kinds)

    if kind == "frame":
        return frame(level, rng)

    if kind in ("grid", "plain"):
        if level == 1:
            w, h = rng.randint(3, 9), rng.randint(2, 6)
        else:
            w, h = rng.randint(4, 12), rng.randint(3, 10)
        a = w * h
        grid = kind == "grid"
        return Question(
            "area",
            "Colorful mosaic tiles cover the temple floor. "
            + ("Each square is 1 square meter. " if grid else "")
            + "What is the AREA of the floor?",
            a, "sq m",
            (f"Count the squares, or multiply rows × columns: {h} × {w}." if grid
             else f"Area = length × width. Multiply {w} × {h}."),
            f"{h} rows × {w} columns = {a} sq m" if grid else f"{w} × {h} = {a} sq m",
            {"kind": "rect", "w": w, "h": h, "labels": {"top": w, "left": h},
             "unit": "m", "style": "tiles", "grid": grid},
        )
    if kind == "square":
        s = rng.randint(2, 8) if level == 1 else rng.randint(5, 12)
        return Question(
            "area",
            "A square treasure rug lies in the tomb. What is its AREA?",
            s * s, "sq m",
            f"A square's sides are all equal, so area = {s} × {s}.",
            f"{s} × {s} = {s * s} sq m",
            {"kind": "rect", "w": s, "h": s, "labels": {"top": s, "left": s},
             "unit": "m", "style": "tiles", "grid": level == 1},
        )
    # missing side: area ÷ known side — division in disguise!
    w, h = (rng.randint(3, 9), rng.randint(2, 6)) if level == 1 else (rng.randint(4, 12), rng.randint(3, 10))
    a = w * h
    return Question(
        "area",
        f"This secret room has an AREA of {a} sq m. One side is {w} m. "
        f"How long is the side marked '?'",
        h, "m",
        f"Area = length × width, so the missing side = area ÷ length: {a} ÷ {w} = ?",
        f"{a} ÷ {w} = {h} m, because {w} × {h} = {a}",
        {"kind": "rect", "w": w, "h": h, "labels": {"top": w, "left": "?"},
         "unit": "m", "style": "tiles", "grid": False, "center": f"Area = {a} sq m"},
    )


def frame(level, rng=random):
    """Two-part: perimeter + length -> width (Part A), then width -> area (Part B)."""
    if level == 1:
        L = rng.randint(5, 12)
        W = rng.randint(2, L - 1)
    else:
        L = rng.randint(12, 25)
        W = rng.randint(6, L - 2)
    P = 2 * (L + W)
    name = rng.choice(NAMES)
    half = P // 2
    pic = {"kind": "rect", "w": L, "h": W, "unit": "in", "style": "frame"}
    return [
        Question(
            "area",
            f"Part A: {name} uses {P} inches of wood to frame a painting. "
            f"The painting is {L} inches long. What is its WIDTH?",
            W, "in",
            f"The wood goes all the way AROUND, so {P} in is the perimeter. "
            f"One length + one width is half: {P} ÷ 2 = {half}. Then {half} - {L} = ?",
            f"{P} ÷ 2 = {half}, and {half} - {L} = {W} in. Check: {_sum_text([L, W, L, W])} = {P}",
            {**pic, "labels": {"top": L, "left": "?"}, "center": f"Frame = {P} in"},
        ),
        Question(
            "area",
            f"Part B: {name}'s painting is {L} inches long and {W} inches wide. "
            f"What is the AREA of the painting?",
            L * W, "sq in",
            f"Area = length × width. Multiply {L} × {W}.",
            f"{L} × {W} = {L * W} sq in",
            {**pic, "labels": {"top": L, "left": W}, "center": "Area = ?"},
        ),
    ]


# ------------------------------------------------------- radius & diameter
def radius(level, rng=random):
    kinds = ["r2d", "d2r", "r2d", "d2r", "row"]
    if level == 2:
        kinds += ["square", "row"]
    kind = rng.choice(kinds)
    unit = rng.choice(["cm", "m"])
    top = 12 if level == 1 else 50

    if kind == "r2d":
        r = rng.randint(2, top)
        thing = rng.choice(["Sun Medallion", "golden shield", "round stone table", "ancient drum"])
        return Question(
            "radius",
            f"The RADIUS of the {thing} is {r} {unit}. What is its DIAMETER?",
            2 * r, unit,
            f"The diameter goes all the way across, through the center. "
            f"That's 2 radii: {r} + {r}.",
            f"Diameter = 2 × radius = 2 × {r} = {2 * r} {unit}",
            {"kind": "circle", "radius": r, "diameter": "?", "unit": unit},
        )
    if kind == "d2r":
        d = 2 * rng.randint(2, top)
        thing = rng.choice(["ancient well", "round temple window", "giant stone coin", "jungle pond"])
        return Question(
            "radius",
            f"The {thing} is {d} {unit} across (that's the DIAMETER). What is its RADIUS?",
            d // 2, unit,
            f"The radius goes from the center to the edge. It is HALF the diameter: {d} ÷ 2.",
            f"Radius = diameter ÷ 2 = {d} ÷ 2 = {d // 2} {unit}",
            {"kind": "circle", "radius": "?", "diameter": d, "unit": unit},
        )
    if kind == "row":
        n = 2 if level == 1 else rng.randint(2, 4)
        r = rng.randint(1, 6) if level == 1 else rng.randint(2, 10)
        return Question(
            "radius",
            f"{n} stone wheels sit in a row, touching. Each wheel has a RADIUS of {r} {unit}. "
            f"How long is the whole row?",
            n * 2 * r, unit,
            f"First find one wheel's diameter: 2 × {r} = {2 * r}. "
            f"Then add up {n} of them!",
            f"Each wheel is {2 * r} {unit} across. {n} × {2 * r} = {n * 2 * r} {unit}",
            {"kind": "circles", "n": n, "radius": r, "unit": unit},
        )
    s = 2 * rng.randint(3, 25)
    return Question(
        "radius",
        f"A round shield fits exactly inside a square box. Each side of the box is {s} {unit}. "
        f"What is the shield's RADIUS?",
        s // 2, unit,
        f"The shield's diameter is the same as the box's side ({s}). "
        f"The radius is half of that!",
        f"Diameter = {s}, so radius = {s} ÷ 2 = {s // 2} {unit}",
        {"kind": "circle_square", "side": s, "unit": unit},
    )


# ------------------------------------------------------ measurement units
# (big unit, small unit, how many small in one big, what it measures)
CONVERSIONS = [
    ("foot", "inch", 12, "length"),
    ("yard", "foot", 3, "length"),
    ("yard", "inch", 36, "length"),
    ("hour", "minute", 60, "time"),
    ("day", "hour", 24, "time"),
    ("pound", "ounce", 16, "weight"),
    ("gallon", "quart", 4, "capacity"),
    ("meter", "centimeter", 100, "length"),
    ("kilogram", "gram", 1000, "weight"),
]
_PLURAL = {"foot": "feet", "inch": "inches"}
_ABBR = {"inch": "in", "foot": "ft", "yard": "yd", "hour": "hr", "minute": "min", "day": "days",
         "pound": "lb", "ounce": "oz", "gallon": "gal", "quart": "qt", "meter": "m",
         "centimeter": "cm", "kilogram": "kg", "gram": "g"}
_ABBR.update({"inches": "in", "feet": "ft", "yards": "yd", "hours": "hr", "minutes": "min",
              "pounds": "lb", "ounces": "oz"})
UNIT_STORIES = {  # {n} {u} get filled in
    "length": ["The {thing} is {n} {u} long.", "The explorers measure a {thing}. It is {n} {u} long."],
    "time": ["The expedition lasts {n} {u}.", "The explorers hike for {n} {u}.", "The campfire burns for {n} {u}."],
    "weight": ["A treasure sack weighs {n} {u}.", "The giant pumpkin weighs {n} {u}.", "A stone statue weighs {n} {u}."],
    "capacity": ["The water barrel holds {n} {u}.", "The explorers carry {n} {u} of lemonade."],
}
UNIT_THINGS = ["rope", "vine", "snake", "bridge plank", "tunnel", "fallen log", "dinosaur bone"]
# Explorer rank sticks to the friendlier conversion facts.
EASY_CONVERSIONS = {"foot", "yard", "hour", "pound", "gallon", "meter", "kilogram"}
STRATEGY = "Is the new unit bigger or smaller? Bigger unit means fewer of them, so DIVIDE. " \
           "Smaller unit means more of them, so MULTIPLY."


def _plural(word, n=2):
    return word if n == 1 else _PLURAL.get(word, word + "s")


def _fact(big, small, f):
    return f"1 {big} = {f:,} {_plural(small)}"


def _story(kind, n, unit, rng, extra=None, small=None):
    """One-sentence setting, e.g. 'The rope is 5 feet long.' With `extra`, the
    amount is mixed units: 'The rope is 5 feet 4 inches long.'"""
    u = _plural(unit, n) + (f" {extra} {_plural(small, extra)}" if extra else "")
    return rng.choice(UNIT_STORIES[kind]).format(n=f"{n:,}", u=u, thing=rng.choice(UNIT_THINGS))


def units(level, rng=random):
    kinds = ["big2small", "big2small", "small2big", "small2big", "word"]
    if level == 2:
        kinds += ["mixed", "mixed", "word"]
    kind = rng.choice(kinds)

    if kind == "word":
        return _unit_word_problem(level, rng)

    pool = [c for c in CONVERSIONS if level == 2 or (c[0] in EASY_CONVERSIONS and c[2] != 36)]
    if kind == "mixed":
        pool = [c for c in pool if c[2] in (3, 12, 16, 60, 24)]
    big, small, f, what = rng.choice(pool)
    fact = _fact(big, small, f)
    top = 9 if f >= 100 or level == 1 else (20 if f <= 16 else 12)
    n = rng.randint(2, top)
    diagram = {"kind": "units", "fact": fact}

    if kind == "mixed":  # 3 feet 5 inches = ? inches, 2 hours 15 minutes = ? minutes
        extra = rng.randint(1, f - 1)
        total = n * f + extra
        return Question(
            "units",
            f"{_story(what, n, big, rng, extra, small)} How many {_plural(small).upper()} is that in all?",
            total, _ABBR[small],
            f"First change {n} {_plural(big)} to {_plural(small)}: {n} × {f} = {n * f}. "
            f"Then add the extra {extra}.",
            f"{n} × {f} = {n * f}, and {n * f} + {extra} = {total} {_plural(small)}",
            {**diagram, "text": f"{n} {_ABBR[big]} {extra} {_ABBR[small]} = ? {_ABBR[small]}"},
        )
    if kind == "small2big":
        return Question(
            "units",
            f"{_story(what, n * f, small, rng)} How many {_plural(big).upper()} is that?",
            n, _ABBR[big],
            f"{STRATEGY} {fact}: {n * f:,} ÷ {f:,} = ?",
            f"Bigger unit, so fewer of them: {n * f:,} ÷ {f:,} = {n} {_plural(big, n)}",
            {**diagram, "text": f"{n * f:,} {_ABBR[small]} = ? {_ABBR[big]}"},
        )
    return Question(
        "units",
        f"{_story(what, n, big, rng)} How many {_plural(small).upper()} is that?",
        n * f, _ABBR[small],
        f"{STRATEGY} {fact}: {n} × {f:,} = ?",
        f"Smaller unit, so more of them: {n} × {f:,} = {n * f:,} {_plural(small)}",
        {**diagram, "text": f"{n} {_ABBR[big]} = ? {_ABBR[small]}"},
    )


def _unit_word_problem(level, rng):
    """Change units, then divide evenly. Explorer rank gets it as Part A + Part B."""
    name = rng.choice(NAMES)
    templates = [  # (big, small, f, story, question, answer unit)
        ("foot", "inch", 12, "A ribbon is {n} feet long. {name} cuts it into pieces that are {k} inches long.",
         "How many pieces are there?", "pieces", "count"),
        ("hour", "minute", 60, "Practice is {n} hours long and split into {k} equal drills.",
         "How many minutes is each drill?", "min", "share"),
        ("pound", "ounce", 16, "A recipe uses {n} pounds of flour split evenly into {k} batches.",
         "How many ounces go in each batch?", "oz", "share"),
        ("kilogram", "gram", 1000, "{n} kilograms of birdseed is split evenly into {k} feeders.",
         "How many grams go in each feeder?", "g", "share"),
        ("gallon", "quart", 4, "{name} makes {n} gallons of lemonade and pours it evenly into {k} pitchers.",
         "How many quarts go in each pitcher?", "qt", "share"),
        ("yard", "foot", 3, "A fence is {n} yards long. Posts are put every {k} feet.",
         "How many sections of fence are there?", "", "count"),
    ]
    big, small, f, story, ask, unit, _ = rng.choice(templates)
    while True:
        n = rng.randint(2, 5 if level == 1 else 9)
        total = n * f
        ks = [k for k in range(2, 13) if total % k == 0 and total // k > 1 and k != total]
        if ks:
            break
    k = rng.choice(ks)
    ans = total // k
    text = story.format(n=n, k=k, name=name)
    convert_hint = f"First change {n} {_plural(big)} into {_plural(small)}: {n} × {f:,} = {total:,}."
    explain = f"{n} × {f:,} = {total:,} {_plural(small)}, and {total:,} ÷ {k} = {ans:,}."
    diagram = {"kind": "units", "fact": _fact(big, small, f), "text": f"{total:,} ÷ {k} = ?"}
    if level == 1:
        return [
            Question(
                "units",
                f"Part A: {text} First, how many {_plural(small).upper()} is {n} {_plural(big)}?",
                total, _ABBR[small],
                f"BIG unit to small unit: MULTIPLY. {_fact(big, small, f)}. {n} × {f:,} = ?",
                f"{n} × {f:,} = {total:,} {_plural(small)}",
                {**diagram, "text": f"{n} {_ABBR[big]} = ? {_ABBR[small]}"},
            ),
            Question(
                "units",
                f"Part B: {text} {ask}",
                ans, unit,
                f"You found {total:,} {_plural(small)}. Now divide: {total:,} ÷ {k} = ?",
                explain,
                diagram,
            ),
        ]
    return Question("units", f"{text} {ask}", ans, unit, convert_hint + f" Then divide by {k}.",
                    explain, {**diagram, "text": f"{n} {_ABBR[big]} = ? {_ABBR[small]}"})


# ------------------------------------- times as many, more than & equations
WEIGH = [("apple", "pineapple", "banana"), ("mango", "watermelon", "papaya"),
         ("lime", "coconut", "orange"), ("egg", "jackfruit", "kiwi")]
LETTERS = "xnwabmy"


def _tape_row(label, value, count=1, name=None, total=None, **kw):
    return {"name": name, "parts": [(label, value)] * count, "total": total, **kw}


def equations(level, rng=random):
    kinds = ["times", "times", "more", "eq_add", "eq_mult", "eq_total"]
    if level == 2:
        kinds += ["eq_sub", "eq_mult", "more"]
    kind = rng.choice(kinds)

    if kind == "more":  # two-part: "times as much" vs "more than"
        small, big, other = rng.choice(WEIGH)
        if level == 1:
            w, m = rng.randint(10, 30), rng.randint(2, 5)
        else:
            w, m = rng.randint(20, 95), rng.randint(3, 9)
        base = _tape_row(w, w, name=small)
        return [
            Question(
                "equations",
                f"Part A: {_a(small).capitalize()} weighs {w} grams. {_a(big).capitalize()} weighs "
                f"{m} TIMES as much as the {small}. How much does the {big} weigh?",
                w * m, "g",
                f"'Times as much' means MULTIPLY. The {big} is {m} {small}s put together: {m} × {w} = ?",
                f"{m} × {w} = {w * m} grams",
                {"kind": "tape", "rows": [base, _tape_row(w, w, m, big, "?")]},
            ),
            Question(
                "equations",
                f"Part B: The {small} weighs {w} grams. {_a(other).capitalize()} weighs {m} MORE "
                f"grams than the {small}. How much does the {other} weigh?",
                w + m, "g",
                f"'More than' means ADD, not times! {w} + {m} = ?",
                f"{w} + {m} = {w + m} grams. (Times as much would be {w * m}. Big difference!)",
                {"kind": "tape", "rows": [base, {"name": other, "parts": [(w, w), (m, m)], "total": "?"}]},
            ),
        ]

    if kind == "times":  # "30 is 3 times as many as 10"
        name = rng.choice(NAMES)
        if level == 1:
            s, m = rng.randint(2, 10), rng.randint(2, 5)
        else:
            s, m = rng.choice([rng.randint(3, 12), 10, 20, 50]), rng.randint(2, 9)
        big = s * m
        miss = rng.choice(["product", "factor", "base"])
        said = {"product": f"? is {m} times as many as {s}.",
                "factor": f"{big} is ? times as many as {s}.",
                "base": f"{big} is {m} times as many as ?."}[miss]
        answer, hint = {
            "product": (big, f"'{m} times as many as {s}' means {m} × {s}."),
            "factor": (m, f"How many {s}s fit in {big}? Count the {s}s, or {big} ÷ {s} = ?"),
            "base": (s, f"{big} is split into {m} EQUAL parts. {big} ÷ {m} = ?"),
        }[miss]
        part = "?" if miss == "base" else s
        rows = [_tape_row(part, s, total=None),
                _tape_row(part, s, m, total="?" if miss == "product" else big,
                          merge=miss == "factor")]
        return Question(
            "equations",
            f'{name} says, "{said}" Look at the tape model. What number is missing?',
            answer, "",
            hint,
            f"{big} = {m} × {s}. So {big} is {m} times as many as {s}!",
            {"kind": "tape", "rows": rows},
        )

    v = rng.choice(LETTERS)
    top = 50 if level == 1 else 100
    if kind in ("eq_add", "eq_sub"):
        total = rng.randint(15, top)
        x = rng.randint(3, total - 3)
        known = total - x
        if kind == "eq_add":
            eq, rows = f"{v} + {known} = {total}", [{"parts": [(v, x), (known, known)], "total": total}]
        else:
            eq, rows = f"{total} - {v} = {known}", [{"parts": [(known, known), (v, x)], "total": total}]
        return Question(
            "equations",
            f"Write an equation for the tape diagram. Then find the value of the unknown, {v}.",
            x, "",
            f"Equation: {eq}. A part is missing, so SUBTRACT: {total} - {known} = ?",
            f"{eq}, so {v} = {total} - {known} = {x}",
            {"kind": "tape", "rows": rows},
        )
    if level == 1:
        k, x = rng.randint(2, 5), rng.randint(2, 9)
    else:
        k, x = rng.randint(3, 9), rng.randint(3, 12)
    total = k * x
    if kind == "eq_mult":  # 4 × n = 28
        eq = f"{k} × {v} = {total}"
        return Question(
            "equations",
            f"Write an equation for the tape diagram. Then find the value of the unknown, {v}.",
            x, "",
            f"Equation: {eq}. {total} is split into {k} equal parts. {total} ÷ {k} = ?",
            f"{eq}, so {v} = {total} ÷ {k} = {x}",
            {"kind": "tape", "rows": [_tape_row(v, x, k, total=total)]},
        )
    # eq_total: w = 4 × 7
    eq = f"{v} = {k} × {x}"
    return Question(
        "equations",
        f"Write an equation for the tape diagram. Then find the value of the unknown, {v}.",
        total, "",
        f"Equation: {eq}. There are {k} equal parts of {x}. Multiply!",
        f"{eq} = {total}",
        {"kind": "tape", "rows": [_tape_row(x, x, k, total=v)]},
    )


# ------------------------------------------------- problem banks (problem-banks/*.md)
# Factors & multiples live entirely in problem-banks/factors.md; other banks add to a topic
# or make a new one (see banks.py).
CHOICES = {"yes_no": ("yes", "no"), "prime_composite": ("prime", "composite", "neither")}
_NUMBER = re.compile(r"\d+|\d{1,3}(,\d{3})+")
_PAIR = re.compile(r"(\d+)\s*[x×*]\s*(\d+)", re.I)
_TABLET_CATEGORIES = {"factors_list", "factor_pairs", "is_factor", "is_multiple", "multiples_list",
                      "prime_composite", "common", "word_problem"}


def _nums(text):
    return [int(v) for v in re.findall(r"\d+", text.replace(",", ""))] if text else []


def _pair_set(text):
    """'1 × 20, 10 x 2' -> {(1, 20), (2, 10)}, or None if a chunk isn't a pair."""
    chunks = [c for c in re.split(r"[,;]", text) if c.strip()]
    pairs = [_PAIR.fullmatch(c.strip()) for c in chunks]
    if not pairs or not all(pairs):
        return None
    return frozenset(tuple(sorted((int(m[1]), int(m[2])))) for m in pairs)


def _list_set(text):
    return frozenset(int(v) for v in re.findall(r"\d+", text))


def _tablet_text(cat, q):
    """A few words for the stone tablet that point at what to think about."""
    n = re.findall(r"\d+", q)
    if cat == "factors_list":
        return f"Factors of {n[0]}"
    if cat == "factor_pairs":
        return f"? × ? = {n[0]}"
    if cat == "is_factor":
        return f"{n[1]} ÷ {n[0]} = ?"
    if cat == "is_multiple":
        return f"{n[0]} ÷ {n[1]} = ?"
    if cat == "multiples_list":
        return f"{n[0]}, {2 * int(n[0])}, ..." if len(n) == 1 else f"{n[0]} × ? = ?"
    if cat == "prime_composite":
        return f"{n[0]} = ? × ?" if len(n) == 1 else f"Primes: {n[0]} to {n[1]}"
    if cat == "common":
        return f"{n[0]} and {n[1]}"
    return "Factor or multiple?"


def build_question(topic, item):
    """A banks.Item -> a Question. Raises if the answer can't be read in its answer_type."""
    kind, ans, shown, choices = item.answer_type, item.answer, "", ()
    if kind == "number":
        answer = int(ans.replace(",", ""))
    elif kind in CHOICES:
        answer, choices, kind, shown = ans.lower(), CHOICES[kind], "choice", ans.upper()
        if answer not in choices:
            raise ValueError(f"'{ans}' isn't one of {', '.join(choices)}")
    elif kind == "pairs":
        answer, shown = _pair_set(ans), ans
        if answer is None:
            raise ValueError(f"can't read '{ans}' as pairs like 4 × 5")
    else:
        answer, kind, shown = _list_set(ans), "list", ans
        if not answer:
            raise ValueError("a list answer needs at least one number")
    legacy = topic == "factors" and item.category in _TABLET_CATEGORIES   # tablet words for the factors bank's categories
    text = item.tablet or (_tablet_text(item.category, item.prompt) if legacy else "")
    return Question(topic, item.prompt, answer, "", item.hint,
                    item.explain or f"The answer is {shown or answer}.",
                    {"kind": "tablet", "text": text} if text else {}, kind, choices, shown)


BUILTIN_TOPICS = (*TOPICS, CHALLENGE_TOPIC)
LIBRARY = banks.load(builtin_topics=BUILTIN_TOPICS, words={"name": NAMES, "item": ITEMS, "group": GROUPS},
                     build=build_question)


def _from_bank(topic, level, rng):
    """The next banked problem as a Question (or [Part A, Part B]), or None if the bank has none for this rank."""
    items = LIBRARY.deal(topic, level, rng) if topic in LIBRARY else None
    if not items:
        return None
    qs = [build_question(topic, it) for it in items]
    return qs if len(qs) > 1 else qs[0]


def _banked(topic, builtin):
    """A generator that mixes the topic's bank with its built-in generator 50 / 50 (or uses only the bank for `mode: replace`)."""
    def generate(level, rng=random):
        use_bank = topic in LIBRARY and (builtin is None or LIBRARY.topics[topic].mode == "replace"
                                         or rng.random() < 0.5)
        return (use_bank and _from_bank(topic, level, rng)) or builtin(level, rng)
    return generate


def _times_fallback(level, rng=random):
    """Only used if factors.md is missing or has nothing for this rank."""
    n = rng.randint(3, 9 if level == 1 else 12)
    return Question("factors", f"List the first five multiples of {n}.", frozenset(n * i for i in range(1, 6)),
                    hint=f"Skip-count by {n}.", explain=f"{n}, {2 * n}, {3 * n}, {4 * n}, {5 * n}.",
                    diagram={"kind": "tablet", "text": f"{n}, {2 * n}, ..."}, kind="list",
                    shown=", ".join(str(n * i) for i in range(1, 6)))


def check(q, text):
    """True / False for the player's answer, or None if it can't be read (try again, no penalty)."""
    text = text.strip()
    if q.kind == "choice":
        word = text.lower()
        return next((c == q.answer for c in q.choices if word in (c, c[0])), None)
    if q.kind == "pairs":
        got = _pair_set(text)
        return None if got is None else got == q.answer
    if q.kind == "list":
        return _list_set(text) == q.answer if _nums(text) else None
    if not _NUMBER.fullmatch(text):     # 26,539 and 26539 are the same answer; 2,6 is not an answer
        return None
    return int(text.replace(",", "")) == q.answer


def feedback(q, text):
    """For a wrong list answer: which numbers don't belong, and how many are missing."""
    if q.kind == "list":
        got, name, fmt = _list_set(text), "number", str
    elif q.kind == "pairs":
        got, name, fmt = _pair_set(text) or frozenset(), "pair", lambda p: f"{p[0]} × {p[1]}"
    else:
        return ""
    extra = sorted(got - q.answer)
    missing = len(q.answer - got)
    parts = []
    if extra:
        parts.append(f"{', '.join(fmt(v) for v in extra)} {'does' if len(extra) == 1 else 'do'} not belong.")
    if missing:
        parts.append(f"You're missing {missing} {name}{'s' if missing != 1 else ''}.")
    return " ".join(parts)


GENERATORS = {"division": division, "perimeter": perimeter, "area": area, "radius": radius,
              "units": units, "equations": equations, "factors": _times_fallback, "remainders": remainders}
for _topic, _bank in LIBRARY.topics.items():
    if _bank.entries:
        GENERATORS[_topic] = _banked(_topic, GENERATORS.get(_topic))
        if not _bank.builtin:
            TOPIC_INFO[_topic] = (_bank.name, _bank.tip)   # PR 3 puts custom topics on the map


def topic_choices():
    """Every topic a grown-up can turn on: the built-in ones, then any custom topics from problem-banks/."""
    return [*TOPICS, *(t for t, b in LIBRARY.topics.items() if not b.builtin and b.entries)]


def enabled_topics(saved):
    """The topics a game may use, from an explorer's saved choice (None = every built-in topic).

    Unknown ids (a bank file was removed) are dropped, built-in topics come first in their usual order,
    and an empty result falls back to every built-in topic.
    """
    if not isinstance(saved, (list, tuple)):
        return list(TOPICS)
    return [t for t in topic_choices() if t in saved] or list(TOPICS)


def toggle_topic(saved, topic):
    """The explorer's topics after switching `topic` on or off, or None if that isn't allowed
    (not a choosable topic, or it would leave no topic on)."""
    if topic not in topic_choices():
        return None
    current = enabled_topics(saved)
    new = [t for t in current if t != topic] if topic in current else [t for t in topic_choices() if t in (*current, topic)]
    return new or None


def assign_topics(topics, n, rng=random):
    """A topic for each of n dig sites, as even as possible (counts differ by at most 1)."""
    order = rng.sample(list(topics), len(topics))   # shuffled, so the extra sites don't always go to the same topics
    sites = [order[i % len(order)] for i in range(n)]
    rng.shuffle(sites)
    return sites


def make_questions(topic, level, n, rng=random, topics=None):
    """n distinct questions. topic=None mixes `topics` (default: all built-in), the final temple challenge.

    A generator may return a list of linked questions (Part A, Part B); they stay together.
    """
    groups, seen = [], set()
    count = attempts = 0
    topics = list(topics or TOPICS)
    order = rng.sample(topics, len(topics))  # which topics a short final challenge gets
    while count < n:
        t = topic or order[len(groups) % len(order)]
        made = GENERATORS[t](level, rng)
        group = made if isinstance(made, list) else [made]
        attempts += 1
        q = group[0]
        key = (q.prompt, q.answer, str(q.diagram))
        if (key in seen or count + len(group) > n) and attempts < 200:
            continue
        group = group[:n - count]
        seen.add(key)
        groups.append(group)
        count += len(group)
    if topic is None:
        rng.shuffle(groups)
    return [q for g in groups for q in g]


def check_banks(rng=random.Random(0)):
    """./run.sh --check-banks: list what loaded, five samples of every template, and what was skipped."""
    for topic, bank in LIBRARY.topics.items():
        kind = "built-in topic" if bank.builtin else f"new topic '{bank.name}'"
        print(f"\n== {topic} ({kind}, mode: {bank.mode}, {len(bank.entries)} problems)")
        for entry in bank.entries:
            if entry.fixed:
                print(f"  {entry.id}: fixed problem" + (" (Expert only)" if entry.expert_only else ""))
                continue
            print(f"  {entry.id}: template" + (" (Expert only)" if entry.expert_only else ""))
            for level in (1, 1, 1, 2, 2) if not entry.expert_only else (2, 2, 2, 2, 2):
                items = entry.make(level, rng)
                print(f"    [{'Explorer' if level == 1 else 'Expert'}] " + "  //  ".join(
                    f"{it.prompt}  ->  {it.answer}" for it in items))
    if LIBRARY.errors:
        print(f"\n{len(LIBRARY.errors)} skipped:")
        for err in LIBRARY.errors:
            print(f"  {err}")
    else:
        print("\nAll problems loaded.")
    return 1 if LIBRARY.errors else 0


if __name__ == "__main__":
    import sys
    sys.exit(check_banks() if "--check-banks" in sys.argv else print("usage: questions.py --check-banks"))
