"""Question generators for Jungle Relic Quest.

Every question has a whole-number answer so it can be typed on the keypad.
Level 1 = Explorer (easier), level 2 = Expert (harder).
"""
import random
from dataclasses import dataclass, field


@dataclass
class Question:
    topic: str
    prompt: str
    answer: int
    unit: str = ""
    hint: str = ""
    explain: str = ""
    diagram: dict = field(default_factory=dict)


TOPICS = ("division", "perimeter", "area", "radius", "units", "equations")

TOPIC_INFO = {
    "division": ("Division", "Division splits things into EQUAL groups. Think: what times the divisor makes the total?"),
    "perimeter": ("Perimeter", "Perimeter is the distance all the way AROUND a shape. Add up every side!"),
    "area": ("Area", "Area is how many squares cover the INSIDE of a shape. Length x width!"),
    "radius": ("Radius & Diameter", "Radius: center to edge. Diameter: all the way across. Diameter = 2 x radius!"),
    "units": ("Inches, Feet & Yards", "12 inches = 1 foot.  3 feet = 1 yard.  36 inches = 1 yard. Big unit to small: MULTIPLY. Small to big: DIVIDE!"),
    "equations": ("Times As Many & Equations", "'Times as many' means MULTIPLY. 'More than' means ADD. A letter like x stands for the unknown number!"),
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
def division(level, rng=random):
    if level == 1:
        kind = rng.choice(["fact", "share", "share", "missing", "fact"])
        b, q = rng.randint(2, 9), rng.randint(2, 10)
    else:
        kind = rng.choice(["fact", "share", "big", "big", "left_over", "each_rem", "missing"])
        b, q = rng.randint(3, 12), rng.randint(3, 12)
    a = b * q
    item, group = rng.choice(ITEMS), rng.choice(GROUPS)

    if kind == "big":
        b = rng.randint(2, 9)
        q = rng.choice([n for n in range(11, 30) if n % 10])
        a = b * q
        tens = (q // 10) * 10
        return Question(
            "division",
            f"{a} explorers need to cross the river. Each raft carries {b} explorers. "
            f"How many rafts do they need?",
            q,
            hint=f"Break {a} apart! {a} = {tens * b} + {a - tens * b}. "
                 f"{tens * b} ÷ {b} = {tens} and {a - tens * b} ÷ {b} = {q - tens}. Now add them!",
            explain=f"{a} ÷ {b} = {q}, because {b} × {q} = {a}.",
            diagram={"kind": "tablet", "text": f"{a} ÷ {b} = ?"},
        )

    if kind in ("left_over", "each_rem"):
        b, q = rng.randint(3, 8), rng.randint(2, 9)
        r = rng.randint(1, b - 1)
        a = b * q + r
        diagram = {"kind": "groups", "total": a, "groups": b, "each": q, "rem": r}
        if a > 60:
            diagram = {"kind": "tablet", "text": f"{a} ÷ {b} = ? R ?"}
        common = (f"Find the biggest number of {b}s that fit in {a}: "
                  f"{b} × {q} = {b * q}.")
        if kind == "left_over":
            return Question(
                "division",
                f"You found {a} {item}. You split them equally into {b} {group}. "
                f"How many are LEFT OVER?",
                r,
                hint=common + f" Then {a} - {b * q} = ?",
                explain=f"{a} ÷ {b} = {q} R {r}. That means {r} left over!",
                diagram=diagram,
            )
        return Question(
            "division",
            f"You found {a} {item}. You split them equally into {b} {group}. "
            f"How many go in EACH one? (Some are left over!)",
            q,
            hint=common + f" Each gets {b} × ? ...",
            explain=f"{a} ÷ {b} = {q} R {r}. Each gets {q}, with {r} left over.",
            diagram=diagram,
        )

    small = a <= 60 and b <= 8 and q <= 12
    groups = {"kind": "groups", "total": a, "groups": b, "each": q, "rem": 0}
    explain = f"{a} ÷ {b} = {q}, because {b} × {q} = {a}."

    if kind == "fact":
        return Question(
            "division",
            "Crack the secret code carved on the stone tablet!",
            q,
            hint=f"Think of a times fact: {b} × ? = {a}",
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


# ------------------------------------------------- inches, feet & yards
UNIT_FACTS = {("ft", "in"): 12, ("yd", "ft"): 3, ("yd", "in"): 36}
UNIT_NAMES = {"in": "inches", "ft": "feet", "yd": "yards"}
UNIT_THINGS = ["rope", "vine", "snake", "bridge plank", "tunnel", "fallen log", "dinosaur bone"]


def units(level, rng=random):
    kinds = ["big2small", "big2small", "small2big", "small2big"]
    if level == 2:
        kinds += ["mixed", "mixed", "yd_in"]
    kind = rng.choice(kinds)
    thing = rng.choice(UNIT_THINGS)
    top = 10 if level == 1 else 20

    if kind == "mixed":
        big, small = rng.choice([("ft", "in"), ("yd", "ft")])
        f = UNIT_FACTS[(big, small)]
        n, extra = rng.randint(2, 9), rng.randint(1, f - 1)
        total = n * f + extra
        return Question(
            "units",
            f"The {thing} is {n} {UNIT_NAMES[big]} {extra} {UNIT_NAMES[small]} long. "
            f"How many {UNIT_NAMES[small].upper()} is that in all?",
            total, small,
            f"First change {n} {UNIT_NAMES[big]} to {UNIT_NAMES[small]}: {n} × {f} = {n * f}. "
            f"Then add the extra {extra}.",
            f"{n} × {f} = {n * f}, and {n * f} + {extra} = {total} {UNIT_NAMES[small]}",
            {"kind": "units", "text": f"{n} {big} {extra} {small} = ? {small}"},
        )

    if kind == "yd_in":
        big, small = "yd", "in"
    else:
        big, small = rng.choice([("ft", "in"), ("yd", "ft")] + ([("yd", "in")] if level == 2 else []))
    f = UNIT_FACTS[(big, small)]
    n = rng.randint(2, top if f != 36 else 10)

    if kind == "small2big":
        return Question(
            "units",
            f"The {thing} is {n * f} {UNIT_NAMES[small]} long. "
            f"How many {UNIT_NAMES[big].upper()} is that?",
            n, big,
            f"Small unit to BIG unit: DIVIDE. There are {f} {UNIT_NAMES[small]} in 1 "
            f"{UNIT_NAMES[big][:-1] if big == 'yd' else 'foot'}. {n * f} ÷ {f} = ?",
            f"{n * f} ÷ {f} = {n} {UNIT_NAMES[big]}",
            {"kind": "units", "text": f"{n * f} {small} = ? {big}"},
        )
    return Question(
        "units",
        f"The {thing} is {n} {UNIT_NAMES[big]} long. "
        f"How many {UNIT_NAMES[small].upper()} is that?",
        n * f, small,
        f"BIG unit to small unit: MULTIPLY. Each "
        f"{'yard' if big == 'yd' else 'foot'} is {f} {UNIT_NAMES[small]}. {n} × {f} = ?",
        f"{n} × {f} = {n * f} {UNIT_NAMES[small]}",
        {"kind": "units", "text": f"{n} {big} = ? {small}"},
    )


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


GENERATORS = {"division": division, "perimeter": perimeter, "area": area, "radius": radius,
              "units": units, "equations": equations}


def make_questions(topic, level, n, rng=random):
    """n distinct questions. topic=None mixes all topics (the final temple challenge).

    A generator may return a list of linked questions (Part A, Part B); they stay together.
    """
    groups, seen = [], set()
    count = attempts = 0
    while count < n:
        t = topic or TOPICS[len(groups) % len(TOPICS)]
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
