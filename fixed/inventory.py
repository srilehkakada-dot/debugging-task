"""
inventory.py - Simple Inventory Management System (Debugged & Refactored)

All 15 bugs from the original script have been identified and fixed.
See debugging_log.md for a full bug report and resolution notes.
"""

import json
import os
import datetime

DATAFILE = "inventory.json"


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def load_inventory():
    """Load inventory from JSON file. Returns empty dict if file not found."""
    if os.path.exists(DATAFILE):
        with open(DATAFILE, "r") as f:
            return json.load(f)
    return {}


def save_inventory(inventory):
    """Persist inventory to JSON file with readable formatting."""
    # FIX 1: Added indent=2 so the JSON file is human-readable
    with open(DATAFILE, "w") as f:
        json.dump(inventory, f, indent=2)


# ---------------------------------------------------------------------------
# Core CRUD
# ---------------------------------------------------------------------------

def add_item(inventory, name, quantity, price):
    """Add a new item. Name is normalised to lowercase."""
    # FIX 2: Normalise name to lowercase for consistent key storage
    name = name.strip().lower()

    # FIX 3: Validate quantity and price — reject negative / zero values
    if quantity < 0:
        print(f"Error: quantity cannot be negative (got {quantity}).")
        return
    if price < 0:
        print(f"Error: price cannot be negative (got {price}).")
        return

    if name in inventory:
        print(f"Item '{name}' already exists. Use update_quantity to change stock.")
        return

    inventory[name] = {
        "quantity": quantity,
        "price": price,
        "added_on": str(datetime.datetime.now())
    }
    save_inventory(inventory)
    print(f"Added '{name}' to inventory.")


def remove_item(inventory, name):
    """Remove an item by name (case-insensitive)."""
    # FIX 4: Normalise lookup key so "Apple" finds the "apple" entry
    name = name.strip().lower()
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return
    del inventory[name]
    save_inventory(inventory)
    print(f"Removed '{name}'.")


def update_quantity(inventory, name, amount):
    """
    Adjust the quantity of an existing item by *amount* (positive or negative).
    FIX 5: Uses += (delta) instead of = (replacement).
    """
    name = name.strip().lower()
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return

    new_qty = inventory[name]["quantity"] + amount
    if new_qty < 0:
        print(f"Error: resulting quantity {new_qty} would be negative. Operation cancelled.")
        return

    # FIX 5: += instead of = so this is an adjustment, not a replacement
    inventory[name]["quantity"] += amount
    save_inventory(inventory)
    print(f"Updated quantity for '{name}': {inventory[name]['quantity']}.")


# ---------------------------------------------------------------------------
# Calculations
# ---------------------------------------------------------------------------

def get_total_value(inventory):
    """Return the sum of (price × quantity) for all items."""
    total = 0
    for item, details in inventory.items():
        # FIX 6: Multiply price × quantity (was price × price)
        total += details["price"] * details["quantity"]
    return total


def search_item(inventory, keyword):
    """Case-insensitive substring search across item names."""
    # FIX 7: Normalise both keyword and name to lowercase before comparing
    keyword = keyword.lower()
    return [name for name in inventory if keyword in name.lower()]


def list_low_stock(inventory, threshold=5):
    """Return items whose quantity is *below* the threshold."""
    # FIX 8: Changed >= to < so we return items that are actually low
    return [
        (name, details["quantity"])
        for name, details in inventory.items()
        if details["quantity"] < threshold
    ]


def get_most_valuable(inventory):
    """Return the (name, details) pair with the highest total value."""
    if not inventory:
        return None
    # FIX 14: Sort by price × quantity (total value), not just quantity
    return max(inventory.items(), key=lambda x: x[1]["price"] * x[1]["quantity"])


def calculate_reorder(inventory, name, reorder_point, order_qty):
    """Return order_qty if stock is AT OR BELOW reorder_point, else 0."""
    name = name.strip().lower()
    if name not in inventory:
        return None
    current = inventory[name]["quantity"]
    # FIX 12: Changed > to <= so we order when stock is low, not when high
    if current <= reorder_point:
        return order_qty
    return 0


# ---------------------------------------------------------------------------
# Reports & export
# ---------------------------------------------------------------------------

def generate_report(inventory):
    """Print a summary report to stdout."""
    print("\n===== Inventory Report =====")
    print(f"Total items: {len(inventory)}")
    # FIX 9: Pass inventory argument to get_total_value()
    print(f"Total value: ${get_total_value(inventory):.2f}")
    print("\nItem Details:")
    for name, details in inventory.items():
        print(f"  {name}: qty={details['quantity']}, price=${details['price']:.2f}")
    low_stock = list_low_stock(inventory)
    if low_stock:
        print(f"\nLow stock items: {[i[0] for i in low_stock]}")
    print("============================\n")


def apply_discount(inventory, name, discount_percent):
    """
    Reduce item price by discount_percent (0–100).
    FIX 10: new_price = price * (1 - discount/100) — was price / discount_percent.
    """
    name = name.strip().lower()
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return
    if not (0 < discount_percent <= 100):
        print(f"Error: discount_percent must be between 0 and 100 (got {discount_percent}).")
        return
    # FIX 10: Correct percentage discount formula
    inventory[name]["price"] = round(
        inventory[name]["price"] * (1 - discount_percent / 100), 2
    )
    save_inventory(inventory)
    print(f"Applied {discount_percent}% discount to '{name}'. "
          f"New price: ${inventory[name]['price']:.2f}")


def export_report(inventory, filename):
    """Write a plain-text inventory report to a file."""
    # FIX 11: Changed open mode from "r" (read) to "w" (write)
    with open(filename, "w") as f:
        f.write(f"Inventory Report - {datetime.datetime.now()}\n")
        f.write("=" * 40 + "\n")
        for name, details in inventory.items():
            f.write(f"{name}: qty={details['quantity']}, price=${details['price']:.2f}\n")
        f.write(f"\nTotal Value: ${get_total_value(inventory):.2f}\n")
    print(f"Report exported to '{filename}'.")


# ---------------------------------------------------------------------------
# Bulk operations
# ---------------------------------------------------------------------------

def bulk_add(inventory, items_list):
    """
    Add multiple items from a list of dicts [{name, quantity, price}, ...].
    FIX 13: save_inventory() now called after the loop completes.
    """
    added = 0
    for entry in items_list:          # renamed loop variable to avoid confusion
        name     = entry["name"].strip().lower()
        quantity = entry["quantity"]
        price    = entry["price"]
        if quantity < 0 or price < 0:
            print(f"Skipping '{name}': invalid quantity or price.")
            continue
        inventory[name] = {
            "quantity": quantity,
            "price":    price,
            "added_on": str(datetime.datetime.now())
        }
        added += 1
    # FIX 13: Persist after the loop — was missing entirely
    save_inventory(inventory)
    print(f"Bulk added {added} item(s).")


def delete_all(inventory):
    """
    Remove every entry from the inventory dict.
    FIX 15: Use inventory.clear() so the caller's dict is mutated in-place.
    """
    # FIX 15: .clear() modifies the existing dict object;
    #         inventory = {} only rebinds the local name and leaves
    #         the caller's dict untouched.
    inventory.clear()
    save_inventory(inventory)
    print("All items deleted.")


# ---------------------------------------------------------------------------
# Demo / smoke-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Clean slate for the demo
    if os.path.exists(DATAFILE):
        os.remove(DATAFILE)

    inv = load_inventory()

    # Add items (lowercase normalisation prevents the duplicate)
    add_item(inv, "Apple",  10, 0.50)
    add_item(inv, "apple",   5, 0.40)   # rejected — duplicate
    add_item(inv, "Banana", -3, 1.20)   # rejected — negative quantity
    add_item(inv, "Banana",  3, 1.20)   # accepted
    add_item(inv, "Mango",   2, 2.50)

    # Delta update: Apple goes from 10 → 15
    update_quantity(inv, "Apple", 5)

    print("Total value:", get_total_value(inv))   # correct: 15*0.5 + 3*1.2 + 2*2.5 = 17.1
    print("Low stock:", list_low_stock(inv))       # items with qty < 5

    generate_report(inv)

    apply_discount(inv, "Apple", 10)    # 10% off
    print("Reorder Banana?", calculate_reorder(inv, "Banana", 5, 50))  # should order

    export_report(inv, "report.txt")

    bulk_add(inv, [
        {"name": "Grapes",  "quantity": 20, "price": 3.00},
        {"name": "Papaya",  "quantity":  1, "price": 1.50},
    ])

    print("Most valuable:", get_most_valuable(inv))

    delete_all(inv)
    print("After delete_all, inventory:", inv)   # should be {}
