import unittest
from typing import List
from enum import Enum


class TypeEnum(Enum):
    CATEGORY = 'category'
    PRODUCT = 'product'
    PART = 'part'


class InventoryParser:
    def __init__(self):
        self.items = {}

    def parse_inventory(self, data: List[str]):
        return


class TestInventoryParse(unittest.TestCase):
    def test(self):
        self.assertEqual(1, 1)

        try:
            print(TypeEnum('toto'))
        except ValueError:
            print('failed')

        try:
            print(TypeEnum('category'))
        except ValueError:
            print('failed')


if __name__ == '__main__':
    unittest.main()
