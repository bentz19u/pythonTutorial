import unittest
from typing import List, Optional
from enum import Enum


class ItemType(Enum):
    CATEGORY = "category"
    PRODUCT = 'product'
    PART = 'part'


class InventoryItem:
    def __init__(self, id: str, category: ItemType, name: str, price: float, linked_ids: List[str] = None):
        self.id = id
        self.category = category
        self.name = name
        self.price = float(price) if price else 0.0
        self.linked_ids = linked_ids if linked_ids else []
        self.children: List["InventoryItem"] = []
        self.parent: Optional["InventoryItem"] = None

    def __repr__(self):
        return "<InventoryItem {}: {}, {}, {}>".format(self.id, self.category, self.name, self.price)


class InventoryParser:
    def __init__(self):
        self.items = {}

    def parse_inventory(self, samples: List[str]) -> None:
        for item in samples:
            data = [item.strip() for item in item.split(',')]
            if not self.__is_valid_item(data):
                continue

            id = data[0]
            category = data[1]
            name = data[2]
            price = data[3]
            linked_ids = data[4:] if len(data) > 4 else []
            inventory_item = InventoryItem(id, ItemType(category), name, float(price), linked_ids)
            self.items[id] = inventory_item

    def build_tree(self):
        for id, item in self.items.items():
            for linked_item in item.linked_ids:
                if linked_item in self.items:
                    children = self.items[linked_item]
                    item.children.append(children)
                    children.parent = item

    def get_total_price(self) -> float:
        total = 0.0
        for item in self.items.values():
            total += item.price
        return total

    def get_subtree_price(self, searched_id: str) -> float:
        if searched_id not in self.items:
            return 0.0

        total = 0.0
        searched = set()

        def recursive(inventory_item: InventoryItem) -> None:
            if inventory_item.id in searched:
                return

            nonlocal total
            total += inventory_item.price
            searched.add(inventory_item.id)

            for children in inventory_item.children:
                recursive(children)

        recursive(self.items[searched_id])
        return total

    def __is_valid_item(self, data: List[str]) -> bool:
        if len(data) < 4:
            return False

        try:
            ItemType(data[1])
        except ValueError:
            print(f"{data[0]} wrong category {data[1]}")
            return False

        try:
            float(data[3])
        except ValueError:
            print(f"{data[0]} has a wrongly price format: {data[3]}")
            return False

        return True


class TestInventoryParser(unittest.TestCase):
    def test(self):
        samples = [
            '1, category, electronics, 0.00, 2, 3, 4, 5',
            '2, product  , laptop, 9.99, 3',  # recursive link
            '3,   product, keyboard, 5.99, 4',
            '4, product, otherProduct, sad',
            '5, not a category, otherProduct, 5.99',
            '10, category, accessories, 0.00, 11, 12',
            '11, product, mouse, 8.99',
            '12, product, cable, 2.00'
        ]

        inventory_parser = InventoryParser()
        inventory_parser.parse_inventory(samples)
        self.assertEqual(6, len(inventory_parser.items))

        inventory_parser.build_tree()
        self.assertEqual(2, len(inventory_parser.items['1'].children))
        self.assertEqual(2, len(inventory_parser.items['10'].children))

        self.assertEqual(26.97, inventory_parser.get_total_price())
        self.assertEqual(15.98, inventory_parser.get_subtree_price('1'))


if __name__ == '__main__':
    unittest.main()
