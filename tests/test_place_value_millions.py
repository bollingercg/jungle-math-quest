"""The place-value bank's answers, worked out again from the question text with separate code."""
import random
import re

import pytest

import questions
from test_banks import number_from_words

PLACES = {"ones": 0, "tens": 1, "hundreds": 2, "thousands": 3, "ten thousands": 4, "hundred thousands": 5,
          "millions": 6}
ROUND_TO = {"thousand": 3, "ten thousand": 4, "hundred thousand": 5, "million": 6}
N = r"([\d,]+)"
NUM = lambda s: int(s.replace(",", ""))


def entries():
    return {e.id: e for e in questions.LIBRARY.topics["place_value_millions"].entries}


def samples(pid, level, count=120):
    e = entries()[pid]
    for seed in range(count):
        yield from e.make(level, random.Random(seed))


def digit_at(n, place):
    return int(str(n)[::-1][place]) if place < len(str(n)) else 0


def round_half_up(n, place):
    unit = 10 ** place
    return (n // unit + (1 if n % unit >= unit // 2 else 0)) * unit


@pytest.mark.parametrize("level", [1, 2])
def test_value_and_digit_in_a_place(level):
    for it in samples("pvm-t01", level):
        n, place = re.fullmatch(rf"In {N}, what is the value of the digit in the (.+) place\?", it.prompt).groups()
        p = PLACES[place]
        assert digit_at(NUM(n), p) != 0 and int(it.answer) == digit_at(NUM(n), p) * 10 ** p, it.prompt
    for it in samples("pvm-t02", level):
        n, place = re.fullmatch(rf"In {N}, which digit is in the (.+) place\?", it.prompt).groups()
        assert int(it.answer) == digit_at(NUM(n), PLACES[place]), it.prompt


@pytest.mark.parametrize("level", [1, 2])
def test_two_part_digit_then_value(level):
    e = entries()["pvm-t03"]
    for seed in range(120):
        a, b = e.make(level, random.Random(seed))
        n, place = re.fullmatch(rf"Part A: In {N}, which digit is in the (.+) place\?", a.prompt).groups()
        p = PLACES[place]
        digit = digit_at(NUM(n), p)
        assert int(a.answer) == digit and digit != 0
        assert f"value of the {digit} in the {place} place of {n}" in b.prompt
        assert int(b.answer) == digit * 10 ** p


@pytest.mark.parametrize("level", [1, 2])
def test_ten_times_as_much(level):
    for it in samples("pvm-t04", level):
        big, small = (NUM(x) for x in re.fullmatch(rf"{N} is how many times as much as {N}\?", it.prompt).groups())
        assert big % small == 0 and int(it.answer) == big // small, it.prompt
        assert str(big).rstrip("0") == str(small).rstrip("0")          # the same digit, just moved over
        assert int(it.answer) in (10, 100, 1000)


@pytest.mark.parametrize("level", [1, 2])
def test_comparing(level):
    for it in samples("pvm-t05", level):
        a, b = (NUM(x) for x in re.fullmatch(rf"Which number is greater, {N} or {N}\?", it.prompt).groups())
        assert a != b and int(it.answer) == (a if a > b else b)
    seen = set()
    for it in samples("pvm-t06", level, 200):
        a, b = (NUM(x) for x in re.fullmatch(rf"Is {N} greater than {N}\?", it.prompt).groups())
        assert it.answer == ("yes" if a > b else "no")
        seen.add(it.answer)
    assert seen == {"yes", "no"}


@pytest.mark.parametrize("level", [1, 2])
def test_more_and_less(level):
    for it in samples("pvm-t07", level):
        step, n = (NUM(x) for x in re.fullmatch(rf"What is {N} more than {N}\?", it.prompt).groups())
        assert step in {10 ** p for p in range(2, 7)} and int(it.answer) == n + step
    for it in samples("pvm-t08", level):
        step, n = (NUM(x) for x in re.fullmatch(rf"What is {N} less than {N}\?", it.prompt).groups())
        assert int(it.answer) == n - step and n > step


@pytest.mark.parametrize("level", [1, 2])
def test_rounding(level):
    for it in samples("pvm-t09", level, 300):
        n, to = re.fullmatch(rf"Round {N} to the nearest (.+)\.", it.prompt).groups()
        assert int(it.answer) == round_half_up(NUM(n), ROUND_TO[to]), it.prompt


@pytest.mark.parametrize("level", [1, 2])
def test_number_names_expanded_form_and_missing_part(level):
    for it in samples("pvm-t10", level):
        name = re.fullmatch(r"Write (.+) as a number\.", it.prompt).group(1)
        assert int(it.answer) == number_from_words(name), it.prompt
    for it in samples("pvm-t11", level):
        parts = re.fullmatch(r"What number is (.+)\?", it.prompt).group(1).split(" + ")
        assert int(it.answer) == sum(NUM(p) for p in parts) and len(parts) == 6
    for it in samples("pvm-t13", level):
        n, rest = re.fullmatch(rf"{N} = (.+)\. What number goes in the blank\?", it.prompt).groups()
        parts = rest.split(" + ")
        blank = parts.index("___")
        known = sum(NUM(p) for p in parts if p != "___")
        assert int(it.answer) == NUM(n) - known and int(it.answer) % 1000 == 0 and blank == 2, it.prompt


def test_expert_only_millions_expanded_form():
    for it in samples("pvm-t12", 2):
        parts = re.fullmatch(r"What number is (.+)\?", it.prompt).group(1).split(" + ")
        assert int(it.answer) == sum(NUM(p) for p in parts) and NUM(parts[0]) >= 1000000
        assert int(it.answer) % 1000000 // 100000 == 0                      # the empty hundred thousands place


@pytest.mark.parametrize("level", [1, 2])
def test_yes_no_digit_in_place_comes_out_both_ways(level):
    seen = set()
    for it in samples("pvm-t14", level, 200):
        n, place, guess = re.fullmatch(rf"In {N}, is the digit in the (.+) place a (\d)\?", it.prompt).groups()
        assert it.answer == ("yes" if digit_at(NUM(n), PLACES[place]) == int(guess) else "no"), it.prompt
        seen.add(it.answer)
    assert seen == {"yes", "no"}


def test_explorer_templates_stay_below_a_million():
    for pid, e in entries().items():
        if e.fixed or e.expert_only:
            continue
        for it in samples(pid, 1, 60):
            for n in re.findall(r"\d[\d,]*", it.prompt):
                assert NUM(n) < 1000000, (pid, it.prompt)


def test_every_number_answer_fits_the_answer_box():
    for pid, e in entries().items():
        for level in (1, 2):
            if level == 1 and e.expert_only:
                continue
            for it in samples(pid, level, 60):
                if it.answer_type == "number":
                    assert it.answer.isdigit() and len(it.answer) <= 8, (pid, it.answer)


def test_expert_expanded_form_blank_can_be_any_place_up_to_the_millions():
    e = entries()["pvm-t15"]
    assert e.expert_only
    blanks = set()
    for seed in range(300):
        [it] = e.make(2, random.Random(seed))
        n, rest = re.fullmatch(rf"{N} = (.+)\. What number goes in the blank\?", it.prompt).groups()
        parts = rest.split(" + ")
        assert len(parts) == 7 and parts.count("___") == 1, it.prompt
        place = 6 - parts.index("___")                      # the parts run from millions down to ones
        blanks.add(place)
        known = sum(NUM(p) for p in parts if p != "___")
        assert int(it.answer) == NUM(n) - known, it.prompt
        assert int(it.answer) == digit_at(NUM(n), place) * 10 ** place and int(it.answer) != 0
        assert NUM(n) >= 1000000
    assert blanks == set(range(7))                          # ones through millions all come up
