"""The rule book: one card per market fact or decision rule (rulebook/README.md).

Each card is a Markdown file ``rulebook/rules/Rnn-*.md`` whose YAML front matter
records the claim and every test ever run on it. This module reads the cards,
checks that each status follows from its tests (the discipline is enforced here,
not left to judgement), and writes ``rulebook/INDEX.md``.
"""

from __future__ import annotations

import datetime as dt
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RULEBOOK = ROOT / "rulebook"
KINDS = ("fact", "decision")
STATUSES = ("proposed", "testing", "supported", "contradicted", "rejected", "retired")
STAGES = ("development", "held-out", "fresh", "live")
VERDICTS = ("pass", "fail", "inconclusive", "info")
REQUIRED = ("id", "title", "kind", "status", "status_since", "claim", "tests", "next")
TEST_KEYS = ("date", "stage", "period", "result", "verdict", "evidence")


@dataclass
class Card:
    path: Path
    meta: dict
    body: str

    @property
    def id(self) -> str:
        return str(self.meta.get("id", ""))

    def decisive(self, stages=STAGES) -> list[dict]:
        """Tests with a pass or fail verdict at the given stages, in order."""
        return [
            t
            for t in self.meta.get("tests") or []
            if t.get("verdict") in ("pass", "fail") and t.get("stage") in stages
        ]


def load_cards(root: Path = RULEBOOK) -> list[Card]:
    cards = []
    for path in sorted((root / "rules").glob("R*.md")):
        text = path.read_text()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
        if not m:
            cards.append(Card(path, {}, text))
            continue
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError as exc:  # reported by problems() as a broken card
            meta = {"_yaml_error": str(exc).splitlines()[-2].strip()}
        cards.append(Card(path, meta, m.group(2)))
    return cards


def problems(card: Card, repo: Path = ROOT) -> list[str]:
    """Everything wrong with one card; an empty list means it is valid."""
    m, out = card.meta, []
    name = card.path.name
    if not m:
        return [f"{name}: no YAML front matter"]
    if "_yaml_error" in m:
        return [
            f"{name}: front matter is not valid YAML ({m['_yaml_error']}); quote values with ': '"
        ]
    out += [f"{name}: missing '{k}'" for k in REQUIRED if k not in m]
    if out:
        return out
    if not re.fullmatch(r"R\d{2}", card.id) or not name.startswith(card.id + "-"):
        out.append(f"{name}: id {card.id!r} must be Rnn and start the file name")
    if m["kind"] not in KINDS:
        out.append(f"{name}: kind must be one of {KINDS}")
    if m["status"] not in STATUSES:
        out.append(f"{name}: status must be one of {STATUSES}")
    if not isinstance(m["status_since"], dt.date):
        out.append(f"{name}: status_since must be a date (YYYY-MM-DD)")
    tests = m["tests"] or []
    for i, t in enumerate(tests, 1):
        missing = [k for k in TEST_KEYS if k not in t]
        if missing:
            out.append(f"{name}: test {i} missing {missing}")
            continue
        if t["stage"] not in STAGES:
            out.append(f"{name}: test {i} stage must be one of {STAGES}")
        if t["verdict"] not in VERDICTS:
            out.append(f"{name}: test {i} verdict must be one of {VERDICTS}")
        if not isinstance(t["date"], dt.date):
            out.append(f"{name}: test {i} date must be a date")
        for ev in [t["evidence"]] if isinstance(t["evidence"], str) else t["evidence"]:
            if not (repo / ev).exists():
                out.append(f"{name}: test {i} evidence {ev} does not exist")
    dates = [t["date"] for t in tests if isinstance(t.get("date"), dt.date)]
    if dates != sorted(dates):
        out.append(f"{name}: tests must be in date order (append, never rewrite)")
    out += [f"{name}: {msg}" for msg in _status_problems(card)]
    return out


def _status_problems(card: Card) -> list[str]:
    """The status must follow from the tests."""
    status, tests = card.meta["status"], card.meta["tests"] or []
    later = ("held-out", "fresh", "live")
    decisive, after_dev = card.decisive(), card.decisive(later)
    verdicts = {t["verdict"] for t in decisive}
    if status == "proposed" and tests:
        return ["'proposed' means no test has been run; use 'testing'"]
    if status == "testing" and after_dev:
        return ["has a decisive test beyond development: it is no longer 'testing'"]
    if status == "supported":
        if not any(t["verdict"] == "pass" for t in after_dev):
            return ["'supported' needs a pass on held-out, fresh or live data"]
        if any(t["verdict"] == "fail" for t in after_dev):
            return ["'supported' cannot have a failed held-out, fresh or live test"]
    if status == "contradicted" and verdicts != {"pass", "fail"}:
        return ["'contradicted' needs at least one pass and one fail"]
    if status == "rejected" and (not decisive or decisive[-1]["verdict"] != "fail"):
        return ["'rejected' needs its latest pass/fail test to be a fail"]
    if status == "retired" and not card.meta.get("superseded_by"):
        return ["'retired' needs superseded_by"]
    return []


def index(cards: list[Card]) -> str:
    """rulebook/INDEX.md: every card, its status and its test record."""
    counts = Counter(c.meta.get("status") for c in cards)
    stage_counts = Counter(t.get("stage") for c in cards for t in c.meta.get("tests") or [])
    lines = [
        "# Rule book index",
        "",
        "Written by `forecasting rulebook` from the cards in `rules/`; do not edit by hand.",
        "How the rule book works: [README.md](README.md).",
        "",
        "**Status:** "
        + ", ".join(f"{counts.get(s, 0)} {s}" for s in STATUSES if counts.get(s))
        + f" ({len(cards)} cards).",
        "",
        "**Tests run so far, by stage:** "
        + ", ".join(f"{stage_counts.get(s, 0)} {s}" for s in STAGES)
        + ". Every extra test on the same data raises the chance that something passes "
        "by luck; only fresh and live data can settle a claim.",
        "",
    ]
    for kind, heading in (("fact", "Market facts"), ("decision", "Decision rules")):
        lines += [
            f"## {heading}",
            "",
            "| card | status | since | claim | tests (stage: verdict) |",
            "|---|---|---|---|---|",
        ]
        for c in (c for c in cards if c.meta.get("kind") == kind):
            record = (
                "; ".join(f"{t['stage']}: {t['verdict']}" for t in c.meta.get("tests") or [])
                or "none yet"
            )
            claim = " ".join(str(c.meta["claim"]).split())
            lines.append(
                f"| [{c.id}](rules/{c.path.name}) {c.meta['title']} | **{c.meta['status']}** | "
                f"{c.meta['status_since']} | {claim} | {record} |"
            )
        lines.append("")
    return "\n".join(lines)


def build(root: Path = RULEBOOK, repo: Path = ROOT) -> tuple[Path, list[str]]:
    cards = load_cards(root)
    found = [p for c in cards for p in problems(c, repo)]
    dupes = [i for i, n in Counter(c.id for c in cards).items() if n > 1]
    found += [f"duplicate id {i}" for i in dupes]
    path = root / "INDEX.md"
    if not found:
        path.write_text(index(cards))
    return path, found
