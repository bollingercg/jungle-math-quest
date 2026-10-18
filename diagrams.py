"""Draw question diagrams on the low-res canvas.

draw() paints pixel shapes onto the 320x180 surface and returns text labels
(in hi-res screen coordinates) to be drawn after the canvas is scaled up.
"""
import math

import pygame

from art import C, PAL

SCALE = 4
CX, CY = 80, 70          # center of the diagram area (low-res)
AREA = pygame.Rect(10, 26, 140, 88)

INK = C["ink"]
RED = (230, 20, 70)
BLUE = (20, 90, 230)
MOSAIC = [(40, 160, 255), (70, 240, 255), (255, 85, 205), (255, 222, 0), (40, 235, 140), (255, 150, 30)]


def _label(text, x, y, anchor, color=INK, size=38):
    return {"text": text, "pos": (int(x * SCALE), int(y * SCALE)), "anchor": anchor,
            "color": color, "size": size}


def _fmt(v, unit):
    return "?" if v == "?" else f"{v} {unit}".strip()


def _col(v):
    return RED if v == "?" else INK


def draw(low, d, reveal, t):
    kind = d.get("kind")
    fn = {"rect": _rect, "tri": _tri, "poly": _poly, "circle": _circle,
          "circles": _circles, "circle_square": _circle_square,
          "groups": _groups, "tablet": _tablet, "units": _units, "tape": _tape}.get(kind)
    return fn(low, d, reveal, t) if fn else []


# ------------------------------------------------------------- rectangles
def _rect(low, d, reveal, t):
    w, h, unit = d["w"], d["h"], d.get("unit", "")
    cell = max(2, min(112 // w, 60 // h, 22))
    pw, ph = w * cell, h * cell
    x0, y0 = CX - pw // 2, CY - ph // 2 - 2
    r = pygame.Rect(x0, y0, pw, ph)

    if d.get("style") == "tiles":
        if d.get("grid", True):
            for j in range(h):
                for i in range(w):
                    pygame.draw.rect(low, MOSAIC[(i + 2 * j) % len(MOSAIC)],
                                     (x0 + i * cell, y0 + j * cell, cell, cell))
            for i in range(w + 1):
                pygame.draw.line(low, INK, (x0 + i * cell, y0), (x0 + i * cell, y0 + ph))
            for j in range(h + 1):
                pygame.draw.line(low, INK, (x0, y0 + j * cell), (x0 + pw, y0 + j * cell))
        else:
            pygame.draw.rect(low, (120, 230, 255), r)
            for i in range(0, pw, 6):  # diagonal tile shine
                pygame.draw.line(low, (180, 245, 255), (x0 + i, y0 + 1), (x0 + i, y0 + 2))
        pygame.draw.rect(low, INK, r.inflate(2, 2), 1)
    elif d.get("style") == "frame":  # a painting in a wooden frame
        pygame.draw.rect(low, (150, 220, 255), r)
        low.set_clip(r)
        pygame.draw.ellipse(low, C["grass"], (x0 - pw // 4, y0 + ph * 2 // 3, pw * 3 // 4, ph))
        pygame.draw.ellipse(low, C["grass_d"], (x0 + pw // 3, y0 + ph * 3 // 4, pw, ph))
        pygame.draw.circle(low, (255, 222, 0), (x0 + pw - 6, y0 + 6), 3)
        low.set_clip(None)
        pygame.draw.rect(low, C["dirt"], r.inflate(4, 4), 3)
        pygame.draw.rect(low, (255, 200, 0), r.inflate(-1, -1), 1)
        pygame.draw.rect(low, INK, r.inflate(6, 6), 1)
    else:  # stone wall around grass
        pygame.draw.rect(low, C["grass"], r)
        pygame.draw.rect(low, C["stone_d"], r, 3)
        pygame.draw.rect(low, C["stone_l"], r.inflate(-2, -2), 1)
        pygame.draw.rect(low, INK, r.inflate(2, 2), 1)
        if reveal:  # dashed golden walking path around the outside
            path = r.inflate(6, 6)
            per = 2 * (path.w + path.h)
            for k in range(0, per, 4):
                p = (k + int(t * 20)) % per
                if p < path.w:
                    pt = (path.x + p, path.y)
                elif p < path.w + path.h:
                    pt = (path.right - 1, path.y + p - path.w)
                elif p < 2 * path.w + path.h:
                    pt = (path.right - 1 - (p - path.w - path.h), path.bottom - 1)
                else:
                    pt = (path.x, path.bottom - 1 - (p - 2 * path.w - path.h))
                pygame.draw.rect(low, (255, 200, 0), (*pt, 2, 2))

    labels = []
    L = d.get("labels", {})
    if "top" in L:
        labels.append(_label(_fmt(L["top"], unit), CX, y0 - 4, "midbottom", _col(L["top"])))
    if "bottom" in L:
        labels.append(_label(_fmt(L["bottom"], unit), CX, y0 + ph + 4, "midtop", _col(L["bottom"])))
    if "left" in L:
        labels.append(_label(_fmt(L["left"], unit), x0 - 4, y0 + ph / 2, "midright", _col(L["left"])))
    if "right" in L:
        labels.append(_label(_fmt(L["right"], unit), x0 + pw + 4, y0 + ph / 2, "midleft", _col(L["right"])))
    if d.get("center"):
        labels.append(_label(d["center"], CX, y0 + ph / 2, "center", INK, 36))
    if d.get("note"):
        labels.append(_label(d["note"], CX, AREA.bottom, "midbottom", BLUE, 30))
    return labels


# --------------------------------------------------------------- polygons
def _tri(low, d, reveal, t):
    a, b, c = d["sides"]
    unit = d.get("unit", "")
    A, B, P = (CX - 46, CY + 26), (CX + 46, CY + 26), (CX - 12, CY - 30)
    pygame.draw.polygon(low, C["path"], (A, B, P))
    pygame.draw.polygon(low, C["path_d"], (A, B, P), 3)
    pygame.draw.polygon(low, INK, (A, B, P), 1)
    for i in range(0, 92, 8):  # footprints along the bottom trail
        low.set_at((A[0] + i + 2, A[1] - 4), C["dirt_d"])
    return [
        _label(_fmt(a, unit), CX, A[1] + 4, "midtop"),
        _label(_fmt(b, unit), (B[0] + P[0]) / 2 + 5, (B[1] + P[1]) / 2, "midleft"),
        _label(_fmt(c, unit), (A[0] + P[0]) / 2 - 5, (A[1] + P[1]) / 2, "midright"),
    ]


def _poly(low, d, reveal, t):
    n, R = d["n"], 34
    off = math.pi / 2 + math.pi / n
    pts = [(CX + R * math.cos(off + 2 * math.pi * k / n), CY + R * math.sin(off + 2 * math.pi * k / n))
           for k in range(n)]
    pygame.draw.polygon(low, (185, 95, 255), pts)
    inner = [(CX + (x - CX) * 0.6, CY + (y - CY) * 0.6) for x, y in pts]
    pygame.draw.polygon(low, (220, 160, 255), inner)
    pygame.draw.polygon(low, INK, pts, 1)
    bottom_y = max(y for _, y in pts)
    return [
        _label(_fmt(d["side"], d.get("unit", "")), CX, bottom_y + 3, "midtop"),
        _label(f"{n} equal sides", CX, AREA.y, "midtop", BLUE, 30),
    ]


# ---------------------------------------------------------------- circles
def _medallion(low, cx, cy, R):
    pygame.draw.circle(low, INK, (cx, cy), R + 1)
    pygame.draw.circle(low, (255, 150, 30), (cx, cy), R)
    pygame.draw.circle(low, (255, 238, 150), (cx, cy), R - 4)


def _circle(low, d, reveal, t):
    R, cx, cy = 36, CX, CY - 1
    _medallion(low, cx, cy, R)
    unit = d.get("unit", "")
    pygame.draw.line(low, BLUE, (cx - R + 3, cy), (cx + R - 3, cy), 2)
    pygame.draw.line(low, RED, (cx, cy), (cx, cy - R + 3), 2)
    pygame.draw.rect(low, INK, (cx - 1, cy - 1, 3, 3))
    rv, dv = d["radius"], d["diameter"]
    lx = AREA.x + 1
    pygame.draw.rect(low, RED, (lx, AREA.y + 3, 6, 2))
    pygame.draw.rect(low, BLUE, (lx, AREA.y + 12, 6, 2))
    return [
        _label(_fmt(rv, unit), cx + 3, cy - R / 2, "midleft", RED, 40),
        _label(_fmt(dv, unit), cx, cy + 4, "midtop", BLUE, 40),
        _label("radius", lx + 8, AREA.y + 4, "midleft", RED, 32),
        _label("diameter", lx + 8, AREA.y + 13, "midleft", BLUE, 32),
        _label("center", cx - 3, cy - 3, "bottomright", INK, 26),
    ]


def _wheel(low, cx, cy, R):
    pygame.draw.circle(low, INK, (cx, cy), R + 1)
    pygame.draw.circle(low, C["stone_d"], (cx, cy), R)
    pygame.draw.circle(low, C["stone"], (cx, cy), R - 2)
    for k in range(6):
        a = k * math.pi / 3
        pygame.draw.line(low, C["stone_d"], (cx, cy), (cx + (R - 3) * math.cos(a), cy + (R - 3) * math.sin(a)))


def _circles(low, d, reveal, t):
    n, unit = d["n"], d.get("unit", "")
    rr = min(18, 62 // n)
    x0 = CX - n * rr
    cy = CY - 2
    for i in range(n):
        _wheel(low, x0 + rr + 2 * rr * i, cy, rr)
    c0 = x0 + rr
    pygame.draw.line(low, RED, (c0, cy), (c0, cy - rr + 2), 2)
    pygame.draw.rect(low, INK, (c0 - 1, cy - 1, 3, 3))
    by = cy + rr + 5
    pygame.draw.line(low, BLUE, (x0, by), (x0 + 2 * rr * n, by))
    pygame.draw.line(low, BLUE, (x0, by - 2), (x0, by + 2))
    pygame.draw.line(low, BLUE, (x0 + 2 * rr * n, by - 2), (x0 + 2 * rr * n, by + 2))
    return [
        _label(f"radius = {_fmt(d['radius'], unit)}", c0, cy - rr - 3, "midbottom", RED, 40),
        _label("whole row = ?", CX, by + 2, "midtop", BLUE, 40),
    ]


def _circle_square(low, d, reveal, t):
    R = 34
    sq = pygame.Rect(CX - R, CY - R - 3, 2 * R, 2 * R)
    pygame.draw.rect(low, C["dirt"], sq.inflate(4, 4))
    pygame.draw.rect(low, INK, sq.inflate(4, 4), 1)
    _medallion(low, CX, sq.centery, R - 1)
    pygame.draw.line(low, RED, sq.center, (sq.right - 3, sq.centery), 2)
    pygame.draw.rect(low, INK, (CX - 1, sq.centery - 1, 3, 3))
    return [
        _label(f"side = {_fmt(d['side'], d.get('unit', ''))}", CX, sq.bottom + 4, "midtop", INK, 40),
        _label("radius = ?", sq.right + 4, sq.centery - 8, "bottomleft", RED, 36),
    ]


# --------------------------------------------------------------- division
def _coin(low, x, y):
    pygame.draw.rect(low, (235, 150, 0), (x, y, 4, 4))
    low.set_at((x, y), (255, 222, 0))
    low.set_at((x + 1, y), (255, 255, 200))


def _basket(low, x, y):
    pygame.draw.rect(low, PAL["n"], (x, y, 29, 19))
    pygame.draw.rect(low, PAL["N"], (x + 1, y + 1, 27, 17))
    for k in range(4, 19, 5):
        pygame.draw.line(low, PAL["t"], (x + 1, y + k), (x + 27, y + k))
    pygame.draw.rect(low, PAL["n"], (x - 1, y - 1, 31, 2))


def _groups(low, d, reveal, t):
    a, b, q, r = d["total"], d["groups"], d["each"], d["rem"]
    pile = r if reveal else a
    # pile on top, rows of 10 (easy to count by tens)
    rows = (pile + 9) // 10
    px0 = CX - 25
    for k in range(pile):
        _coin(low, px0 + (k % 10) * 5, AREA.y + 1 + (k // 10) * 5)
    # baskets
    per_row = b if b <= 4 else (b + 1) // 2
    bw, gap = 29, 5
    top = AREA.y + 4 + max(rows, 1) * 5
    labels = []
    for i in range(b):
        row, col = divmod(i, per_row)
        count = per_row if row == 0 else b - per_row
        x = CX - (count * bw + (count - 1) * gap) // 2 + col * (bw + gap)
        y = top + row * 22
        _basket(low, x, y)
        if reveal:
            for k in range(q):
                _coin(low, x + 2 + (k % 5) * 5, y + 2 + (k // 5) * 5)
    if reveal:
        labels.append(_label(f"{q} in each" + (f",  {r} left over" if r else "!"),
                             CX, AREA.bottom + 1, "midbottom", BLUE, 30))
    else:
        labels.append(_label(f"{a} total  ->  {b} groups", CX, AREA.bottom + 1, "midbottom", BLUE, 30))
    return labels


def _tablet(low, d, reveal, t):
    r = pygame.Rect(CX - 62, CY - 24, 124, 46)
    pygame.draw.rect(low, INK, r.inflate(2, 2))
    pygame.draw.rect(low, C["stone_d"], r)
    pygame.draw.rect(low, C["stone"], r.inflate(-4, -4))
    for x in range(r.x + 4, r.right - 4, 6):  # carved border dots
        low.set_at((x, r.y + 4), C["stone_d"])
        low.set_at((x, r.bottom - 5), C["stone_d"])
    for x in (r.x + 2, r.right - 4):
        pygame.draw.rect(low, (40, 235, 140), (x, r.y + 2, 2, 6))  # moss
    return [_label(d["text"], CX, CY - 1, "center", INK, 60)]


def _units(low, d, reveal, t):
    """A picture of the conversion fact (a yardstick for inches/feet/yards, a
    clock, a weight, a jug...) over a tablet with the equation."""
    fact = d.get("fact", "")
    if not fact or any(w in fact for w in ("inch", "feet", "yard")):
        labels = _yardstick(low)
    else:
        labels = [_label(fact, CX, AREA.y + 12, "midbottom", BLUE, 32)]
        icon = next((fn for words, fn in _ICONS if any(w in fact for w in words)), None)
        if icon:
            labels += icon(low, CX, AREA.y + 28) or []
    # equation tablet underneath
    r = pygame.Rect(CX - 56, AREA.y + 46, 112, 44)
    pygame.draw.rect(low, INK, r.inflate(2, 2))
    pygame.draw.rect(low, C["stone_d"], r)
    pygame.draw.rect(low, C["stone"], r.inflate(-4, -4))
    if d.get("text"):
        labels.append(_label(d["text"], CX, r.centery, "center", INK, 36))
    return labels


def _yardstick(low):
    """A yardstick made of 3 one-foot rulers, each with 12 inch ticks."""
    x0, y0, ppi = CX - 54, AREA.y + 14, 3       # 3 low-res pixels per inch
    labels = [_label("1 yard  =  3 feet  =  36 inches", CX, y0 - 2, "midbottom", BLUE, 30)]
    for foot in range(3):
        fx = x0 + foot * 12 * ppi
        pygame.draw.rect(low, ((255, 222, 0), (255, 150, 30), (255, 222, 0))[foot], (fx, y0, 12 * ppi, 12))
        for inch in range(1, 12):
            tick = 6 if inch == 6 else 3
            pygame.draw.line(low, INK, (fx + inch * ppi, y0), (fx + inch * ppi, y0 + tick))
        labels.append(_label("1 ft = 12 in", fx + 6 * ppi, y0 + 13, "midtop", INK, 26))
    pygame.draw.rect(low, INK, (x0 - 1, y0 - 1, 36 * ppi + 2, 14), 1)
    for foot in range(1, 3):
        pygame.draw.line(low, INK, (x0 + foot * 36, y0), (x0 + foot * 36, y0 + 11), 2)
    return labels


def _clock(low, cx, cy):
    pygame.draw.circle(low, INK, (cx, cy), 13)
    pygame.draw.circle(low, (255, 250, 230), (cx, cy), 11)
    for k in range(12):
        a = k * math.pi / 6
        low.set_at((int(cx + 9 * math.cos(a)), int(cy + 9 * math.sin(a))), INK)
    pygame.draw.line(low, INK, (cx, cy), (cx, cy - 8))
    pygame.draw.line(low, RED, (cx, cy), (cx + 5, cy + 2))


def _weight(low, cx, cy):
    for dx, w, big in ((-26, 22, True), (12, 12, False), (26, 12, False)):
        h = 18 if big else 10
        x, y = cx + dx - w // 2, cy + 11 - h
        pygame.draw.polygon(low, INK, [(x + 2, y - 1), (x + w - 3, y - 1), (x + w, y + h), (x - 1, y + h)])
        pygame.draw.polygon(low, (150, 150, 175), [(x + 3, y), (x + w - 4, y), (x + w - 1, y + h - 1),
                                                   (x, y + h - 1)])
        pygame.draw.circle(low, INK, (x + w // 2, y - 3), 3, 1)


def _jug(low, cx, cy):
    pygame.draw.rect(low, INK, (cx - 40, cy - 12, 22, 25))
    pygame.draw.rect(low, (120, 200, 255), (cx - 39, cy - 6, 20, 18))
    pygame.draw.rect(low, (230, 240, 255), (cx - 39, cy - 11, 20, 5))
    pygame.draw.rect(low, INK, (cx - 18, cy - 8, 4, 10), 1)  # handle
    for k in range(4):  # 4 quart cartons
        x = cx - 4 + k * 12
        pygame.draw.rect(low, INK, (x, cy - 4, 10, 17))
        pygame.draw.rect(low, (255, 255, 255), (x + 1, cy - 3, 8, 15))
        pygame.draw.rect(low, (60, 150, 255), (x + 1, cy + 3, 8, 4))


def _meterstick(low, cx, cy):
    x0, w = cx - 50, 100
    pygame.draw.rect(low, INK, (x0 - 1, cy - 5, w + 2, 12))
    for k in range(10):
        pygame.draw.rect(low, ((255, 222, 0), (255, 150, 30))[k % 2], (x0 + k * 10, cy - 4, 10, 10))
        pygame.draw.line(low, INK, (x0 + k * 10 + 5, cy - 4), (x0 + k * 10 + 5, cy - 2))
    return [_label("100 cm", cx, cy + 7, "midtop", INK, 26)]


_ICONS = [(("hour", "minute"), _clock), (("pound", "ounce", "gram"), _weight),
          (("gallon", "quart"), _jug), (("meter",), _meterstick)]


# ------------------------------------------------------------ tape models
def _is_unknown(v):
    return isinstance(v, str) and v.isalpha() or v == "?"


def _tape(low, d, reveal, t):
    """Tape diagram: rows of bars split into parts, with an optional total bracket above.

    A row with merge=True hides its equal parts until the hint is shown.
    """
    rows = d["rows"]
    named = any(r.get("name") for r in rows)
    bx0 = 50 if named else 18
    span = AREA.right - 4 - bx0
    scale = span / max(sum(v for _, v in r["parts"]) for r in rows)
    block = 32
    y = AREA.y + 10 + (AREA.h - block * len(rows)) // 2
    fills = [(255, 238, 150), (150, 220, 255)]
    labels = []
    for ri, row in enumerate(rows):
        parts = row["parts"]
        if row.get("merge") and not reveal:
            parts = [("", sum(v for _, v in parts))]
        x = bx0
        bar_h = 12
        for k, (lab, v) in enumerate(parts):
            w = max(4, round(v * scale))
            if k == len(parts) - 1:  # snap last part so equal totals line up
                w = max(4, round(bx0 + sum(v for _, v in parts) * scale) - x)
            fill = (255, 170, 205) if _is_unknown(lab) else fills[ri % 2]
            pygame.draw.rect(low, fill, (x, y, w, bar_h))
            pygame.draw.rect(low, INK, (x, y, w + 1, bar_h + 1), 1)
            if lab != "":
                if w >= 7:
                    labels.append(_label(str(lab), x + w / 2 + 0.5, y + bar_h / 2 + 0.5, "center",
                                         _col("?" if _is_unknown(lab) else 0), 30))
                elif k == len(parts) - 1:
                    labels.append(_label(str(lab), x + w + 3, y + bar_h / 2 + 0.5, "midleft",
                                         _col("?" if _is_unknown(lab) else 0), 30))
            x += w
        if row.get("name"):
            labels.append(_label(row["name"], bx0 - 3, y + bar_h / 2 + 0.5, "midright", INK, 28))
        total = row.get("total")
        if total is not None:
            by = y - 3
            pygame.draw.line(low, BLUE, (bx0, by), (x, by))
            pygame.draw.line(low, BLUE, (bx0, by), (bx0, by + 2))
            pygame.draw.line(low, BLUE, (x, by), (x, by + 2))
            labels.append(_label(str(total), (bx0 + x) / 2, by - 1, "midbottom",
                                 RED if _is_unknown(total) else BLUE, 32))
        y += block
    return labels
