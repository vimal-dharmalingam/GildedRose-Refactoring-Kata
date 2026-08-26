# -*- coding: utf-8 -*-

AGED_BRIE = "Aged Brie"
BACKSTAGE_PASS = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED_PREFIX = "Conjured"

MIN_QUALITY = 0
MAX_QUALITY = 50


class GildedRose(object):

    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            self._update_item(item)

    def _update_item(self, item):
        if item.name == SULFURAS:
            return

        if item.name == AGED_BRIE:
            self._update_aged_brie(item)
            return

        if item.name == BACKSTAGE_PASS:
            self._update_backstage_pass(item)
            return

        if item.name.startswith(CONJURED_PREFIX):
            self._update_normal_item(item, degradation_rate=2)
            return

        self._update_normal_item(item)

    def _update_normal_item(self, item, degradation_rate=1):
        self._decrease_quality(item, degradation_rate)
        item.sell_in = item.sell_in - 1
        if item.sell_in < 0:
            self._decrease_quality(item, degradation_rate)

    def _update_aged_brie(self, item):
        self._increase_quality(item)
        item.sell_in = item.sell_in - 1
        if item.sell_in < 0:
            self._increase_quality(item)

    def _update_backstage_pass(self, item):
        self._increase_quality(item)
        if item.sell_in < 11:
            self._increase_quality(item)
        if item.sell_in < 6:
            self._increase_quality(item)
        item.sell_in = item.sell_in - 1
        if item.sell_in < 0:
            item.quality = MIN_QUALITY

    @staticmethod
    def _increase_quality(item):
        if item.quality < MAX_QUALITY:
            item.quality = item.quality + 1

    @staticmethod
    def _decrease_quality(item, amount=1):
        for _ in range(amount):
            if item.quality > MIN_QUALITY:
                item.quality = item.quality - 1


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
