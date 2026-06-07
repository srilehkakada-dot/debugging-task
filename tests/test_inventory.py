"""
tests/test_inventory.py — Automated tests for the fixed inventory system.

Run with:
    python tests/test_inventory.py
    pytest tests/ -v
"""

import sys
import os
import json
import unittest
import tempfile

# Put fixed/ on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "fixed"))
import inventory as inv_module


class InventoryTestCase(unittest.TestCase):
    """Base class: gives each test its own temp data file."""

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close()
        inv_module.DATAFILE = self.tmp.name
        self.inv = {}

    def tearDown(self):
        os.unlink(self.tmp.name)


# ---------------------------------------------------------------------------
# FIX 1 — save uses indent=2
# ---------------------------------------------------------------------------
class TestFix1JsonIndent(InventoryTestCase):
    def test_saved_json_is_indented(self):
        inv_module.add_item(self.inv, "apple", 5, 1.0)
        with open(inv_module.DATAFILE) as f:
            raw = f.read()
        self.assertIn("\n", raw, "JSON should be pretty-printed (multi-line)")


# ---------------------------------------------------------------------------
# FIX 2 — case-insensitive key normalisation
# ---------------------------------------------------------------------------
class TestFix2CaseNormalisation(InventoryTestCase):
    def test_uppercase_and_lowercase_are_same_item(self):
        inv_module.add_item(self.inv, "Apple", 10, 0.5)
        inv_module.add_item(self.inv, "apple", 5,  0.4)  # should be rejected
        self.assertEqual(len(self.inv), 1, "Duplicate via different case must be rejected")
        self.assertIn("apple", self.inv)

    def test_stored_key_is_lowercase(self):
        inv_module.add_item(self.inv, "MANGO", 3, 2.0)
        self.assertIn("mango", self.inv)
        self.assertNotIn("MANGO", self.inv)


# ---------------------------------------------------------------------------
# FIX 3 — validation of negative quantity / price
# ---------------------------------------------------------------------------
class TestFix3Validation(InventoryTestCase):
    def test_negative_quantity_rejected(self):
        inv_module.add_item(self.inv, "banana", -5, 1.0)
        self.assertNotIn("banana", self.inv)

    def test_negative_price_rejected(self):
        inv_module.add_item(self.inv, "banana", 5, -1.0)
        self.assertNotIn("banana", self.inv)

    def test_zero_quantity_accepted(self):
        inv_module.add_item(self.inv, "banana", 0, 1.0)
        self.assertIn("banana", self.inv)


# ---------------------------------------------------------------------------
# FIX 4 — remove is case-insensitive
# ---------------------------------------------------------------------------
class TestFix4RemoveCaseInsensitive(InventoryTestCase):
    def test_remove_with_different_case(self):
        inv_module.add_item(self.inv, "apple", 10, 0.5)
        inv_module.remove_item(self.inv, "APPLE")
        self.assertNotIn("apple", self.inv)


# ---------------------------------------------------------------------------
# FIX 5 — update_quantity is a delta, not a replacement
# ---------------------------------------------------------------------------
class TestFix5UpdateQuantityDelta(InventoryTestCase):
    def test_update_adds_to_existing(self):
        inv_module.add_item(self.inv, "apple", 10, 0.5)
        inv_module.update_quantity(self.inv, "apple", 5)
        self.assertEqual(self.inv["apple"]["quantity"], 15)

    def test_update_subtracts(self):
        inv_module.add_item(self.inv, "apple", 10, 0.5)
        inv_module.update_quantity(self.inv, "apple", -3)
        self.assertEqual(self.inv["apple"]["quantity"], 7)

    def test_update_rejects_below_zero(self):
        inv_module.add_item(self.inv, "apple", 2, 0.5)
        inv_module.update_quantity(self.inv, "apple", -10)
        self.assertEqual(self.inv["apple"]["quantity"], 2, "Quantity should be unchanged")


# ---------------------------------------------------------------------------
# FIX 6 — total value = price × quantity
# ---------------------------------------------------------------------------
class TestFix6TotalValue(InventoryTestCase):
    def test_total_value_correct(self):
        inv_module.add_item(self.inv, "apple",  10, 0.50)  # 5.00
        inv_module.add_item(self.inv, "banana",  4, 1.25)  # 5.00
        self.assertAlmostEqual(inv_module.get_total_value(self.inv), 10.0)

    def test_total_value_empty(self):
        self.assertEqual(inv_module.get_total_value(self.inv), 0)


# ---------------------------------------------------------------------------
# FIX 7 — case-insensitive search
# ---------------------------------------------------------------------------
class TestFix7SearchCaseInsensitive(InventoryTestCase):
    def test_search_uppercase_keyword(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        results = inv_module.search_item(self.inv, "APPLE")
        self.assertIn("apple", results)

    def test_search_partial(self):
        inv_module.add_item(self.inv, "pineapple", 5, 2.0)
        results = inv_module.search_item(self.inv, "apple")
        self.assertIn("pineapple", results)

    def test_search_no_match(self):
        inv_module.add_item(self.inv, "mango", 5, 2.0)
        self.assertEqual(inv_module.search_item(self.inv, "xyz"), [])


# ---------------------------------------------------------------------------
# FIX 8 — list_low_stock returns items BELOW threshold
# ---------------------------------------------------------------------------
class TestFix8LowStock(InventoryTestCase):
    def test_items_below_threshold_returned(self):
        inv_module.add_item(self.inv, "apple",  2, 0.5)   # low
        inv_module.add_item(self.inv, "banana", 10, 1.0)  # not low
        low = inv_module.list_low_stock(self.inv, threshold=5)
        names = [i[0] for i in low]
        self.assertIn("apple", names)
        self.assertNotIn("banana", names)

    def test_item_at_threshold_not_returned(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        low = inv_module.list_low_stock(self.inv, threshold=5)
        self.assertEqual(low, [], "Item exactly at threshold should not be low-stock")


# ---------------------------------------------------------------------------
# FIX 9 — generate_report does not crash
# ---------------------------------------------------------------------------
class TestFix9GenerateReport(InventoryTestCase):
    def test_report_does_not_raise(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        try:
            inv_module.generate_report(self.inv)
        except TypeError as e:
            self.fail(f"generate_report raised TypeError: {e}")


# ---------------------------------------------------------------------------
# FIX 10 — apply_discount uses correct formula
# ---------------------------------------------------------------------------
class TestFix10Discount(InventoryTestCase):
    def test_10_percent_discount(self):
        inv_module.add_item(self.inv, "apple", 10, 1.00)
        inv_module.apply_discount(self.inv, "apple", 10)
        self.assertAlmostEqual(self.inv["apple"]["price"], 0.90)

    def test_50_percent_discount(self):
        inv_module.add_item(self.inv, "apple", 10, 2.00)
        inv_module.apply_discount(self.inv, "apple", 50)
        self.assertAlmostEqual(self.inv["apple"]["price"], 1.00)

    def test_invalid_discount_rejected(self):
        inv_module.add_item(self.inv, "apple", 10, 1.00)
        inv_module.apply_discount(self.inv, "apple", 0)
        self.assertAlmostEqual(self.inv["apple"]["price"], 1.00, msg="Price should not change")

    def test_over_100_discount_rejected(self):
        inv_module.add_item(self.inv, "apple", 10, 1.00)
        inv_module.apply_discount(self.inv, "apple", 150)
        self.assertAlmostEqual(self.inv["apple"]["price"], 1.00)


# ---------------------------------------------------------------------------
# FIX 11 — export_report writes correctly
# ---------------------------------------------------------------------------
class TestFix11ExportReport(InventoryTestCase):
    def test_export_creates_file_with_content(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        out = self.tmp.name + "_report.txt"
        inv_module.export_report(self.inv, out)
        self.assertTrue(os.path.exists(out))
        with open(out) as f:
            content = f.read()
        self.assertIn("apple", content)
        self.assertIn("Total Value", content)
        os.unlink(out)


# ---------------------------------------------------------------------------
# FIX 12 — calculate_reorder triggers when stock is LOW
# ---------------------------------------------------------------------------
class TestFix12Reorder(InventoryTestCase):
    def test_orders_when_at_or_below_reorder_point(self):
        inv_module.add_item(self.inv, "apple", 3, 0.5)
        qty = inv_module.calculate_reorder(self.inv, "apple", reorder_point=5, order_qty=50)
        self.assertEqual(qty, 50)

    def test_no_order_when_above_reorder_point(self):
        inv_module.add_item(self.inv, "apple", 10, 0.5)
        qty = inv_module.calculate_reorder(self.inv, "apple", reorder_point=5, order_qty=50)
        self.assertEqual(qty, 0)

    def test_unknown_item_returns_none(self):
        self.assertIsNone(inv_module.calculate_reorder(self.inv, "ghost", 5, 50))


# ---------------------------------------------------------------------------
# FIX 13 — bulk_add persists data
# ---------------------------------------------------------------------------
class TestFix13BulkAdd(InventoryTestCase):
    def test_bulk_add_persists(self):
        items = [
            {"name": "grape",  "quantity": 20, "price": 3.0},
            {"name": "papaya", "quantity":  5, "price": 1.5},
        ]
        inv_module.bulk_add(self.inv, items)
        # Load fresh from disk to verify persistence
        loaded = inv_module.load_inventory()
        self.assertIn("grape",  loaded)
        self.assertIn("papaya", loaded)

    def test_bulk_add_skips_invalid(self):
        items = [
            {"name": "good",  "quantity":  5, "price": 1.0},
            {"name": "bad",   "quantity": -1, "price": 1.0},
        ]
        inv_module.bulk_add(self.inv, items)
        self.assertIn("good", self.inv)
        self.assertNotIn("bad", self.inv)


# ---------------------------------------------------------------------------
# FIX 14 — get_most_valuable uses price × quantity
# ---------------------------------------------------------------------------
class TestFix14MostValuable(InventoryTestCase):
    def test_most_valuable_by_total_value(self):
        inv_module.add_item(self.inv, "apple",  100, 0.10)  # total = 10
        inv_module.add_item(self.inv, "mango",    2, 9.00)  # total = 18
        name, _ = inv_module.get_most_valuable(self.inv)
        self.assertEqual(name, "mango")

    def test_empty_inventory_returns_none(self):
        self.assertIsNone(inv_module.get_most_valuable(self.inv))


# ---------------------------------------------------------------------------
# FIX 15 — delete_all clears the caller's dict
# ---------------------------------------------------------------------------
class TestFix15DeleteAll(InventoryTestCase):
    def test_caller_dict_is_empty_after_delete(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        inv_module.delete_all(self.inv)
        self.assertEqual(len(self.inv), 0, "Caller's dict must be empty after delete_all")

    def test_persisted_file_is_empty_after_delete(self):
        inv_module.add_item(self.inv, "apple", 5, 0.5)
        inv_module.delete_all(self.inv)
        loaded = inv_module.load_inventory()
        self.assertEqual(loaded, {})


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    loader = unittest.TestLoader()
    suite  = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
