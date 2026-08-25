# Gilded Rose — Refactoring & Conjured Items

## Objective

Add support for **Conjured** items and refactor the legacy `update_quality`
implementation without changing any existing behaviour.

Approach: establish a test safety net first, refactor in small reversible
steps, then add the new feature test-first.

---

## Requirements

All `SellIn` values below refer to the value **at the start of the day**,
before the daily decrement.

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

`SellIn` decreases by 1 each day for every item **except Sulfuras**.

### Global constraints

- Quality never drops below 0.
- Quality never exceeds 50 — except Sulfuras, which is fixed at 80.
- Sulfuras never changes `Quality` or `SellIn`.
- The `Item` class must not be modified.

---

## Assumptions & Decisions

| # | Question | Decision |
|---|----------|----------|
| 1 | Match Conjured by exact name or prefix? | **Prefix** `"Conjured"` — the spec describes a category, not one product. |
| 2 | Can categories compose, e.g. `"Conjured Aged Brie"`? | **No.** Single-category dispatch; out of scope. |
| 3 | Does the 50 cap apply to Sulfuras (quality 80)? | **No.** Legendary items are exempt. |
| 4 | Items arriving with quality already above 50? | Preserve legacy behaviour: bounds are enforced on change, not on input. |
| 5 | Backstage after the concert | Set to `0`, not decremented. |

---

## Design Approach

Replace the name-based conditional in `update_quality` with a small set of
strategy classes, selected by a factory.

```text
GildedRose.update_quality()
    -> updater_for(item).update(item)

ItemUpdater (base: bounds, sell_in decrement)
    +-- NormalUpdater          (degradation_rate = 1)
    +-- ConjuredUpdater        (degradation_rate = 2)
    +-- AgedBrieUpdater
    +-- BackstagePassUpdater
    +-- SulfurasUpdater        (no-op)
```

**Alternatives considered**

- *Method extraction* — rejected: keeps the name-based `if/elif` inside
  `update_quality`, so the class still knows every item type (violates
  open/closed).
- *Rule engine / config-driven rules* — rejected as disproportionate to a
  five-type domain.
- *Strategy classes* — **chosen**: removes the conditional, isolates each
  rule, and lets "Conjured degrades twice as fast" be stated directly as
  `ConjuredUpdater(NormalUpdater)` with `degradation_rate = 2`.
---

## Plan of Attack

1. Run the existing tests and record the starting state.
2. Fix the test setup so failures show a clear diff.
3. Save a snapshot of how the code behaves today.
4. Replace the placeholder test with tests covering every rule and boundary.
5. Refactor step by step, keeping tests green after each change.
6. Move each item's rules into its own strategy class.
7. Add tests for Conjured items.
8. Implement Conjured behaviour and accept the new snapshot.
9. Run the full suite and confirm nothing else changed.
10. Update this document with the final design and results.

---

## Running the tests

Create and activate a virtual environment, then:

```
pip install -r requirements.txt
pytest
```

Run the TextTest fixture directly, e.g. for 10 days:

```
python texttest_fixture.py 10
```
