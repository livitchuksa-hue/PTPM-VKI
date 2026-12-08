import sys
import os
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.converter import Converter


class TestConverterHighRange(unittest.TestCase):
    """x >= 100.7 -> 1000"""

    def test_exact_lower_boundary_returns_1000(self):
        self.assertEqual(Converter.do(100.7), 1000)

    def test_value_above_boundary_returns_1000(self):
        self.assertEqual(Converter.do(100.8), 1000)

    def test_large_value_returns_1000(self):
        self.assertEqual(Converter.do(9999.9), 1000)


class TestConverterPositiveRange(unittest.TestCase):
    """0 < x < 100.7 -> int(x)"""

    def test_value_just_below_high_boundary(self):
        self.assertEqual(Converter.do(100.6), 100)

    def test_integer_part_is_truncated(self):
        self.assertEqual(Converter.do(65.7), 65)

    def test_small_positive_value(self):
        self.assertEqual(Converter.do(0.5), 0)

    def test_positive_value_with_fraction(self):
        self.assertEqual(Converter.do(42.9), 42)


class TestConverterZero(unittest.TestCase):
    """x == 0.0 -> ValueError"""

    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0.0)

    def test_zero_int_equivalent_raises_value_error(self):
        with self.assertRaises(ValueError):
            Converter.do(0)


class TestConverterNegativeNearZeroRange(unittest.TestCase):
    """-30.4 <= x < 0 -> int(x) - 5"""

    def test_exact_lower_boundary(self):
        self.assertEqual(Converter.do(-30.4), -35)

    def test_small_negative_value(self):
        self.assertEqual(Converter.do(-0.5), -5)

    def test_negative_value_truncates_toward_zero(self):
        self.assertEqual(Converter.do(-5.7), -10)

    def test_value_just_above_lower_boundary(self):
        self.assertEqual(Converter.do(-30.3), -35)


class TestConverterVeryNegativeRange(unittest.TestCase):
    """x <= -30.5 -> -2000"""

    def test_exact_upper_boundary_returns_minus_2000(self):
        self.assertEqual(Converter.do(-30.5), -2000)

    def test_value_below_boundary_returns_minus_2000(self):
        self.assertEqual(Converter.do(-30.6), -2000)

    def test_large_negative_value_returns_minus_2000(self):
        self.assertEqual(Converter.do(-94.5), -2000)


if __name__ == "__main__":
    unittest.main()
