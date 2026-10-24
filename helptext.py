"""The how-to guide in the GROWN-UPS area: what is where, and how to add a topic.

The pages are plain data and layout() wraps them to a width, so the guide can be
tested without pygame (game.py measures text and draws it). Each block is
(kind, text):

    p       a paragraph
    h       a small heading
    bullet  a bullet point
    step    a numbered step; text starts with its number, "1|Copy the file"
    path    a route through the menus, shown in a box: "GROWN-UPS > TOPICS (T)"

Button names such as "TOPICS (T)" are checked against game.py by the tests, so
the guide cannot quietly drift away from the game.
"""
from dataclasses import dataclass

import banks

SIZE = 24                      # body text size
HEADING = 28
LINE = 31                      # pixels from one line to the next
INDENT = {"bullet": 30, "step": 44}
GAP = {"p": 10, "h": 4, "bullet": 6, "step": 6, "path": 14}


@dataclass(frozen=True)
class Page:
    tab: str           # short name on the tab
    title: str
    blocks: tuple


def page(tab, title, *blocks):
    return Page(tab, title, tuple(blocks))


COLORS = ", ".join(banks.COLORS)
ANSWER_TYPES = ", ".join(banks.ANSWER_TYPES)

PAGES = (
    page("Start", "Start here",
         ("p", "The grown-ups area is where you look after explorers and choose what they practice. "
               "It sits behind your PIN, so children can't open it."),
         ("path", "Who's playing?  >  GROWN-UPS (G)  >  type your PIN  >  pick an explorer"),
         ("h", "What you can do"),
         ("bullet", "See an explorer's progress: pick their card."),
         ("bullet", "Choose which topics they practice: pick their card, then TOPICS (T)."),
         ("bullet", "Lock their rank, rename them or remove them: also on their card."),
         ("bullet", "Add topics and problems of your own: pages 4 and 5."),
         ("p", "The first time, you will be asked to make a 4-digit PIN. You can open this guide again any "
               "time from the GROWN-UPS screen with HOW-TO (H).")),
    page("Explorers", "Looking after explorers",
         ("p", "Each explorer has their own saved games, progress, rank lock and topics. Make a new explorer on "
               "the Who's playing screen with the NEW card, or by pressing N."),
         ("h", "On an explorer's card"),
         ("bullet", "Progress: relics found, games won, questions answered, and how many were right on the "
                    "first try, overall and for each topic."),
         ("bullet", "RENAME (R): change their name or picture."),
         ("bullet", "The RANK button (L): keep them on Explorer rank, Expert rank, or let them choose (any rank)."),
         ("bullet", "TOPICS (T): choose their topics (next page)."),
         ("bullet", "DELETE (D): removes the explorer and all their saved games. Press it twice to be sure.")),
    page("Topics", "Choosing topics",
         ("path", "GROWN-UPS (G)  >  pick an explorer  >  TOPICS (T)"),
         ("bullet", "Click a topic, or move with the arrow keys and press SPACE, to turn it ON or OFF. "
                    "At least one topic has to stay on."),
         ("bullet", "The 7 built-in topics are ON for every new explorer. Topics you add yourself are OFF "
                    "until you turn them on here."),
         ("bullet", "BUILT-INS (A) goes back to just the 7 built-in topics."),
         ("bullet", "More topics than fit? Use the PAGE buttons, or Page Up and Page Down."),
         ("p", "Changes apply to NEW games. A game that is already started keeps its topics, so a saved game "
               "never changes under a child. Each new game spreads its 14 relics evenly across the topics "
               "that are ON, and the final challenge mixes just those.")),
    page("New topics", "Adding a new topic",
         ("p", "A topic is a plain text file in the game's problem-banks folder. The game reads every .md "
               "file there when it starts."),
         ("step", "1|Copy problem-banks/rounding.md and give the copy a new name, like fractions.md."),
         ("step", "2|Change the lines at the top: topic_id (lowercase letters, digits and _), name, color "
                  f"({COLORS}) and a one-line tip that your child sees while playing."),
         ("step", "3|Write your problems under ### headings (next page)."),
         ("step", "4|Check it: run ./run.sh --check-banks in the game folder. It shows samples of every "
                  "problem and lists any it had to skip."),
         ("step", "5|Start the game again, then turn the new topic ON in TOPICS (T)."),
         ("p", "Rather not write the file yourself? Ask Claude Code in the game folder, for example: "
               "write a problem bank for 4th grade fractions. It reads the format from banks.py.")),
    page("Problems", "Writing problems",
         ("p", "A problem is a ### heading followed by - key: value lines. There are two kinds."),
         ("bullet", "Fixed: the question and answer are written out, so it is always the same."),
         ("bullet", "Template: the numbers change every time. Give a number a range for each rank, like "
                    "n: 12-40 for Explorer and n_expert: 40-100 for Expert, then write the answer as a "
                    "formula, like answer: factors(n)."),
         ("bullet", "In the question, {n} shows a number and {n:,} shows it with commas, like 12,345."),
         ("bullet", f"Answer types: {ANSWER_TYPES}. A second part (Part A, Part B) uses question_b and "
                    "answer_b."),
         ("p", "A file ending in .draft.md is ignored, so you can work on it safely. Rename it to .md when it "
               "is ready. The full format is at the top of banks.py, and problem-banks/factors-templates.md "
               "has working examples.")),
    page("Good to know", "Good to know",
         ("bullet", "A problem that can't be used is skipped, and a note at the bottom of the GROWN-UPS screen "
                    "says so. Everything else still works."),
         ("bullet", "Forgot the PIN? Delete settings.json in the game folder. Explorers and their games "
                    "are kept."),
         ("bullet", "S turns the animal sounds on or off, and F11 switches full screen."),
         ("bullet", "Each explorer's games and progress are one file in the profiles folder."),
         ("bullet", "If you delete a topic's file, explorers simply stop getting that topic."),
         ("p", "Back to the start of this guide any time with the tabs along the top.")),
)


@dataclass(frozen=True)
class Line:
    kind: str
    text: str
    size: int
    indent: int
    y: int
    first: bool          # first line of its block: bullets and steps draw their marker here
    marker: str = ""


def wrap(text, size, width, measure):
    """Greedy word wrap; a word wider than the line is broken up rather than looping."""
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if measure(trial, size) <= width:
            current = trial
            continue
        if current:
            lines.append(current)
        while measure(word, size) > width and len(word) > 1:
            cut = len(word)
            while cut > 1 and measure(word[:cut], size) > width:
                cut -= 1
            lines.append(word[:cut])
            word = word[cut:]
        current = word
    return lines + ([current] if current else [])


def layout(pg, measure, width):
    """([Line], total height in pixels) for a page wrapped to `width` pixels."""
    out, y = [], 0
    for kind, text in pg.blocks:
        size = HEADING if kind == "h" else SIZE
        marker = ""
        if kind == "step":
            marker, text = text.split("|", 1)
        elif kind == "bullet":
            marker = "•"
        indent = INDENT.get(kind, 0)
        pad = 16 if kind == "path" else 0
        for i, line in enumerate(wrap(text, size, width - indent - 2 * pad, measure)):
            out.append(Line(kind, line, size, indent + pad, y, i == 0, marker))
            y += LINE + (4 if kind == "path" else 0)
        y += GAP[kind] + (6 if kind == "path" else 0)
    return out, y
