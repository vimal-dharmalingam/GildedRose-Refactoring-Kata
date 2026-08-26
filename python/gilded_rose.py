# -*- coding: utf-8 -*-

MIN_QUALITY = 0
MAX_QUALITY = 50


class GildedRose(object):

    def __init__(self, items):
        self.items = items

    def update_quality(self):
        for item in self.items:
            self._update_item(item)

    def _update_item(self, item):
        if item.name != "Aged Brie" and item.name != "Backstage passes to a TAFKAL80ETC concert":
            if item.name != "Sulfuras, Hand of Ragnaros":
                self._decrease_quality(item)
        else:
            self._increase_quality(item)
            if item.name == "Backstage passes to a TAFKAL80ETC concert":
                if item.sell_in < 11:
                    self._increase_quality(item)
                if item.sell_in < 6:
                    self._increase_quality(item)
        if item.name != "Sulfuras, Hand of Ragnaros":
            item.sell_in = item.sell_in - 1
        if item.sell_in < 0:
            if item.name != "Aged Brie":
                if item.name != "Backstage passes to a TAFKAL80ETC concert":
                    if item.name != "Sulfuras, Hand of Ragnaros":
                        self._decrease_quality(item)
                else:
                    item.quality = item.quality - item.quality
            else:
                self._increase_quality(item)

    @staticmethod
    def _increase_quality(item):
        if item.quality < MAX_QUALITY:
            item.quality = item.quality + 1

    @staticmethod
    def _decrease_quality(item):
        if item.quality > MIN_QUALITY:
            item.quality = item.quality - 1


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
