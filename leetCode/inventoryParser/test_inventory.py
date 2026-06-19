import unittest
from typing import List


# --- THE CODE ---
class InventoryItem:
    def __init__(self, id, type, name, price, linked_ids=None):
        self.id = id
        self.type = type.upper()
        self.name = name
        self.price = float(price) if price else 0.0
        self.linked_ids = linked_ids or []
        self.children: List[InventoryItem] = []
        self.parent: List[InventoryItem] = []

    def __repr__(self):
        return "<InventoryItem {}: {}, {}, {}>\n".format(self.id, self.type, self.name, self.price)


class InventoryManager:
    def __init__(self):
        self.all_items = {}

    def parse_stream(self, stream):
        for item in stream:
            data = [p.strip() for p in item.split(',')]
            data_id = data[0]
            data_type = data[1]
            name = data[2]
            price = data[3]
            linked_ids = data[4:] if len(data) > 4 else []

            inventory_item = InventoryItem(data_id, data_type, name, price, linked_ids)
            self.all_items[data_id] = inventory_item

    def build_tree(self):
        for item in self.all_items.values():
            for linked_id in item.linked_ids:
                if linked_id in self.all_items:
                    item.children.append(self.all_items[linked_id])
                    self.all_items[linked_id].parent.append(item)

    def get_total_price(self) -> float:
        total_price = 0.0
        for itemId, values in self.all_items.items():
            total_price += values.price

        return total_price

    def get_subtree_price(self, search_id: str) -> float:
        if search_id not in self.all_items:
            return 0.0

        searched = set()

        def recurse(item: InventoryItem) -> float:
            if item.id in searched:
                return 0.0

            total_price = float(item.price)
            searched.add(item.id)

            for children in item.children:
                total_price += recurse(children)

            return total_price

        return recurse(self.all_items[search_id])

    def get_breadcrumbs(self, search_id: str) -> List[str]:
        if search_id not in self.all_items:
            return []

        searched = set()

        def recurse(item: InventoryItem) -> List[str]:
            if item.id in searched:
                return []

            result = []
            searched.add(item.id)
            for parent in item.parent:
                result += recurse(parent)

            result += [item.name]
            return result

        return recurse(self.all_items[search_id])


class TestInventoryParser(unittest.TestCase):
    def test_basic_hierarchy(self):
        # Example Input: ID, Type, Name, Price, ChildrenIDs...
        stream = [
            "1, CATEGORY, Electronics, 0.00, 4, 5",
            "4, PRODUCT, Laptop, 10.95, 10",
            "5, PRODUCT, Tablet, 12.00, 4",  # Circular reference: 5 -> 4 -> 5
            "10, PART, Battery, 2.00",
            "11, PRODUCT, Orphan Item, 5.00",
            "2, CATEGORY, Accessories, 0.00, 3",
            "3, PRODUCT, Mouse, 2.50, 99"  # 99 does not exist in the stream
        ]

        manager = InventoryManager()
        manager.parse_stream(stream)
        manager.build_tree()

        # Test 1: Check if all items exist
        self.assertEqual(len(manager.all_items), 7)

        # Test 2: Check hierarchy (Electronics should have 2 children)
        electronics = manager.all_items["1"]

        self.assertEqual(len(electronics.children), 2)
        self.assertEqual(electronics.children[0].name, "Laptop")

        # Test 3: Edge Case - Price check
        self.assertEqual(manager.all_items["4"].price, 10.95)

        # Test A: ID "10" should be a child of "4"
        laptop = manager.all_items["4"]
        self.assertEqual(len(laptop.children), 1)
        self.assertEqual(laptop.children[0].id, "10")

        # Test B: Sub-tree price for Electronics (ID "1")
        # Calculation: 1(0) + 4(10.95) + 5(12.00) + 10(2.00) = 24.95
        # Note: Item 4 and 5 should only be counted ONCE.
        electronics_price = manager.get_subtree_price("1")
        self.assertEqual(electronics_price, 24.95)

        battery_breadcrumbs = manager.get_breadcrumbs("10")
        self.assertEqual(battery_breadcrumbs, ['Electronics', 'Tablet', 'Laptop', 'Battery'])

        print(manager.get_breadcrumbs('10'))


if __name__ == "__main__":
    unittest.main()
