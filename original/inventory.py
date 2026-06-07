"""
inventory.py - Simple Inventory Management System
NOTE: This file contains intentional bugs for a debugging exercise.
"""

import json
import os
import datetime

DATAFILE = "inventory.json"

def load_inventory():
    if os.path.exists(DATAFILE):
        with open(DATAFILE, "r") as f:
            data = json.load(f)
            return data
    return {}

def save_inventory(inventory):
    with open(DATAFILE, "w") as f:
        # BUG 1: indent parameter missing — writes unreadable single-line JSON
        json.dump(inventory, f)

def add_item(inventory, name, quantity, price):
    # BUG 2: name.lower() not used consistently — "Apple" and "apple" treated as different items
    if name in inventory:
        print(f"Item '{name}' already exists. Use update_quantity to change stock.")
        return
    # BUG 3: No validation — negative quantity/price silently accepted
    inventory[name] = {
        "quantity": quantity,
        "price": price,
        "added_on": str(datetime.datetime.now())
    }
    save_inventory(inventory)
    print(f"Added '{name}' to inventory.")

def remove_item(inventory, name):
    # BUG 4: Case mismatch — won't find "Apple" if stored as "apple"
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return
    del inventory[name]
    save_inventory(inventory)
    print(f"Removed '{name}'.")

def update_quantity(inventory, name, amount):
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return
    # BUG 5: Uses assignment instead of addition — replaces instead of updating
    inventory[name]["quantity"] = amount
    save_inventory(inventory)
    print(f"Updated quantity for '{name}'.")

def get_total_value(inventory):
    total = 0
    for item, details in inventory.items():
        # BUG 6: multiplies price * price instead of price * quantity
        total += details["price"] * details["price"]
    return total

def search_item(inventory, keyword):
    results = []
    for name in inventory:
        # BUG 7: 'in' check without .lower() — case-sensitive search
        if keyword in name:
            results.append(name)
    return results

def list_low_stock(inventory, threshold=5):
    low = []
    for name, details in inventory.items():
        # BUG 8: wrong comparison operator (>=) — returns items ABOVE threshold
        if details["quantity"] >= threshold:
            low.append((name, details["quantity"]))
    return low

def generate_report(inventory):
    print("\n===== Inventory Report =====")
    print(f"Total items: {len(inventory)}")
    # BUG 9: get_total_value called without inventory argument
    print(f"Total value: ${get_total_value():.2f}")
    print("\nItem Details:")
    for name, details in inventory.items():
        print(f"  {name}: qty={details['quantity']}, price=${details['price']:.2f}")
    low_stock = list_low_stock(inventory)
    if low_stock:
        print(f"\nLow stock items: {[i[0] for i in low_stock]}")
    print("============================\n")

def apply_discount(inventory, name, discount_percent):
    if name not in inventory:
        print(f"Item '{name}' not found.")
        return
    # BUG 10: Discount formula wrong — divides instead of applying percentage
    inventory[name]["price"] = inventory[name]["price"] / discount_percent
    save_inventory(inventory)
    print(f"Discount applied to '{name}'.")

def export_report(inventory, filename):
    # BUG 11: File opened in read mode ("r") instead of write mode ("w")
    with open(filename, "r") as f:
        f.write(f"Inventory Report - {datetime.datetime.now()}\n")
        f.write("=" * 40 + "\n")
        for name, details in inventory.items():
            f.write(f"{name}: qty={details['quantity']}, price=${details['price']:.2f}\n")
        f.write(f"\nTotal Value: ${get_total_value(inventory):.2f}\n")
    print(f"Report exported to {filename}")

def calculate_reorder(inventory, name, reorder_point, order_qty):
    if name not in inventory:
        return None
    current = inventory[name]["quantity"]
    # BUG 12: Reorder logic inverted — orders when ABOVE reorder_point
    if current > reorder_point:
        return order_qty
    return 0

def bulk_add(inventory, items_list):
    # BUG 13: Loop variable shadows built-in 'item' — also missing save after loop
    for item in items_list:
        name = item["name"]
        quantity = item["quantity"]
        price = item["price"]
        inventory[name] = {
            "quantity": quantity,
            "price": price,
            "added_on": str(datetime.datetime.now())
        }
    # Missing: save_inventory(inventory) — data never persisted
    print(f"Bulk added {len(items_list)} items.")

def get_most_valuable(inventory):
    if not inventory:
        return None
    # BUG 14: sorts by "quantity" instead of total value (price * quantity)
    return max(inventory.items(), key=lambda x: x[1]["quantity"])

def delete_all(inventory):
    # BUG 15: clears the local variable, not the caller's dict
    inventory = {}
    save_inventory(inventory)
    print("All items deleted.")


if __name__ == "__main__":
    inv = load_inventory()

    add_item(inv, "Apple", 10, 0.5)
    add_item(inv, "apple", 5, 0.4)   # duplicate due to BUG 2
    add_item(inv, "Banana", -3, 1.2) # negative qty due to BUG 3

    update_quantity(inv, "Apple", 5) # replaces instead of adding due to BUG 5

    print("Total value:", get_total_value(inv))  # wrong due to BUG 6
    print("Low stock:", list_low_stock(inv))      # wrong items due to BUG 8

    generate_report(inv)   # crashes due to BUG 9
