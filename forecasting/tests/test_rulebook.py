"""The rule book's discipline: statuses must follow from the test record."""

import textwrap

import pytest

from forecasting.rulebook import RULEBOOK, index, load_cards, problems


def test_every_real_card_is_valid_and_the_index_is_current():
    cards = load_cards(RULEBOOK)
    assert cards, "no cards found"
    found = [p for c in cards for p in problems(c)]
    assert not found, "\n".join(found)
    assert len({c.id for c in cards}) == len(cards), "duplicate ids"
    current = (RULEBOOK / "INDEX.md").read_text()
    assert current == index(cards), "rulebook/INDEX.md is stale: run `uv run forecasting rulebook`"


def _card(tmp_path, status, tests, extra=""):
    (tmp_path / "rules").mkdir(exist_ok=True)
    (tmp_path / "evidence.md").write_text("x")
    body = textwrap.dedent(
        f"""\
        ---
        id: R01
        title: t
        kind: decision
        status: {status}
        status_since: 2026-12-30
        claim: c
        next: n
        {extra}
        tests:
        """
    )
    for date, stage, verdict in tests:
        body += (
            f"  - {{date: {date}, stage: {stage}, period: p, result: r, "
            f"verdict: {verdict}, evidence: evidence.md}}\n"
        )
    if not tests:
        body = body.replace("tests:\n", "tests: []\n")
    path = tmp_path / "rules" / "R01-t.md"
    path.write_text(body + "---\nbody\n")
    (card,) = load_cards(tmp_path)
    return problems(card, repo=tmp_path)


D, H, F = "development", "held-out", "fresh"


@pytest.mark.parametrize(
    ("status", "tests", "ok"),
    [
        ("proposed", [], True),
        ("proposed", [("2026-01-01", D, "pass")], False),
        ("testing", [("2026-01-01", D, "pass")], True),
        ("testing", [("2026-01-01", D, "pass"), ("2026-02-01", H, "fail")], False),
        ("supported", [("2026-01-01", D, "pass")], False),  # development alone is not support
        ("supported", [("2026-01-01", D, "fail"), ("2026-02-01", H, "pass")], True),
        ("supported", [("2026-01-01", H, "pass"), ("2026-02-01", F, "fail")], False),
        ("supported", [("2026-01-01", H, "pass"), ("2026-02-01", F, "inconclusive")], True),
        ("contradicted", [("2026-01-01", D, "fail"), ("2026-02-01", H, "pass")], True),
        ("contradicted", [("2026-01-01", D, "fail"), ("2026-02-01", H, "info")], False),
        ("rejected", [("2026-01-01", D, "fail"), ("2026-02-01", H, "info")], True),
        ("rejected", [("2026-01-01", D, "fail"), ("2026-02-01", H, "pass")], False),
        ("retired", [("2026-01-01", D, "fail")], False),  # needs superseded_by
    ],
)
def test_status_must_follow_from_the_tests(tmp_path, status, tests, ok):
    found = _card(tmp_path, status, tests)
    assert (not found) == ok, found


def test_tests_must_be_appended_in_date_order(tmp_path):
    found = _card(tmp_path, "rejected", [("2026-02-01", D, "fail"), ("2026-01-01", D, "fail")])
    assert any("date order" in p for p in found)


def test_missing_evidence_and_bad_values_are_reported(tmp_path):
    found = _card(tmp_path, "rejected", [("2026-01-01", "backtest", "maybe")])
    assert any("stage must be" in p for p in found)
    assert any("verdict must be" in p for p in found)
    (tmp_path / "evidence.md").unlink()
    (card,) = load_cards(tmp_path)
    assert any("does not exist" in p for p in problems(card, repo=tmp_path))


def test_broken_yaml_is_reported_not_raised(tmp_path):
    (tmp_path / "rules").mkdir()
    (tmp_path / "rules" / "R01-t.md").write_text("---\nid: R01\nperiod: a (b: c)\n  x\n---\n")
    (card,) = load_cards(tmp_path)
    assert any("not valid YAML" in p for p in problems(card, repo=tmp_path))
