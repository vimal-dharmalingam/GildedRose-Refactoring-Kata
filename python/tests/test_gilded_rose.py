"""Characterization tests for the legacy GildedRose.update_quality().

These record what the code does *today*, not what the specification says it
ought to do. They exist so that the refactoring which follows can be shown to
change nothing.

The two Conjured cases are the deliberate exception. They pin the current,
incorrect behaviour so that implementing the feature produces a visible and
intentional failure rather than a silent one.
"""
import pytest

from gilded_rose import GildedRose, Item

NORMAL = "+5 Dexterity Vest"
AGED_BRIE = "Aged Brie"
BACKSTAGE = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED = "Conjured Mana Cake"


def after_one_day(name: str, sell_in: int, quality: int) -> tuple[int, int]:
    """Advance one day and return the resulting (sell_in, quality)."""
    item = Item(name, sell_in, quality)
    GildedRose([item]).update_quality()
    return item.sell_in, item.quality


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (10, 20, (9, 19)),
        (0, 10, (-1, 8)),
        (-5, 10, (-6, 8)),
        (5, 0, (4, 0)),
        (0, 1, (-1, 0)),
    ],
    ids=[
        "degrades by 1 before the sell-by date",
        "degrades by 2 on the sell-by date",
        "degrades by 2 after the sell-by date",
        "quality never falls below zero",
        "a doubled decrease still stops at zero",
    ],
)
def test_normal_item(sell_in, quality, expected):
    assert after_one_day(NORMAL, sell_in, quality) == expected


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (2, 0, (1, 1)),
        (0, 10, (-1, 12)),
        (-1, 10, (-2, 12)),
        (5, 50, (4, 50)),
        (0, 49, (-1, 50)),
    ],
    ids=[
        "improves by 1 before the sell-by date",
        "improves by 2 on the sell-by date",
        "improves by 2 after the sell-by date",
        "quality never rises above fifty",
        "a doubled increase is truncated by the cap",
    ],
)
def test_aged_brie(sell_in, quality, expected):
    assert after_one_day(AGED_BRIE, sell_in, quality) == expected


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (15, 20, (14, 21)),
        (11, 20, (10, 21)),
        (10, 20, (9, 22)),
        (6, 20, (5, 22)),
        (5, 20, (4, 23)),
        (1, 20, (0, 23)),
        (0, 23, (-1, 0)),
        (5, 49, (4, 50)),
    ],
    ids=[
        "improves by 1 with many days remaining",
        "improves by 1 at eleven days",
        "improves by 2 at ten days",
        "improves by 2 at six days",
        "improves by 3 at five days",
        "improves by 3 on the final day",
        "is worthless once the concert has passed",
        "a tripled increase is truncated by the cap",
    ],
)
def test_backstage_pass(sell_in, quality, expected):
    assert after_one_day(BACKSTAGE, sell_in, quality) == expected


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (0, 80, (0, 80)),
        (-1, 80, (-1, 80)),
        (5, 80, (5, 80)),
    ],
    ids=[
        "is unchanged on the sell-by date",
        "is unchanged after the sell-by date",
        "never decrements sell_in",
    ],
)
def test_sulfuras(sell_in, quality, expected):
    assert after_one_day(SULFURAS, sell_in, quality) == expected


@pytest.mark.parametrize(
    "sell_in, quality, expected",
    [
        (3, 6, (2, 5)),
        (0, 6, (-1, 4)),
    ],
    ids=[
        "currently degrades by 1, not 2, before the sell-by date",
        "currently degrades by 2, not 4, after the sell-by date",
    ],
)
def test_conjured_item_legacy_behaviour(sell_in, quality, expected):
    """Pins the known-incorrect behaviour. These flip when the feature lands."""
    assert after_one_day(CONJURED, sell_in, quality) == expected


def test_quality_above_the_cap_is_left_alone():
    """Bounds are enforced on change, not on input (see README assumption 4)."""
    assert after_one_day(AGED_BRIE, 5, 60) == (4, 60)


def test_unrecognised_names_follow_the_normal_rules():
    assert after_one_day("Elixir of the Mongoose", 5, 10) == (4, 9)


def test_every_item_in_the_list_is_updated():
    items = [
        Item(NORMAL, 10, 20),
        Item(AGED_BRIE, 2, 0),
        Item(SULFURAS, 0, 80),
        Item(BACKSTAGE, 15, 20),
    ]

    GildedRose(items).update_quality()

    assert [(i.sell_in, i.quality) for i in items] == [
        (9, 19),
        (1, 1),
        (0, 80),
        (14, 21),
    ]
