# Gilded Rose — Refactoring & Conjured Items

Adds support for **Conjured** items and refactors the legacy `update_quality`,
with the behaviour of every existing item type proven unchanged.

## Running it

```
python -m venv venv
venv\Scripts\activate          # source venv/bin/activate on macOS/Linux
pip install -r requirements.txt
pytest
```

29 tests. To check coverage of the production code:

```
coverage run -m pytest
coverage report
```

To watch the inventory age day by day:

```
python texttest_fixture.py 30
```

---

## Requirements

All `SellIn` values below are the value **at the start of the day**, before the
daily decrement.

| Item Type      | SellIn | Quality Change |
|----------------|--------|----------------|
| Normal         | > 0    | −1             |
| Normal         | ≤ 0    | −2             |
| Aged Brie      | > 0    | +1             |
| Aged Brie      | ≤ 0    | +2             |
| Backstage Pass | > 10   | +1             |
| Backstage Pass | 6–10   | +2             |
| Backstage Pass | 1–5    | +3             |
| Backstage Pass | ≤ 0    | set to 0       |
| Sulfuras       | any    | no change      |
| Conjured       | > 0    | −2             |
| Conjured       | ≤ 0    | −4             |

`SellIn` decreases by 1 each day for every item except Sulfuras.

Quality never drops below 0 and never exceeds 50, except Sulfuras which is
fixed at 80. The `Item` class was not modified.

---

## Assumptions & decisions

| # | Question | Decision |
|---|----------|----------|
| 1 | Match Conjured by exact name or prefix? | **Prefix** `"Conjured"` — the spec describes a category, not one product. |
| 2 | Can categories compose, e.g. `"Conjured Aged Brie"`? | **No.** Single-category dispatch; out of scope. |
| 3 | Does the 50 cap apply to Sulfuras at quality 80? | **No.** Legendary items are exempt. |
| 4 | Items arriving with quality already above 50? | Left alone. Bounds are enforced on change, not on input — preserving legacy behaviour. |
| 5 | Backstage passes after the concert | Set to `0`, not decremented. |
| 6 | Use the TextTest fixture as well? | **No.** It drives the same `texttest_fixture.py` and produces output byte-identical to the pytest approval test, at the cost of an external tool dependency. Its `ThirtyDays/stdout.gr` was used to independently verify the golden master. |

---

## Approach

The exercise is not "write a Conjured rule" — it is changing code you did not
write without breaking it. So the work went safety net first, refactor second,
feature last, in that order.

**1. Build a safety net (3 commits).**
The shipped approval test could not report a failure: `pytest-approvaltests`
0.2.4 is incompatible with `approvaltests` 19.x and every mismatch surfaced as
`RuntimeError: This machine has no reporter configuration` instead of a diff.
Removed the plugin, then approved 31 days of output from the untouched legacy
code as a golden master, then wrote 26 characterization tests covering every
rule and boundary.

**2. Refactor in six reversible steps.**
Extract the loop body, centralise the quality bounds, add a Sulfuras guard
clause, then peel off Aged Brie, Backstage passes and the normal path one at a
time. The full suite was green after every commit.

**3. Add the feature test-first.**
The two tests that pinned the legacy Conjured bug were replaced with the four
the spec requires. They went red. Then Conjured was routed to the normal path
with a degradation rate of 2, and they went green.

---

## Design

```text
update_quality()
    -> for each item: _update_item(item)

_update_item(item)
    +-- Sulfuras          -> return immediately
    +-- Aged Brie         -> _update_aged_brie(item)
    +-- Backstage passes  -> _update_backstage_pass(item)
    +-- Conjured *        -> _update_normal_item(item, degradation_rate=2)
    +-- everything else   -> _update_normal_item(item)
```

Quality clamping lives in `_increase_quality` / `_decrease_quality`, so no rule
carries its own bounds check. `degradation_rate` is the only thing Conjured
needed — "degrades twice as fast" is stated once, as a number.

**Alternatives considered**

- *Strategy classes with a factory* — rejected. The dispatch conditional does
  not disappear; it relocates to a factory mapping names to classes. Since
  `Item` cannot be modified, selection happens on the name string either way.
  For five fixed types with no runtime extension, five extra classes buy little.
- *Rule engine / config-driven rules* — rejected as disproportionate.
- *Method extraction with guard clauses* — **chosen.** One class, plain
  dispatch, each rule in its own named method of four to seven lines.

*Trade-off accepted:* a sixth item type means editing `_update_item`, so this
is weaker on open/closed than a registry. At this domain size the reduced
indirection is worth more than the extensibility.

---

## Results

- **29 tests pass**; 100% statement and branch coverage of `gilded_rose.py`.
- **The refactor changed nothing.** The golden master is byte-identical across
  all six refactoring commits:
  ```
  git diff <golden-master-commit> <last-refactor-commit> -- tests/approved_files/
  ```
  returns empty.
- **The feature changed only what it should.** Against the pre-refactor
  baseline, exactly 4 of the golden master's 373 lines differ, and all four are
  `Conjured Mana Cake`. Its trajectory went from `6, 5, 4, 3, 1, 0` to
  `6, 4, 2, 0`.
- `update_quality` went from a single 32-line method nested 5 levels deep to a
  dispatch plus four rules, with a maximum nesting depth of 2.

## If this were production

- Composite categories (a conjured backstage pass) would need the single
  dispatch replaced with something order-independent — that is the point at
  which strategy classes start to pay for themselves.
- `Item` is a mutable bag with no validation. Given permission to change it,
  quality bounds belong there rather than in the updater.
