"""Template problem banks for Jungle Relic Quest.

Every `problem-banks/*.md` file (except `*.draft.md`) holds problems for one
topic, in a small Markdown format: a header of `- key: value` lines, then one
`### id` heading per problem followed by its own `- key: value` lines.

A problem with no slots, derived values or word lists is a FIXED problem: its
text and answer are used as written. Anything else is a TEMPLATE, rolled fresh
each time it is dealt:

    ### fac-t1
    - category: factors_list
    - answer_type: list
    - n: 12-40                 a number slot (Explorer range)
    - n_expert: 40-100         the Expert range (any field takes an _expert twin)
    - where: n % 2 == 0 and n != 32
    - half: = n // 2           a derived value (starts with =)
    - item: coins | beads      a word list; {name}, {item} and {group} also have built-in lists
    - question: List all the factors of {n}.
    - answer: factors(n)       an expression; fixed problems write the answer out instead
    - hint: Start with 1 × {n}.
    - explain: {n} has {len(factors(n))} factors.
    - tablet: Factors of {n}   text for the stone tablet diagram

`question_b`, `answer_b`, `hint_b`, `explain_b` (and optionally `answer_type_b`
and `tablet_b`) make a two-part problem; the same with `_c` makes a third part. Expressions go through Python's parser
but a strict whitelist walks the tree: numbers, text, names, arithmetic,
comparisons, and/or/not, `a if c else b`, lists, and the functions in FUNCS.
Nothing is ever passed to eval.

A bad problem is skipped and listed in Library.errors; the game keeps going.
No pygame in here, so it can be tested on its own.
"""
import ast
import glob
import math
import operator
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
BANK_DIR = os.path.join(HERE, "problem-banks")

# Colors a custom topic may use: none of them is a built-in topic's color.
COLORS = {
    "green": (110, 225, 90), "brown": (190, 130, 70), "gray": (170, 175, 190),
    "navy": (80, 100, 230), "coral": (255, 130, 110), "mint": (150, 240, 190),
    "lavender": (190, 170, 255), "sand": (235, 210, 140),
}
MODES = ("add", "replace")
ANSWER_TYPES = ("number", "yes_no", "prime_composite", "list", "pairs")
TRIES = 300      # attempts to find numbers that satisfy a template's `where`
SMOKE = 12       # samples per rank tried on every problem when a bank loads

_KEY = re.compile(r"[a-z][a-z0-9_]*")
_RANGE = re.compile(r"(\d+)\s*-\s*(\d+)")
_SLOT = re.compile(r"\{([^{}:]+)(?::([^{}]*))?\}")
_HEADER_KEYS = {"topic", "topic_id", "name", "color", "tip", "mode"}
_PARTS = ("", "_b", "_c")
_FIELDS = {f"{base}{part}" for base in ("question", "answer", "hint", "explain", "tablet") for part in _PARTS}
_RESERVED = _FIELDS | {"category", "answer_type", "answer_type_b", "answer_type_c", "where", "expert_only"}
_BIG = 10 ** 9


class BankError(ValueError):
    """Something wrong with a bank file, a problem, or an expression."""


# ----------------------------------------------------------------- expressions
def _pow(a, b):
    if not 0 <= b <= 8:
        raise BankError("** only takes an exponent from 0 to 8")
    return a ** b


_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: _pow}
_CMP = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt, ast.LtE: operator.le,
        ast.Gt: operator.gt, ast.GtE: operator.ge, ast.In: lambda a, b: a in b,
        ast.NotIn: lambda a, b: a not in b}


def _small(*ns, top=10 ** 6):
    for n in ns:
        if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= top:
            raise BankError(f"number out of range: {n!r}")
    return ns


def _factors(n):
    _small(n)
    return [d for d in range(1, n + 1) if n % d == 0]


def _is_prime(n):
    return _small(n)[0] > 1 and len(_factors(n)) == 2


def _classify(n):
    return "neither" if n < 2 else "prime" if _is_prime(n) else "composite"


_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
         "fifteen sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def _below_thousand(n):
    words = []
    if n >= 100:
        words.append(f"{_ONES[n // 100]} hundred")
        n %= 100
    if n >= 20:
        words.append(_TENS[n // 10] + (f"-{_ONES[n % 10]}" if n % 10 else ""))
    elif n or not words:
        words.append(_ONES[n])
    return " ".join(words)


def _words(n):
    """12045 -> 'twelve thousand, forty-five' (whole numbers below a billion)."""
    _small(n, top=10 ** 9 - 1)
    if n == 0:
        return "zero"
    groups = ((n // 10 ** 6, " million"), (n // 1000 % 1000, " thousand"), (n % 1000, ""))
    return ", ".join(_below_thousand(v) + name for v, name in groups if v)


def _commas(n):
    """12345 -> '12,345', for text that mixes numbers with words such as a blank."""
    return f"{_small(n, top=10 ** 9 - 1)[0]:,}"


def _lcm(a, b):
    return a * b // math.gcd(a, b)


FUNCS = {
    "factors": _factors,
    "factor_pairs": lambda n: [(d, n // d) for d in _factors(n) if d * d <= n],
    "multiples": lambda n, k: [n * i for i in range(1, _small(k, top=50)[0] + 1)],
    "common_factors": lambda a, b: [d for d in _factors(a) if b % d == 0],
    "common_multiples": lambda a, b, limit: [m for m in range(_lcm(a, b), _small(limit)[0] + 1, _lcm(a, b))],
    "keep_factors": lambda n, xs: [x for x in xs if x and n % x == 0],
    "keep_multiples": lambda n, xs: [x for x in xs if n and x % n == 0],
    "primes_between": lambda a, b: [n for n in range(a, _small(b)[0] + 1) if _is_prime(n)],
    "words": _words,
    "commas": _commas,
    "is_prime": _is_prime,
    "classify": _classify,
    "gcd": math.gcd,
    "lcm": _lcm,
    "min": min, "max": max, "abs": abs, "len": len,
}


def compile_expr(src):
    """Parse an expression and check every node against the whitelist."""
    if len(src) > 300:
        raise BankError("expression is too long")
    try:
        tree = ast.parse(src.strip(), mode="eval")
    except SyntaxError:
        raise BankError(f"can't read the expression {src!r}") from None
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if not (isinstance(node.func, ast.Name) and node.func.id in FUNCS) or node.keywords:
                raise BankError(f"{src!r}: only these functions are allowed: {', '.join(FUNCS)}")
        elif isinstance(node, ast.Constant):
            if not isinstance(node.value, (int, str, bool)):
                raise BankError(f"{src!r}: only whole numbers and text are allowed")
        elif isinstance(node, ast.BinOp):
            if type(node.op) not in _BIN:
                raise BankError(f"{src!r}: use // for division")
        elif isinstance(node, ast.Compare):
            if any(type(op) not in _CMP for op in node.ops):
                raise BankError(f"{src!r}: that comparison isn't allowed")
        elif isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, (ast.USub, ast.UAdd, ast.Not)):
                raise BankError(f"{src!r}: that operator isn't allowed")
        elif not isinstance(node, (ast.Expression, ast.Name, ast.Load, ast.BoolOp, ast.And, ast.Or,
                                   ast.IfExp, ast.List, ast.Tuple, ast.operator, ast.cmpop, ast.unaryop)):
            raise BankError(f"{src!r}: that kind of expression isn't allowed")
    return tree.body


def _guard(v):
    if isinstance(v, int) and abs(v) > _BIG:
        raise BankError("number got too big")
    if isinstance(v, (list, tuple)) and len(v) > 1000:
        raise BankError("list got too long")
    return v


def evaluate(node, env):
    """Evaluate a node from compile_expr. A name that isn't in env is a BankError."""
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise BankError(f"unknown name '{node.id}'")
        return env[node.id]
    if isinstance(node, ast.BinOp):
        return _guard(_BIN[type(node.op)](evaluate(node.left, env), evaluate(node.right, env)))
    if isinstance(node, ast.UnaryOp):
        v = evaluate(node.operand, env)
        return (not v) if isinstance(node.op, ast.Not) else -v if isinstance(node.op, ast.USub) else +v
    if isinstance(node, ast.BoolOp):
        results = (evaluate(v, env) for v in node.values)
        return all(results) if isinstance(node.op, ast.And) else any(results)
    if isinstance(node, ast.Compare):
        left = evaluate(node.left, env)
        for op, right_node in zip(node.ops, node.comparators):
            right = evaluate(right_node, env)
            if not _CMP[type(op)](left, right):
                return False
            left = right
        return True
    if isinstance(node, ast.IfExp):
        return evaluate(node.body if evaluate(node.test, env) else node.orelse, env)
    if isinstance(node, (ast.List, ast.Tuple)):
        return _guard([evaluate(e, env) for e in node.elts])
    if isinstance(node, ast.Call):
        return _guard(FUNCS[node.func.id](*(evaluate(a, env) for a in node.args)))
    raise BankError("that kind of expression isn't allowed")


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


# ------------------------------------------------------------------ the format
def parse_file(text):
    """(header dict, [problem dicts]). Only `- key: value` lines with a plain key count."""
    header, problems, cur, in_header = {}, [], None, True
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("### "):
            in_header, cur = False, {"id": line[4:].strip()}
            problems.append(cur)
        elif line.startswith("## "):
            in_header, cur = False, None
        elif line.startswith("- ") and ":" in line:
            key, value = line[2:].split(":", 1)
            key = key.strip()
            target = (header if key in _HEADER_KEYS else None) if in_header else cur
            if target is not None and _KEY.fullmatch(key):
                target[key] = value.strip()
    return header, problems


class Item:
    """One problem ready to ask: all text, the answer written out as a string."""
    __slots__ = ("category", "answer_type", "prompt", "answer", "hint", "explain", "tablet")

    def __init__(self, category, answer_type, prompt, answer, hint="", explain="", tablet=""):
        self.category, self.answer_type, self.prompt, self.answer = category, answer_type, prompt, answer
        self.hint, self.explain, self.tablet = hint, explain, tablet


def _canon(answer_type, v):
    """An expression's value, written the way a fixed problem writes its answer."""
    if answer_type == "number":
        if not isinstance(v, int) or isinstance(v, bool):
            raise BankError(f"a number answer must be a whole number, not {v!r}")
        return str(v)
    if answer_type == "yes_no":
        if isinstance(v, bool):
            return "yes" if v else "no"
        v = str(v).lower()
        if v not in ("yes", "no"):
            raise BankError(f"a yes_no answer must be true or false, not {v!r}")
        return v
    if answer_type == "prime_composite":
        if v not in ("prime", "composite", "neither"):
            raise BankError(f"a prime_composite answer must be prime, composite or neither, not {v!r}")
        return v
    if answer_type == "list":
        if not isinstance(v, list) or not v or not all(isinstance(x, int) and not isinstance(x, bool) for x in v):
            raise BankError("a list answer must be a list of whole numbers with at least one number in it")
        return ", ".join(str(x) for x in v)
    if answer_type == "pairs":
        if not isinstance(v, list) or not v or not all(isinstance(p, (list, tuple)) and len(p) == 2 for p in v):
            raise BankError("a pairs answer must be a list of pairs")
        return ", ".join(f"{a} × {b}" for a, b in v)
    raise BankError(f"unknown answer_type '{answer_type}'")


def _show(v, spec):
    if isinstance(v, list):
        return ", ".join(_show(x, spec) for x in v)
    return format(v, spec or "")


class _Text:
    """A text field with {expression} slots, compiled once."""

    def __init__(self, text):
        self.pieces, pos = [], 0
        for m in _SLOT.finditer(text):
            self.pieces += [text[pos:m.start()], (compile_expr(m[1]), m[2])]
            pos = m.end()
        self.pieces.append(text[pos:])

    def names(self):
        return set().union(*(names_in(p[0]) for p in self.pieces if isinstance(p, tuple)))

    def fill(self, env):
        return "".join(p if isinstance(p, str) else _show(evaluate(p[0], env), p[1]) for p in self.pieces)


class _Plan:
    """What a template does at one rank: its slots, derived values, word lists, rule."""

    def __init__(self, fields, level, words, texts):
        def get(key):
            return fields[key + "_expert"] if level == 2 and key + "_expert" in fields else fields.get(key)

        names = [k[:-7] if k.endswith("_expert") else k for k in fields]
        names = [n for i, n in enumerate(names) if n not in _RESERVED and n not in names[:i]]
        self.slots, self.derived, self.words = [], [], {}
        for name in names:
            value = get(name)
            if value.startswith("="):
                self.derived.append((name, compile_expr(value[1:])))
            elif "|" in value:
                self.words[name] = [w.strip() for w in value.split("|") if w.strip()]
            elif m := _RANGE.fullmatch(value):
                lo, hi = int(m[1]), int(m[2])
                if lo > hi:
                    raise BankError(f"'{name}: {value}' runs backwards")
                self.slots.append((name, lo, hi))
            else:
                raise BankError(f"can't tell what '{name}: {value}' is "
                                f"(use a range like 3-9, an = expression, or words split by |)")
        self.where = compile_expr(get("where")) if get("where") else None
        used = set().union(*(t.names() for t in texts), *(names_in(n) for _, n in self.derived))
        for word in used & set(words) - {n for n in names}:
            self.words[word] = words[word]


class Template:
    """One `### id` problem. make(level, rng) -> [Item] (two Items for a two-part problem)."""

    def __init__(self, tid, fields, words=None):
        self.id = tid
        self.fields = {k: v for k, v in fields.items() if k != "id"}
        f = self.fields
        self.expert_only = f.get("expert_only", "").lower() in ("yes", "true")
        self.category = f.get("category", "")
        self.parts = [p for p in _PARTS if "question" + p in f]
        if not self.parts or any("answer" + p not in f for p in self.parts):
            raise BankError("needs a question and an answer")
        for before, p in zip(_PARTS, _PARTS[1:]):
            if any(k in _RESERVED and k.endswith(p) for k in f) and "question" + p not in f:
                raise BankError(f"has answer{p} / hint{p} / ... but no question{p}")
            if "question" + p in f and "question" + before not in f:
                raise BankError(f"has question{p} but no question{before}: parts go in order")
        self.answer_types = {}
        for p in self.parts:
            kind = f.get("answer_type" + p) or f.get("answer_type")
            if kind not in ANSWER_TYPES:
                raise BankError(f"answer_type must be one of {', '.join(ANSWER_TYPES)}")
            self.answer_types[p] = kind
        self.fixed = all(k in _RESERVED for k in f)
        self.plans, self.texts = {}, {}
        if not self.fixed:
            for level in (1, 2):
                texts = {(p, k): _Text(self._get(k + p, level)) for p in self.parts
                         for k in ("question", "hint", "explain", "tablet")}
                answers = {p: compile_expr(self._get("answer" + p, level)) for p in self.parts}
                self.texts[level] = (texts, answers)
                self.plans[level] = _Plan(f, level, words or {}, list(texts.values()))
            for level in (1, 2):                           # every name a text uses must exist
                known = {n for n, *_ in self.plans[level].slots} | {n for n, _ in self.plans[level].derived} \
                    | set(self.plans[level].words)
                texts, answers = self.texts[level]
                used = set().union(*(t.names() for t in texts.values()), *(names_in(a) for a in answers.values()))
                if unknown := used - known - set(FUNCS):
                    raise BankError(f"unknown name '{sorted(unknown)[0]}'")

    def _get(self, key, level):
        f = self.fields
        return f.get(key + "_expert", "") if level == 2 and key + "_expert" in f else f.get(key, "")

    def make(self, level, rng=random):
        if self.fixed:
            return [Item(self.category, self.answer_types[p], self.fields["question" + p], self.fields["answer" + p],
                         self.fields.get("hint" + p, ""), self.fields.get("explain" + p, ""),
                         self.fields.get("tablet" + p, "")) for p in self.parts]
        plan, (texts, answers) = self.plans[level], self.texts[level]
        for _ in range(TRIES):
            env = {name: rng.randint(lo, hi) for name, lo, hi in plan.slots}
            env.update({name: rng.choice(pool) for name, pool in plan.words.items()})
            try:
                for name, node in plan.derived:
                    env[name] = evaluate(node, env)
                if plan.where is not None and not evaluate(plan.where, env):
                    continue
                return [Item(self.category, self.answer_types[p], texts[p, "question"].fill(env),
                             _canon(self.answer_types[p], evaluate(answers[p], env)),
                             texts[p, "hint"].fill(env), texts[p, "explain"].fill(env),
                             texts[p, "tablet"].fill(env)) for p in self.parts]
            except ZeroDivisionError:
                continue
        raise BankError("no numbers satisfy the `where` rule")


# --------------------------------------------------------------------- library
class TopicBank:
    def __init__(self, topic, name, tip, color, mode, builtin):
        self.topic, self.name, self.tip, self.color = topic, name, tip, color
        self.mode, self.builtin = mode, builtin
        self.entries = []


class Library:
    """Every loaded bank, grouped by topic, plus what had to be skipped and why."""

    def __init__(self):
        self.topics = {}
        self.errors = []
        self._decks = {}

    def __contains__(self, topic):
        return bool(self.topics.get(topic) and self.topics[topic].entries)

    def deal(self, topic, level, rng=random):
        """[Item] for the next problem on this topic's shuffled deck (Expert-only problems fill in if a bank has nothing else)."""
        deck = self._decks.get((topic, level))
        if not deck:
            entries = self.topics[topic].entries
            deck = [e for e in entries if level == 2 or not e.expert_only] or list(entries)
            if not deck:
                return None
            rng.shuffle(deck)
            self._decks[topic, level] = deck
        entry = deck.pop()
        try:
            return entry.make(level, rng)
        except Exception as e:   # a template that worked at load but not now: skip it, don't crash the game
            self.errors.append(f"{entry.id}: {e}")
            return None


def load(directory=BANK_DIR, builtin_topics=(), words=None, build=None):
    """Read every bank in directory. build(topic, Item) is called on samples to prove a problem is usable."""
    lib = Library()
    for path in sorted(glob.glob(os.path.join(directory, "*.md"))):
        if path.endswith(".draft.md"):
            continue
        fname = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                header, problems = parse_file(f.read())
            bank = _topic_for(lib, header, builtin_topics)
        except (OSError, BankError, UnicodeDecodeError) as e:
            lib.errors.append(f"{fname}: {e}")
            continue
        have = {e.id for e in bank.entries}
        for p in problems:
            where = f"{fname}: {p['id']}"
            try:
                if p["id"] in have:
                    raise BankError("duplicate id")
                entry = Template(p["id"], p, words)
                _smoke(entry, bank.topic, build)
            except Exception as e:     # a bad problem must never stop the game
                lib.errors.append(f"{where}: {e}")
                continue
            have.add(p["id"])
            bank.entries.append(entry)
    return lib


def _topic_for(lib, header, builtin_topics):
    """The TopicBank this file's header names, creating a custom topic the first time it's seen."""
    mode = header.get("mode", "add")
    if mode not in MODES:
        raise BankError(f"mode must be {' or '.join(MODES)}")
    if ("topic" in header) == ("topic_id" in header):
        raise BankError("the header needs either `topic` or `topic_id`, not both and not neither")
    if "topic" in header:
        topic = header["topic"]
        if topic not in builtin_topics:
            raise BankError(f"unknown topic '{topic}'")
        bank = lib.topics.setdefault(topic, TopicBank(topic, "", "", None, "add", True))
    else:
        topic = header["topic_id"]
        if not _KEY.fullmatch(topic) or topic in builtin_topics:
            raise BankError(f"topic_id '{topic}' isn't allowed (lowercase letters, digits and _, and not a built-in topic)")
        if not header.get("name"):
            raise BankError("a new topic needs a `name`")
        if header.get("color") not in COLORS:
            raise BankError(f"color must be one of {', '.join(COLORS)}")
        if topic in lib.topics:
            raise BankError(f"topic_id '{topic}' is already used by another file")
        bank = lib.topics[topic] = TopicBank(
            topic, header["name"], header.get("tip", f"Think about {header['name']}!"),
            COLORS[header["color"]], mode, False)
    if mode == "replace":
        bank.mode = "replace"
    return bank


def _smoke(entry, topic, build):
    """Make samples at both ranks; anything that raises means the problem is skipped."""
    for level in (1, 2):
        if level == 1 and entry.expert_only:
            continue
        for seed in range(1 if entry.fixed else SMOKE):
            for item in entry.make(level, random.Random(seed)):
                if build:
                    build(topic, item)
                if re.search(r"[{}]", item.prompt + item.hint + item.explain + item.tablet) and not entry.fixed:
                    raise BankError("text still has a { or } in it")
