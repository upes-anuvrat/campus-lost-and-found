import os
import sys
import unittest

# Allow importing main.py from the project root when unittest is run there.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import calculate_match_score, extract_keywords


class MatchingTests(unittest.TestCase):
    def test_all_three_conditions_match(self):
        lost = {
            "category": "Wallet",
            "location": "Library",
            "description": "Black leather wallet with student ID"
        }
        found = {
            "category": "wallet",
            "location": "library",
            "description": "Black leather wallet found near library"
        }
        self.assertEqual(calculate_match_score(lost, found), 100)

    def test_category_and_location_match(self):
        lost = {"category": "Bottle", "location": "Block A",
                "description": "blue steel bottle"}
        found = {"category": "Bottle", "location": "Block A",
                 "description": "red plastic container"}
        self.assertEqual(calculate_match_score(lost, found), 70)

    def test_category_only_is_below_threshold(self):
        lost = {"category": "Wallet", "location": "Library",
                "description": "black leather"}
        found = {"category": "Wallet", "location": "Cafeteria",
                 "description": "blue plastic"}
        self.assertEqual(calculate_match_score(lost, found), 40)

    def test_no_matching_conditions(self):
        lost = {"category": "Wallet", "location": "Library",
                "description": "black leather"}
        found = {"category": "Bottle", "location": "Cafeteria",
                 "description": "blue plastic"}
        self.assertEqual(calculate_match_score(lost, found), 0)

    def test_common_keyword_extraction(self):
        self.assertEqual(extract_keywords("The black wallet with ID"),
                         {"black", "wallet", "id"})


if __name__ == "__main__":
    unittest.main()
