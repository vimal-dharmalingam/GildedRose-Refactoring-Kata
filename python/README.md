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

Replace the deeply nested conditional in `update_quality` with a short
dispatch that delegates to one named method per item category, with quality
bounds enforced in shared helpers.

```text
GildedRose.update_quality()
    -> for each item: _update_item(item)

_update_item(item)
    +-- Sulfuras            -> return immediately (no change)
    +-- Aged Brie           -> _update_aged_brie(item)
    +-- Backstage passes    -> _update_backstage_pass(item)
    +-- Conjured *          -> _update_normal_item(item, degradation_rate=2)
    +-- everything else     -> _update_normal_item(item, degradation_rate=1)

**Alternatives considered**


- *Strategy classes* — rejected. The dispatch conditional doesn't actually
  disappear; it relocates to a factory that maps item names to updater
  classes. Since `Item` can't be modified, selection still happens on the
  name string either way. For five fixed types with no runtime extension,
  the extra indirection buys little.
- *Method extraction with guard clauses* — **chosen**: a short dispatch in
  `update_quality` delegating to `_update_aged_brie`, `_update_backstage_pass`,
  `_update_normal_item`, with clamping centralised in `_increase_quality` /
  `_decrease_quality`. "Conjured degrades twice as fast" becomes a
  `degradation_rate` argument to the normal-item path.*

*Trade-off accepted:* adding a sixth item type means editing
`update_quality`, so this is weaker on open/closed than a strategy registry.
At this domain size that's a cost worth paying for the reduced indirection.
---

## Plan of Attack

1. Run the existing tests and record the starting state.
2. Fix the test setup so failures show a clear diff.
3. Save a snapshot of how the code behaves today.
4. Replace the placeholder test with tests covering every rule and boundary.
5. Refactor step by step, keeping tests green after each change.
6. Extract each item's rules into its own named method.
7. Add tests for Conjured items.
8. Implement Conjured behaviour and accept the new snapshot.
9. Run the full suite and confirm nothing else changed.
10. Update this document with the final design and results.

---

## Running the tests

Create and activate a virtual environment, then:

```
pip install -e ".[dev]"
pytest
```

Run the TextTest fixture directly, e.g. for 10 days:

```
python texttest_fixture.py 10
```
