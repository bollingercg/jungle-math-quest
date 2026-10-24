"""The grown-ups how-to guide: its pages, whether it fits the screen, and whether it points at real things."""
import os
import re
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import helptext

ROOT = Path(__file__).resolve().parent.parent


def squash(text):
    return re.sub(r"\s+", " ", text)


def all_text():
    return " ".join(squash(b[-1]) for page in helptext.PAGES for b in page.blocks)


def test_the_guide_has_unique_short_tabs_and_titles():
    tabs = [p.tab for p in helptext.PAGES]
    assert len(helptext.PAGES) == 6 and len(set(tabs)) == 6 and all(len(t) <= 12 for t in tabs)
    assert all(p.title and p.blocks for p in helptext.PAGES)
    assert {b[0] for p in helptext.PAGES for b in p.blocks} <= {"p", "bullet", "step", "path", "h"}


def test_it_covers_the_things_a_grown_up_needs_to_find():
    text = all_text()
    for needed in ("TOPICS (T)", "RENAME (R)", "RANK button (L)", "DELETE (D)", "BUILT-INS (A)", "PIN", "problem-banks",
                   "--check-banks", "settings.json", ".draft.md", "Claude Code", "NEW games", "template"):
        assert needed in text, needed


def test_every_button_it_names_exists_in_the_game():
    game_source = squash((ROOT / "game.py").read_text())
    for label in set(re.findall(r"\b[A-Z][A-Z-]+ \([A-Z]\)", all_text())):
        assert f'"{label}' in game_source or f"{label}" in game_source, label


def test_every_file_it_names_exists():
    text = all_text()
    for name in ("rounding.md", "banks.py", "factors-templates.md"):
        assert name in text
    for path in ("problem-banks/rounding.md", "banks.py", "problem-banks/factors-templates.md", "run.sh"):
        assert (ROOT / path).exists(), path
    assert "--check-banks" in (ROOT / "run.sh").read_text()


def test_it_lists_the_real_colors_and_answer_types():
    import banks
    text = all_text()
    assert all(color in text for color in banks.COLORS)
    assert all(kind in text for kind in banks.ANSWER_TYPES)


def test_layout_wraps_to_the_width_and_reports_its_height():
    measure = lambda text, size: len(text) * size // 2
    page = helptext.Page("t", "T", [("p", "word " * 60), ("bullet", "x " * 40)])
    lines, height = helptext.layout(page, measure, 600)
    assert height > 0 and len(lines) > 4
    assert all(measure(l.text, l.size) <= 600 - l.indent for l in lines)
    assert [l.kind for l in lines][0] == "p" and "bullet" in {l.kind for l in lines}


def test_a_long_unbroken_word_does_not_loop_forever():
    lines, _ = helptext.layout(helptext.Page("t", "T", [("p", "x" * 500)]), lambda t, s: len(t) * 10, 300)
    assert lines and all(l.text for l in lines)


def test_every_page_fits_the_screen():
    import game
    import pygame
    pygame.font.init()
    measure = lambda text, size: game.render(text, size, game.WHITE).get_width()
    for page in helptext.PAGES:
        _, height = helptext.layout(page, measure, game.HELP_WIDTH)
        assert height <= game.HELP_HEIGHT, (page.title, height)
