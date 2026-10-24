import glob
import os
import random

import pytest

import banks
import questions
from banks import BankError, Template

WORDS = {"name": ["Mia", "Leo"], "item": ["coins"], "group": ["crates"]}
SEEDS = range(60)


def tpl(**fields):
    fields.setdefault("category", "x")
    fields.setdefault("answer_type", "number")
    return Template("t", fields, WORDS)


def make(t, level=1, seed=0):
    return t.make(level, random.Random(seed))


# ------------------------------------------------------------------ expressions
@pytest.mark.parametrize("src", [
    "__import__('os')", "().__class__", "open('x')", "[x for x in range(3)]", "lambda: 1",
    "a.b", "a[0]", "1.5", "5 / 2", "2 ** 99 ** 9 if 0 else eval('1')", "'a' 'b' + f'{1}'",
])
def test_unsafe_or_unsupported_expressions_are_rejected(src):
    with pytest.raises(BankError):
        banks.compile_expr(src)


def test_expressions_evaluate():
    ev = lambda src, **env: banks.evaluate(banks.compile_expr(src), env)
    assert ev("a * b + 1", a=3, b=4) == 13
    assert ev("a if b > 2 else 0", a=7, b=3) == 7
    assert ev("1 < a < 5 and not b", a=3, b=False) is True
    assert ev("factors(12)") == [1, 2, 3, 4, 6, 12]
    assert ev("classify(1), classify(7), classify(9)") == ["neither", "prime", "composite"]
    assert ev("common_multiples(4, 6, 30)") == [12, 24]
    assert ev("keep_factors(24, [3, 5, 6, 7, 8])") == [3, 6, 8]
    assert ev("factor_pairs(20)") == [(1, 20), (2, 10), (4, 5)]


def test_unknown_names_and_huge_numbers_are_errors():
    with pytest.raises(BankError):
        banks.evaluate(banks.compile_expr("zzz + 1"), {})
    with pytest.raises(BankError):
        banks.evaluate(banks.compile_expr("9 ** 8 * 9 ** 8"), {})
    with pytest.raises(BankError):
        banks.evaluate(banks.compile_expr("factors(10 ** 8)"), {})


# -------------------------------------------------------------------- templates
def test_slots_follow_the_rank():
    t = tpl(a="3-5", a_expert="50-60", question="{a}", answer="a")
    assert {int(make(t, 1, s)[0].answer) for s in SEEDS} <= {3, 4, 5}
    assert {int(make(t, 2, s)[0].answer) for s in SEEDS} <= set(range(50, 61))
    assert len({int(make(t, 1, s)[0].answer) for s in SEEDS}) == 3


def test_where_and_derived_values():
    t = tpl(a="1-9", b="1-9", c="= a * b", where="a < b and c > 20", question="{a} x {b} = {c}", answer="c")
    for s in SEEDS:
        [item] = make(t, 1, s)
        a, b = int(item.prompt.split()[0]), int(item.prompt.split()[2])
        assert a < b and a * b > 20 and int(item.answer) == a * b


def test_where_that_can_never_pass_is_an_error():
    t = tpl(a="1-3", where="a > 10", question="{a}", answer="a")
    with pytest.raises(BankError):
        make(t)


def test_word_lists_and_builtin_words():
    t = tpl(n="2-3", pet="cat | dog", question="{name} has {n} {pet}s and {item}.", answer="n")
    [item] = make(t)
    assert item.prompt.split()[0] in WORDS["name"] and "coins" in item.prompt
    assert any(w in item.prompt for w in ("cat", "dog"))


def test_format_specs_and_expressions_in_text():
    t = tpl(a="1000-1000", question="{a:,} and {a * 2}", answer="a")
    assert make(t)[0].prompt == "1,000 and 2000"


def test_answer_types():
    n = dict(n="12-12", question="Q {n}")
    assert make(tpl(answer_type="list", answer="factors(n)", **n))[0].answer == "1, 2, 3, 4, 6, 12"
    assert make(tpl(answer_type="pairs", answer="factor_pairs(n)", **n))[0].answer == "1 × 12, 2 × 6, 3 × 4"
    assert make(tpl(answer_type="yes_no", answer="n % 5 == 0", **n))[0].answer == "no"
    assert make(tpl(answer_type="prime_composite", answer="classify(n)", **n))[0].answer == "composite"


def test_wrong_answer_shape_is_an_error():
    with pytest.raises(BankError):
        make(tpl(n="1-2", question="{n}", answer="[1, 2]"))              # number answer, list value
    with pytest.raises(BankError):
        make(tpl(answer_type="yes_no", n="1-2", question="{n}", answer="n"))


def test_two_part_problem():
    t = tpl(n="2-9", question="Part A {n}", answer="n * 2", question_b="Part B", answer_type_b="yes_no",
            answer_b="n > 0", hint_b="h")
    a, b = make(t)
    assert (a.answer_type, b.answer_type, b.answer, b.hint) == ("number", "yes_no", "yes", "h")


def test_fixed_problem_is_used_as_written():
    t = tpl(answer_type="list", question="List {braces} stay", answer="1, 2, 3", hint="h")
    assert t.fixed
    [item] = make(t)
    assert (item.prompt, item.answer) == ("List {braces} stay", "1, 2, 3")


@pytest.mark.parametrize("fields", [
    dict(question="Q"),                                       # no answer
    dict(question="Q", answer="1", answer_type="word"),       # bad answer type
    dict(n="nine", question="{n}", answer="n"),               # not a range
    dict(n="9-3", question="{n}", answer="n"),                # backwards range
    dict(n="1-3", question="{m}", answer="n"),                # unknown name in text
    dict(n="1-3", question="{n}", answer="m"),                # unknown name in answer
    dict(n="1-3", question="{n}", answer="__import__('os')"),
    dict(n="1-3", question="{n}", answer="n", where="n >"),
])
def test_bad_templates_are_rejected_when_they_load(fields):
    with pytest.raises(BankError):
        tpl(**{"answer_type": "number", **fields})


# ----------------------------------------------------------------- files / library
def write(tmp_path, name, text):
    (tmp_path / name).write_text(text, encoding="utf-8")


def lib(tmp_path):
    return banks.load(str(tmp_path), builtin_topics=("division", "factors"), words=WORDS, build=questions.build_question)


FIXED = "### a1\n- answer_type: number\n- question: What is 2 + 2?\n- answer: 4\n"


def test_header_for_an_existing_topic(tmp_path):
    write(tmp_path, "d.md", f"# Title\n\n- topic: division\n- mode: replace\n\n## Problems\n\n{FIXED}")
    library = lib(tmp_path)
    assert library.errors == []
    assert library.topics["division"].mode == "replace" and "division" in library


def test_header_for_a_new_topic(tmp_path):
    write(tmp_path, "z.md", f"- topic_id: zoo\n- name: Zoo Math\n- color: green\n- tip: Count the animals!\n\n{FIXED}")
    t = lib(tmp_path).topics["zoo"]
    assert (t.name, t.tip, t.color, t.mode, t.builtin) == ("Zoo Math", "Count the animals!", banks.COLORS["green"], "add", False)


@pytest.mark.parametrize("header", [
    "- topic: nonsense", "- topic: division\n- topic_id: zoo\n- name: Z\n- color: green", "",
    "- topic_id: zoo\n- color: green", "- topic_id: zoo\n- name: Z\n- color: chartreuse",
    "- topic_id: division\n- name: Z\n- color: green", "- topic: division\n- mode: sideways",
])
def test_bad_headers_skip_the_file(tmp_path, header):
    write(tmp_path, "bad.md", f"{header}\n\n{FIXED}")
    library = lib(tmp_path)
    assert library.topics == {} and len(library.errors) == 1


def test_draft_files_are_ignored(tmp_path):
    write(tmp_path, "new.draft.md", f"- topic: division\n\n{FIXED}")
    library = lib(tmp_path)
    assert library.topics == {} and library.errors == []


def test_bad_problems_are_skipped_and_listed(tmp_path):
    write(tmp_path, "d.md", f"- topic: division\n\n{FIXED}\n### bad1\n- answer_type: number\n- question: Q\n"
                             f"- answer: soon\n\n### bad2\n- n: 1-3\n- answer_type: number\n- question: {{m}}\n- answer: n\n"
                             f"\n### a1\n- answer_type: number\n- question: dup\n- answer: 1\n")
    library = lib(tmp_path)
    assert [e.id for e in library.topics["division"].entries] == ["a1"]
    assert [e.split(":")[1].strip() for e in library.errors] == ["bad1", "bad2", "a1"]


def test_deck_deals_every_problem_before_repeating_and_respects_rank(tmp_path):
    body = "".join(f"### p{i}\n- answer_type: number\n- question: Q{i}\n- answer: {i}\n"
                   + ("- expert_only: yes\n" if i > 2 else "") + "\n" for i in range(5))
    write(tmp_path, "d.md", f"- topic: division\n\n{body}")
    library, rng = lib(tmp_path), random.Random(1)
    assert sorted(library.deal("division", 1, rng)[0].answer for _ in range(3)) == ["0", "1", "2"]
    assert sorted(library.deal("division", 2, rng)[0].answer for _ in range(5)) == ["0", "1", "2", "3", "4"]


# ------------------------------------------------------- the real banks, end to end
def shipped():
    return sorted(p for p in glob.glob(os.path.join(banks.BANK_DIR, "*.md")) if not p.endswith(".draft.md"))


def test_shipped_banks_load_without_errors():
    assert shipped()
    assert questions.LIBRARY.errors == []


@pytest.mark.parametrize("level", [1, 2])
def test_every_shipped_problem_is_askable_at_both_ranks(level):
    rng = random.Random(7)
    for topic, bank in questions.LIBRARY.topics.items():
        for entry in bank.entries:
            if level == 1 and entry.expert_only:
                continue
            for seed in range(150 if not entry.fixed else 1):
                for item in entry.make(level, random.Random(seed)):
                    q = questions.build_question(topic, item)
                    assert q.prompt.strip() and q.answer_text
                    if q.kind != "choice":                      # the answer, typed back, must be marked right
                        assert questions.check(q, item.answer) is True, (entry.id, item.prompt, item.answer)


def test_factors_topic_still_makes_distinct_questions_from_the_bank():
    for level in (1, 2):
        qs = questions.make_questions("factors", level, 30, random.Random(level))
        assert len(qs) == 30 and {q.topic for q in qs} == {"factors"}
    easy = {q.prompt for q in questions.make_questions("factors", 1, 60, random.Random(3))}
    assert "List all the factors of 36." in easy or len(easy) > 20
    expert_only = {"fac-04", "fac-05"}
    entries = {e.id: e for e in questions.LIBRARY.topics["factors"].entries}
    assert all(entries[i].expert_only for i in expert_only)


def test_add_mode_mixes_with_the_builtin_generator_and_replace_does_not(tmp_path):
    write(tmp_path, "d.md", "- topic: division\n- mode: add\n\n" + FIXED)
    mixed = questions._banked("division", lambda level, rng: "builtin")
    banked = questions.LIBRARY
    try:
        questions.LIBRARY = lib(tmp_path)
        got = {type(mixed(1, random.Random(s))).__name__ for s in range(40)}
        assert got == {"str", "Question"}
        questions.LIBRARY.topics["division"].mode = "replace"
        assert {type(mixed(1, random.Random(s))).__name__ for s in range(40)} == {"Question"}
    finally:
        questions.LIBRARY = banked


def test_check_banks_runs(capsys):
    assert questions.check_banks() == 0
    out = capsys.readouterr().out
    assert "fact-t01: template" in out and "All problems loaded." in out


def test_three_part_problem():
    t = tpl(n="2-9", question="A {n}", answer="n", question_b="B", answer_b="n * 2", question_c="C",
            answer_type_c="yes_no", answer_c="n > 0", hint_c="h")
    a, b, c = make(t)
    assert [x.prompt[0] for x in (a, b, c)] == ["A", "B", "C"]
    assert (c.answer_type, c.answer, c.hint) == ("yes_no", "yes", "h")


def test_fixed_three_part_problem():
    t = tpl(question="A", answer="1", question_b="B", answer_b="2", question_c="C", answer_c="3")
    assert t.fixed and [i.answer for i in make(t)] == ["1", "2", "3"]


def test_commas_in_a_typed_number_answer_are_fine():
    q = questions.Question("x", "?", 26539)
    assert questions.check(q, "26,539") is True and questions.check(q, "26539") is True
    assert questions.check(q, "abc") is None and questions.check(q, ",") is None


def test_a_part_c_needs_a_part_b():
    with pytest.raises(BankError):
        tpl(n="1-3", question="A", answer="n", question_c="C", answer_c="n")
    with pytest.raises(BankError):
        tpl(n="1-3", question="A", answer="n", answer_b="n")            # an answer with no question_b
    with pytest.raises(BankError):
        tpl(n="1-3", question="A", answer="n", question_b="B", answer_b="n", hint_c="h")
    tpl(n="1-3", question="A", answer="n", question_b="B", answer_b="n")    # fine


def test_only_proper_thousands_commas_are_accepted():
    q = questions.Question("x", "?", 26539)
    for good in ("26539", "26,539", " 26,539 "):
        assert questions.check(q, good) is True
    for odd in ("2,6", "1,2,3", "26,5", "26,5390", ",539", "26,", "12,34"):
        assert questions.check(q, odd) is None, odd                   # unreadable: try again, no penalty
    assert questions.check(questions.Question("x", "?", 123), "1,2,3") is None


ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                   "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if i > 1}


def number_from_words(text):
    """An independent reader for the English that words() writes, to check it against."""
    value, current = 0, 0
    for word in text.replace(",", " ").replace("-", " ").split():
        if word in ONES:
            current += ONES[word]
        elif word in TENS:
            current += TENS[word]
        elif word == "hundred":
            current *= 100
        elif word == "thousand":
            value, current = value + current * 1000, 0
        elif word == "million":
            value, current = value + current * 1000000, 0
        else:
            raise AssertionError(word)
    return value + current


def test_words_writes_numbers_in_english():
    w = lambda n: banks.FUNCS["words"](n)
    assert w(0) == "zero" and w(7) == "seven" and w(12) == "twelve" and w(40) == "forty" and w(45) == "forty-five"
    assert w(100) == "one hundred" and w(208) == "two hundred eight"
    assert w(312045) == "three hundred twelve thousand, forty-five"
    assert w(600502) == "six hundred thousand, five hundred two"
    assert w(2400000) == "two million, four hundred thousand"
    assert w(1000000) == "one million" and w(9999999) == "nine million, nine hundred ninety-nine thousand, " \
                                                          "nine hundred ninety-nine"


def test_words_round_trips_for_many_numbers():
    rng = random.Random(1)
    for n in [*range(0, 1200), *(rng.randint(0, 9999999) for _ in range(3000)), 10 ** 6, 10 ** 9 - 1]:
        assert number_from_words(banks.FUNCS["words"](n)) == n, n


def test_words_only_takes_whole_numbers_in_range():
    for bad in (-1, 10 ** 9, True):
        with pytest.raises(BankError):
            banks.evaluate(banks.compile_expr("words(x)"), {"x": bad})


def test_commas_writes_a_number_with_thousands_commas():
    c = banks.FUNCS["commas"]
    assert [c(n) for n in (0, 7, 999, 1000, 12345, 7000000)] == ["0", "7", "999", "1,000", "12,345", "7,000,000"]
    ev = lambda src, **env: banks.evaluate(banks.compile_expr(src), env)
    assert ev('"___" if p == 3 else commas(t)', p=2, t=4000) == "4,000"
    assert ev('"___" if p == 3 else commas(t)', p=3, t=4000) == "___"
    for bad in (-1, 10 ** 9, True):
        with pytest.raises(BankError):
            ev("commas(x)", x=bad)
