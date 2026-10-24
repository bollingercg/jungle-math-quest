"""Draft a problem bank with Claude (optional; the game never needs this).

    ./run.sh --make-template "rounding to the nearest 10, 100 and 1,000" \\
        --topic-id rounding --name Rounding --color navy --count 6

Claude writes the `### id` problems in the format banks.py documents; this
script adds the header, runs the draft through the same loader and checks the
game uses, sends any failures back for up to two repairs, and saves
problem-banks/<name>.draft.md. The game ignores *.draft.md files, so nothing is
used until a grown-up reads the draft and renames it to <name>.md.

Needs the Anthropic SDK (.venv/bin/python -m pip install anthropic) and either
ANTHROPIC_API_KEY or an `ant auth login` profile. One request costs a few cents.
"""
import argparse
import os
import re
import random
import sys
import tempfile

import banks
import questions

try:
    import anthropic
except ImportError:          # the game itself never imports this module
    anthropic = None

MODEL = "claude-opus-5-5"
MAX_REPAIRS = 2
EXAMPLES = ("fact-t01", "fact-t02", "fact-t07")      # entries from factors-templates.md shown to the model


def examples_text(directory=banks.BANK_DIR):
    try:
        with open(os.path.join(directory, "factors-templates.md"), encoding="utf-8") as f:
            parts = f.read().split("\n### ")[1:]
    except OSError:
        return ""
    return "\n\n".join("### " + p.strip() for p in parts if p.split("\n", 1)[0].strip() in EXAMPLES)


def system_prompt():
    return f"""You write problems for Jungle Relic Quest, a math game for a 4th grader (about age 9).
Vocabulary, numbers and difficulty match 4th-grade school math. Explorer rank is the easier
rank (smaller numbers); Expert rank is harder. Keep stories friendly and short.

Reply with ONLY the problem entries, in one ```markdown block: a series of `### id` headings,
each followed by `- key: value` lines. No title, no header lines, no commentary.

This is the file format. It is documented in banks.py:

{banks.__doc__}

Functions you may call in expressions: {', '.join(banks.FUNCS)}.

Here are working examples:

{examples_text()}

Rules:
- Prefer templates (number slots) over fixed problems, so the same problem comes out fresh each time.
  Use a fixed problem only for something that cannot change.
- Give every template an `_expert` range for its slots, and a `where` rule when some numbers would make a poor problem.
- Every template needs a `hint` that helps without giving the answer away, and an `explain` that shows the working.
- Add a short `tablet` (a few words or a number sentence) to each problem.
- Mix up the answers. A yes_no template must come out yes about half the time, not always.
- Division is `//` and there are no decimals. Text placeholders are `{{expression}}`, never f-strings.
- Spread the problems over different skills inside the topic; do not repeat one idea with new numbers.
"""


def user_prompt(request, count, prefix):
    return (f"Write {count} problems for this topic: {request}\n"
            f"Give the ids the prefix `{prefix}-` (for example `{prefix}-t01`, `{prefix}-t02`).")


def extract_entries(text):
    """Just the `### id` problems from a reply, with any code fence and chatter around them removed."""
    fenced = re.search(r"```(?:markdown|md)?[ \t]*\n(.*?)```", text, re.S)
    text = fenced.group(1) if fenced else text
    start = re.search(r"^### ", text, re.M)
    return text[start.start():].strip() if start else ""


def header_lines(opts):
    if opts.topic:
        return [f"- topic: {opts.topic}", "- mode: add"]
    lines = [f"- topic_id: {opts.topic_id}", f"- name: {opts.name}", f"- color: {opts.color}"]
    return lines + ([f"- tip: {opts.tip}"] if opts.tip else [])


def draft_text(opts, entries, notes=()):
    title = opts.name or questions.TOPIC_INFO[opts.topic][0]
    todo = ""
    if notes:
        todo = ("<!-- These did not load. Fix or delete them before renaming this file:\n"
                + "\n".join(f"  {n}" for n in notes) + "\n-->\n\n")
    return (f"# {title}\n\n" + "\n".join(header_lines(opts)) + "\n\n"
            f"A draft written by make_template.py. Read every problem, then rename this file to remove `.draft` "
            f"to use it. A new topic stays off for every explorer until a grown-up turns it on.\n\n"
            f"{todo}## Problems\n\n{entries}\n")


def check(opts, entries):
    """Load the draft the way the game would. Returns (Library, [problems that didn't load or clash])."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "draft.md"), "w", encoding="utf-8") as f:
            f.write(draft_text(opts, entries))
        lib = banks.load(tmp, builtin_topics=questions.BUILTIN_TOPICS, build=questions.build_question,
                         words={"name": questions.NAMES, "item": questions.ITEMS, "group": questions.GROUPS})
    topic = opts.topic or opts.topic_id
    errors = [e.replace("draft.md: ", "") for e in lib.errors]
    taken = {e.id for e in questions.LIBRARY.topics[topic].entries} if topic in questions.LIBRARY.topics else set()
    errors += [f"{e.id}: id is already used by a problem in problem-banks/"
               for e in (lib.topics[topic].entries if topic in lib.topics else []) if e.id in taken]
    return lib, errors


def ask(client, model, messages):
    resp = client.messages.create(model=model, max_tokens=16000, system=system_prompt(), messages=messages,
                                  output_config={"effort": "medium"})
    if resp.stop_reason == "refusal":
        return resp, ""
    return resp, "".join(b.text for b in resp.content if b.type == "text")


def parse_args(argv):
    p = argparse.ArgumentParser(prog="make_template.py", description="Draft a problem bank with Claude.")
    p.add_argument("request", help="what the problems should cover, in plain English")
    p.add_argument("--topic", help=f"add to a built-in topic ({', '.join(questions.TOPICS)})")
    p.add_argument("--topic-id", help="make a new topic: lowercase letters, digits and _")
    p.add_argument("--name", help="a new topic's name")
    p.add_argument("--color", help=f"a new topic's color ({', '.join(banks.COLORS)})")
    p.add_argument("--tip", help="a new topic's one-line tip, shown while playing")
    p.add_argument("--count", type=int, default=6, help="how many problems to ask for (default 6)")
    p.add_argument("--out", help="file name for the draft (default: the topic id)")
    p.add_argument("--force", action="store_true", help="overwrite an existing draft")
    p.add_argument("--model", default=MODEL)
    p.add_argument("--dir", default=banks.BANK_DIR, help=argparse.SUPPRESS)
    opts = p.parse_args(argv)
    new = (opts.topic_id, opts.name, opts.color)
    if bool(opts.topic) == any(new):
        p.error("give either --topic (add to a built-in topic) or --topic-id, --name and --color (a new topic)")
    if opts.topic and opts.topic not in questions.TOPICS:
        p.error(f"--topic must be one of {', '.join(questions.TOPICS)}")
    if not opts.topic:
        if not all(new):
            p.error("a new topic needs --topic-id, --name and --color")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", opts.topic_id) or opts.topic_id in questions.BUILTIN_TOPICS:
            p.error("--topic-id must be lowercase letters, digits and _, and not a built-in topic")
        if opts.topic_id in questions.LIBRARY.topics:
            p.error(f"the topic '{opts.topic_id}' already has a bank in problem-banks/; pick another --topic-id")
        if opts.color not in banks.COLORS:
            p.error(f"--color must be one of {', '.join(banks.COLORS)}")
    if not 1 <= opts.count <= 20:
        p.error("--count must be from 1 to 20")
    name = re.sub(r"(\.draft)?\.md$", "", (opts.out or opts.topic or opts.topic_id).lower())
    slug = re.sub(r"[^a-z0-9_-]", "", name)
    opts.path = os.path.join(opts.dir, f"{slug or 'topic'}.draft.md")
    if os.path.exists(opts.path) and not opts.force:
        p.error(f"{opts.path} already exists (use --force to replace it)")
    return opts


def explain_failure(e):
    """A plain-English reason for the failures a user can fix; anything else is a bug and is raised."""
    if anthropic is not None and isinstance(e, anthropic.APIError):
        return f"the API said: {e}"
    if isinstance(e, TypeError) and "authentication method" in str(e):
        return "no API key was found. Set ANTHROPIC_API_KEY, or run `ant auth login`."
    raise e


def drop_last_entry(entries):
    """A reply cut off at max_tokens: its last problem may be half-written, so leave it out."""
    parts = re.split(r"(?m)^(?=### )", entries)
    return "".join(parts[:-1]).strip()


def show_samples(lib, topic):
    rng = random.Random(0)
    for entry in lib.topics[topic].entries:
        print(f"  {entry.id}")
        for level in (1, 1, 1, 2, 2) if not entry.fixed else (1,):
            print("    [" + ("Explorer" if level == 1 else "Expert") + "] " + "  //  ".join(
                f"{it.prompt}  ->  {it.answer}" for it in entry.make(level, rng)))


def main(argv=None, client=None):
    opts = parse_args(argv if argv is not None else sys.argv[1:])
    topic = opts.topic or opts.topic_id
    if client is None:
        if anthropic is None:
            sys.exit("Install the Anthropic SDK first:  .venv/bin/python -m pip install anthropic")
        client = anthropic.Anthropic()
    messages = [{"role": "user", "content": user_prompt(opts.request, opts.count, topic.replace("_", "-"))}]
    entries, errors, lib = "", [], None
    for attempt in range(MAX_REPAIRS + 1):
        try:
            resp, text = ask(client, opts.model, messages)
        except Exception as e:
            if not entries:              # nothing to save yet: a problem the user can fix, or a bug
                print(f"Could not get a reply from Claude: {explain_failure(e)}")
                return 1
            print(f"The repair request failed ({type(e).__name__}: {e}); saving the draft as it was.")
            break
        if resp.stop_reason == "refusal":
            print("Claude declined this request, so no draft was written.")
            return 1
        new = extract_entries(text)
        if resp.stop_reason == "max_tokens":
            new = drop_last_entry(new)
            print("Claude's reply was cut off, so its last problem was left out. Try a smaller --count.")
        if not new:
            print("Claude's reply had no complete problems in it, so no draft was written.")
            return 1
        entries = new
        lib, errors = check(opts, entries)
        if not errors or attempt == MAX_REPAIRS:
            break
        print(f"{len(errors)} problem(s) did not load; asking Claude to fix them (try {attempt + 1} of {MAX_REPAIRS}).")
        messages += [{"role": "assistant", "content": resp.content},
                     {"role": "user", "content": "These problems failed when the game loaded them:\n"
                      + "\n".join(f"- {e}" for e in errors)
                      + "\nReply with the complete corrected set of problems, in the same format."}]
    with open(opts.path, "w", encoding="utf-8") as f:
        f.write(draft_text(opts, entries, errors))
    good = len(lib.topics[topic].entries) if topic in lib.topics else 0
    print(f"\nWrote {opts.path}: {good} problem(s) load" + (f", {len(errors)} need fixing:" if errors else "."))
    for e in errors:
        print(f"  {e}")
    if good:
        print("\nSamples:")
        show_samples(lib, topic)
    print(f"\nRead every problem, then rename the file to remove '.draft' to use it:\n"
          f"  mv {opts.path} {opts.path.replace('.draft.md', '.md')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
