"""
test_utils.py - Unit tests for utility functions.
"""

import unittest
from tic_tac_toe.utils import index_to_grid, validate_player_names


class TestUtils(unittest.TestCase):

    def test_index_to_grid(self):
        # Index range 0-8 maps to (1,1) up to (3,3)
        self.assertEqual(index_to_grid(0), (1, 1))
        self.assertEqual(index_to_grid(1), (1, 2))
        self.assertEqual(index_to_grid(2), (1, 3))
        self.assertEqual(index_to_grid(3), (2, 1))
        self.assertEqual(index_to_grid(4), (2, 2))
        self.assertEqual(index_to_grid(5), (2, 3))
        self.assertEqual(index_to_grid(6), (3, 1))
        self.assertEqual(index_to_grid(7), (3, 2))
        self.assertEqual(index_to_grid(8), (3, 3))

    def test_validate_player_names_success(self):
        valid, msg = validate_player_names("Alice", "Bob")
        self.assertTrue(valid)
        self.assertEqual(msg, "")

    def test_validate_player_names_empty(self):
        valid, msg = validate_player_names("  ", "Bob")
        self.assertFalse(valid)
        self.assertIn("cannot be empty", msg)

    def test_validate_player_names_duplicate(self):
        valid, msg = validate_player_names("Alice", "alice")
        self.assertFalse(valid)
        self.assertIn("must be unique", msg)

    def test_validate_player_names_too_long(self):
        valid, msg = validate_player_names("VeryLongNameIndeed123", "Bob")
        self.assertFalse(valid)
        self.assertIn("15 characters or less", msg)


if __name__ == '__main__':
    unittest.main()
