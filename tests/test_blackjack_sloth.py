import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import blackjack_sloth as bj  # noqa: E402


class TestHiLo(unittest.TestCase):
    def test_low_cards_plus_one(self):
        for card in ("2", "3", "4", "5", "6"):
            self.assertEqual(bj.hi_lo_value(card), 1, card)

    def test_middle_cards_zero(self):
        for card in ("7", "8", "9"):
            self.assertEqual(bj.hi_lo_value(card), 0, card)

    def test_high_cards_minus_one(self):
        for card in ("10", "J", "Q", "K", "A"):
            self.assertEqual(bj.hi_lo_value(card), -1, card)

    def test_case_and_numeric_input(self):
        self.assertEqual(bj.hi_lo_value("k"), -1)
        self.assertEqual(bj.hi_lo_value(5), 1)
        self.assertEqual(bj.hi_lo_value(11), -1)


class TestTrueCount(unittest.TestCase):
    def test_even_division(self):
        self.assertEqual(bj.true_count(6, 3), 2.0)

    def test_negative_count(self):
        self.assertAlmostEqual(bj.true_count(-4, 2), -2.0)

    def test_decks_floor_at_half(self):
        self.assertEqual(bj.true_count(2, 0), 4.0)
        self.assertEqual(bj.true_count(2, 0.1), 4.0)
        self.assertEqual(bj.true_count(2, 0.5), 4.0)

    def test_fractional_decks(self):
        self.assertAlmostEqual(bj.true_count(3, 1.5), 2.0)


class TestBasicStrategy(unittest.TestCase):
    def test_hard_cells(self):
        self.assertEqual(bj.basic_strategy(["10", "6"], "10"), "hit")
        self.assertEqual(bj.basic_strategy(["6", "5"], "6"), "double")
        self.assertEqual(bj.basic_strategy(["10", "2"], "4"), "stand")
        self.assertEqual(bj.basic_strategy(["10", "2"], "2"), "hit")

    def test_pair_cells(self):
        self.assertEqual(bj.basic_strategy(["8", "8"], "10"), "split")
        self.assertEqual(bj.basic_strategy(["A", "A"], "7"), "split")
        self.assertEqual(bj.basic_strategy(["10", "10"], "6"), "stand")

    def test_soft_cells(self):
        self.assertEqual(bj.basic_strategy(["A", "7"], "9"), "hit")
        self.assertEqual(bj.basic_strategy(["A", "7"], "2"), "stand")

    def test_other_common_cells(self):
        self.assertEqual(bj.basic_strategy(["A", "7"], "5"), "double")
        self.assertEqual(bj.basic_strategy(["A", "6"], "2"), "hit")
        self.assertEqual(bj.basic_strategy(["A", "8"], "A"), "stand")
        self.assertEqual(bj.basic_strategy(["9", "9"], "7"), "stand")
        self.assertEqual(bj.basic_strategy(["9", "9"], "8"), "split")
        self.assertEqual(bj.basic_strategy(["5", "5"], "6"), "double")
        self.assertEqual(bj.basic_strategy(["2", "2"], "3"), "split")
        self.assertEqual(bj.basic_strategy(["7", "7"], "8"), "hit")


class TestSimulate(unittest.TestCase):
    def test_simulation_result_bounds(self):
        result = bj.simulate(20000, seed=1)
        self.assertEqual(result["hands"], 20000)
        self.assertGreaterEqual(
            result["wins"] + result["losses"] + result["pushes"],
            result["hands"],
        )
        self.assertGreaterEqual(result["net_per_hand"], -0.03)
        self.assertLessEqual(result["net_per_hand"], 0.01)

    def test_fixed_seed_is_reproducible(self):
        self.assertEqual(bj.simulate(500, seed=7), bj.simulate(500, seed=7))


if __name__ == "__main__":
    unittest.main()
