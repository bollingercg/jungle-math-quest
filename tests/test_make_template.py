"""make_template.py with a fake Claude client: no network, no API key."""
import types

import pytest

import banks
import make_template

GOOD = """```markdown
### demo-t01
- category: demo
- answer_type: number
- a: 2-9
- a_expert: 10-30
- b: 2-9
- question: What is {a} + {b}?
- answer: a + b
- hint: Count up from {a}.
- explain: {a} + {b} = {a + b}.
- tablet: {a} + {b}

### demo-t02
- category: demo
- answer_type: yes_no
- a: 2-9
- shift: 0-1
- shown: = a * 2 + shift
- question: Is {shown} double {a}?
- answer: shown == a * 2
- hint: Double {a}.
```"""

BAD = GOOD.replace("answer: a + b", "answer: a + nope")


class FakeClient:
    """Stands in for anthropic.Anthropic: replies with each canned text in turn."""

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []
        self.messages = types.SimpleNamespace(create=self.create)

    def create(self, **kw):
        self.calls.append(kw)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        text, stop = reply if isinstance(reply, tuple) else (reply, "end_turn")
        block = types.SimpleNamespace(type="text", text=text)
        return types.SimpleNamespace(content=[block], stop_reason=stop, stop_details=None)


def args(tmp_path, *extra):
    return ["make a demo topic", "--topic-id", "demo", "--name", "Demo Math", "--color", "green",
            "--dir", str(tmp_path), *extra]


def test_writes_a_draft_the_loader_ignores_until_it_is_renamed(tmp_path, capsys):
    client = FakeClient(GOOD)
    assert make_template.main(args(tmp_path), client) == 0
    draft = tmp_path / "demo.draft.md"
    text = draft.read_text(encoding="utf-8")
    assert "- topic_id: demo" in text and "- name: Demo Math" in text and "- color: green" in text
    assert "### demo-t01" in text and "```" not in text
    assert banks.load(str(tmp_path)).topics == {}                       # drafts are not loaded
    draft.rename(tmp_path / "demo.md")
    lib = banks.load(str(tmp_path), words={})
    assert [e.id for e in lib.topics["demo"].entries] == ["demo-t01", "demo-t02"] and lib.errors == []
    out = capsys.readouterr().out
    assert "demo-t01" in out and "rename" in out.lower()


def test_the_model_is_told_the_format_and_the_request(tmp_path):
    client = FakeClient(GOOD)
    make_template.main(args(tmp_path, "--count", "7"), client)
    call = client.calls[0]
    assert call["model"] == "claude-opus-5-5"
    assert "factor_pairs" in call["system"] and "### " in call["system"]
    assert "make a demo topic" in call["messages"][0]["content"] and "7" in call["messages"][0]["content"]


def test_failed_problems_go_back_to_the_model_once_and_get_fixed(tmp_path):
    client = FakeClient(BAD, GOOD)
    assert make_template.main(args(tmp_path), client) == 0
    assert len(client.calls) == 2
    followup = client.calls[1]["messages"][-1]["content"]
    assert "demo-t01" in followup and "nope" in followup
    assert "a + nope" not in (tmp_path / "demo.draft.md").read_text(encoding="utf-8")


def test_problems_that_stay_broken_are_listed_in_the_draft(tmp_path, capsys):
    client = FakeClient(BAD, BAD, BAD)
    assert make_template.main(args(tmp_path), client) == 1             # written, but not clean
    text = (tmp_path / "demo.draft.md").read_text(encoding="utf-8")
    assert len(client.calls) == 3                                      # first try + 2 repairs
    assert "<!--" in text and "demo-t01" in text.split("-->")[0]


def test_will_not_overwrite_without_force(tmp_path):
    (tmp_path / "demo.draft.md").write_text("mine", encoding="utf-8")
    client = FakeClient(GOOD)
    with pytest.raises(SystemExit):
        make_template.main(args(tmp_path), client)
    assert client.calls == [] and (tmp_path / "demo.draft.md").read_text() == "mine"
    assert make_template.main(args(tmp_path, "--force"), FakeClient(GOOD)) == 0


@pytest.mark.parametrize("bad", [
    ["x", "--topic", "nonsense"], ["x"], ["x", "--topic-id", "Bad-Id", "--name", "N", "--color", "green"],
    ["x", "--topic-id", "ok", "--name", "N", "--color", "chartreuse"], ["x", "--topic-id", "ok", "--color", "green"],
    ["x", "--topic", "area", "--topic-id", "ok", "--name", "N", "--color", "green"],
    ["x", "--topic-id", "division", "--name", "N", "--color", "green"],
])
def test_bad_topic_options_stop_before_calling_claude(bad, tmp_path):
    client = FakeClient(GOOD)
    with pytest.raises(SystemExit):
        make_template.main([*bad, "--dir", str(tmp_path)], client)
    assert client.calls == []


def test_a_draft_for_a_built_in_topic_uses_its_name(tmp_path):
    good = GOOD.replace("demo-", "area-")
    assert make_template.main(["more area", "--topic", "area", "--dir", str(tmp_path)], FakeClient(good)) == 0
    text = (tmp_path / "area.draft.md").read_text(encoding="utf-8")
    assert "- topic: area" in text and "topic_id" not in text


def test_a_refusal_or_empty_reply_is_reported(tmp_path):
    client = FakeClient("I can't help with that.")
    assert make_template.main(args(tmp_path), client) == 1
    assert not (tmp_path / "demo.draft.md").exists()


def test_extract_entries_from_fenced_or_plain_text():
    assert make_template.extract_entries("hello\n```markdown\n### a\n- x: 1\n```\nbye").startswith("### a")
    assert make_template.extract_entries("### a\n- x: 1").startswith("### a")
    assert make_template.extract_entries("no problems here") == ""


@pytest.mark.parametrize("out", ["rounding", "rounding.md", "rounding.draft.md", "Rounding.DRAFT.md"])
def test_out_names_all_end_up_as_name_dot_draft_dot_md(out, tmp_path):
    opts = make_template.parse_args(args(tmp_path, "--out", out))
    assert opts.path == str(tmp_path / "rounding.draft.md")


def test_an_existing_topic_id_is_refused(tmp_path):
    for topic_id in ("rounding", "place_value"):             # both ship in problem-banks/
        with pytest.raises(SystemExit):
            make_template.main(["x", "--topic-id", topic_id, "--name", "N", "--color", "green", "--dir", str(tmp_path)],
                               FakeClient(GOOD))


def test_a_reply_cut_off_at_max_tokens_loses_its_last_problem(tmp_path, capsys):
    client = FakeClient((GOOD, "max_tokens"))
    assert make_template.main(args(tmp_path), client) == 0
    text = (tmp_path / "demo.draft.md").read_text(encoding="utf-8")
    assert "### demo-t01" in text and "### demo-t02" not in text
    assert "cut off" in capsys.readouterr().out


def test_a_reply_cut_off_in_its_only_problem_writes_nothing(tmp_path):
    only_one = GOOD.split("### demo-t02")[0] + "```"
    assert make_template.main(args(tmp_path), FakeClient((only_one, "max_tokens"))) == 1
    assert not (tmp_path / "demo.draft.md").exists()


def test_a_failed_repair_call_still_saves_the_first_draft(tmp_path, capsys):
    client = FakeClient(BAD, RuntimeError("boom"))
    assert make_template.main(args(tmp_path), client) == 1
    text = (tmp_path / "demo.draft.md").read_text(encoding="utf-8")
    assert "### demo-t01" in text and "<!--" in text
    assert "boom" in capsys.readouterr().out


def test_missing_credentials_are_reported_but_a_real_bug_is_not_hidden(tmp_path, capsys):
    no_creds = TypeError("Could not resolve authentication method. Expected one of api_key, auth_token")
    assert make_template.main(args(tmp_path), FakeClient(no_creds)) == 1
    assert "ANTHROPIC_API_KEY" in capsys.readouterr().out
    with pytest.raises(TypeError):
        make_template.main(args(tmp_path), FakeClient(TypeError("unexpected keyword argument 'nope'")))
