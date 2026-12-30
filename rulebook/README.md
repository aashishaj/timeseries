# The rule book

One card per idea about the market, tested and re-tested, never quietly edited. The
point is to learn what is true about these stocks, and to say so plainly when an
idea fails, including the owner's and Claude's own ideas.

Index of every card: [INDEX.md](INDEX.md) (written by `uv run forecasting rulebook`,
which also refuses to write it if any card breaks the rules below).

## Two kinds of rule

- **Market facts** (`kind: fact`) describe how the market behaves: "a volatile half
  hour is usually followed by another". They are judged on accuracy.
- **Decision rules** (`kind: decision`) say what to do: when to be invested, which
  stocks to hold. They are judged on money: after Zerodha charges, slippage and
  income tax, against simply holding the same stocks (or NIFTYBEES).

## How a rule moves

| Status | Meaning | Allowed when |
|---|---|---|
| proposed | written down, not yet tested | no tests yet |
| testing | tested on development data only, or waiting for data | no pass/fail beyond development |
| supported | passed on data it was not built on, and has not failed there | at least one pass on held-out, fresh or live data; no fail on those |
| contradicted | passed in one test and failed in another | at least one pass and one fail |
| rejected | failed | the latest pass/fail test is a fail |
| retired | replaced by a new version | `superseded_by` names the new card |

The checker enforces these. A card cannot be called "supported" because it looks
good; it needs the test record to say so.

**Stages of a test**, weakest to strongest:

1. `development`: data used to build or choose the rule. Good for ideas, not proof.
2. `held-out`: data kept aside and opened once. Strong, but only once.
3. `fresh`: data that did not exist, or was not downloaded, when the rule was fixed.
4. `live`: recorded in real time, before the outcome was known.

**Verdicts:** `pass` or `fail` against a pass mark written down before the test;
`inconclusive` when the test could not tell (too little data, not significant);
`info` when a result was run for information and was not a test (for example,
held-out data run after the rule had already failed development).

## The rules of the game

1. **Write the test before running it.** Each study has a `PLAN.md` written before
   the data is opened. The card links to it.
2. **Never rewrite a result.** Tests are appended in date order. A better idea is a
   new card (`supersedes: Rnn`), and must pass on data the old one never saw.
3. **Count every test.** The index counts tests by stage. Twenty tries on the same
   data will usually produce one lucky pass; the more we try, the more we need
   fresh data before believing anything.
4. **Judge decisions on money after charges and tax**, never on accuracy alone.
5. **Be blunt.** Every card ends with a verdict in plain words, including "this does
   not work" and "this is probably luck".

## When results contradict each other

A contradiction is a card with a pass and a fail, or two cards that cannot both be
true. Resolve it in this order and write each step in the card:

1. **Rule out mistakes first:** wrong data, a code bug, a test that was not what the
   plan said. Fix, and say what changed.
2. **Is it noise?** How big is the difference against the normal spread: other
   years, other stocks, small changes to the settings (number of picks, which
   month). If a small, arbitrary change flips the result, the rule has no reliable
   effect.
3. **Is it a condition?** Split the record by things that can be known at the time
   (calm or volatile market, rising or falling, which stocks led). If the rule works
   only under a condition, that condition is a **new proposed rule**, tested only on
   data that comes later. Finding the condition on old data proves nothing.
4. **Decide:** keep as contradicted and collect fresh or live data, narrow it into a
   new card, or reject it. Write down what result would change the decision.

## How to propose a rule

Say it in plain words (for example: "stocks that fall 5% in a day bounce back the
next week"). Claude writes the card: the exact test, data, pass mark and the
benchmark, before anything is run.

## Data budget

Almost every price already downloaded has been looked at (round 9 and 12 used the
daily prices to 2026-11-23; the minute prices to 2026-12-29 are spent). New
evidence comes from now on: about 20 trading days a month, plus the live forecast
pilot. Confirming a rule takes months, not days.
