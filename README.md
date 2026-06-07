# 🐛 Python Debugging Exercise — Inventory Management System

A hands-on debugging task where I identified, reproduced, and resolved **15 real-world bugs** in a Python inventory management script. This project demonstrates systematic debugging techniques, clean code practices, and comprehensive test coverage.

---

## 📁 Project Structure

```
debugging-task/
├── original/
│   └── inventory.py        # Original buggy script (15 bugs)
├── fixed/
│   └── inventory.py        # Corrected & refactored version
├── tests/
│   └── test_inventory.py   # 32 automated unit tests
└── debugging_log.md        # Full bug report & resolution documentation
```

---

## 🚀 How to Run

### Requirements
- Python 3.10 or higher
- No third-party packages required

### Run the Fixed Script
```bash
cd fixed
python inventory.py
```

### Run the Tests
```bash
python tests/test_inventory.py
```

Expected output:
```
Ran 32 tests in 0.175s

OK
```

---

## 🐞 Bugs Found & Fixed (15 Total)

| # | Function | Bug | Fix |
|---|----------|-----|-----|
| 01 | `save_inventory` | JSON written as single unreadable line | Added `indent=2` |
| 02 | `add_item` | `"Apple"` and `"apple"` stored as duplicates | `name.strip().lower()` normalisation |
| 03 | `add_item` | Negative quantity/price silently accepted | Input validation guards |
| 04 | `remove_item` | Case mismatch — couldn't find stored items | Normalise lookup key |
| 05 | `update_quantity` | Replaced quantity instead of adding to it | `+=` instead of `=` |
| 06 | `get_total_value` | `price × price` instead of `price × quantity` | Fixed arithmetic formula |
| 07 | `search_item` | Case-sensitive search missed valid results | `.lower()` on both sides |
| 08 | `list_low_stock` | Returned items **above** threshold, not below | `<` instead of `>=` |
| 09 | `generate_report` | **Crash** — missing argument to `get_total_value()` | Passed `inventory` argument |
| 10 | `apply_discount` | Divided price instead of applying % reduction | `price * (1 - pct/100)` |
| 11 | `export_report` | **Crash** — file opened in `"r"` (read) mode | Changed to `"w"` (write) |
| 12 | `calculate_reorder` | Ordered when stock was HIGH, not low | `<=` instead of `>` |
| 13 | `bulk_add` | `save_inventory` never called — data lost | Added save after loop |
| 14 | `get_most_valuable` | Sorted by quantity, ignored price | Key = `price × quantity` |
| 15 | `delete_all` | `inventory = {}` only rebinds local name | Changed to `.clear()` |

---

## 🧪 Test Coverage

32 tests written — one per bug fix. All passing ✅

| Test Class | Tests | Status |
|------------|-------|--------|
| Fix 1 — JSON indent | 1 | ✅ |
| Fix 2 — Case normalisation | 2 | ✅ |
| Fix 3 — Input validation | 3 | ✅ |
| Fix 4 — Remove case-insensitive | 1 | ✅ |
| Fix 5 — Update quantity delta | 3 | ✅ |
| Fix 6 — Total value formula | 2 | ✅ |
| Fix 7 — Case-insensitive search | 3 | ✅ |
| Fix 8 — Low stock threshold | 2 | ✅ |
| Fix 9 — Report crash fix | 1 | ✅ |
| Fix 10 — Discount formula | 4 | ✅ |
| Fix 11 — Export file mode | 1 | ✅ |
| Fix 12 — Reorder logic | 3 | ✅ |
| Fix 13 — Bulk add persistence | 2 | ✅ |
| Fix 14 — Most valuable logic | 2 | ✅ |
| Fix 15 — Delete all scoping | 2 | ✅ |

---

## 🛠️ Debugging Approach

1. **Static Analysis** — Manual code review function by function
2. **Runtime Testing** — Executed script and captured crash output
3. **pdb Debugging** — Used Python debugger to trace logic bugs (especially BUG-15 scoping issue)
4. **Isolated Testing** — Each function tested independently with minimal test harnesses
5. **Fix & Verify** — Applied one fix at a time, ran full test suite after each

---

## 📄 Documentation

See [`debugging_log.md`](./debugging_log.md) for the complete bug report including:
- Detailed description of each bug
- Error messages and symptoms
- Code before & after each fix
- Step-by-step debugging process

---

## 🧑‍💻 Author

**Pooja Kada**
- GitHub: [@srilehkakada-dot](https://github.com/srilehkakada-dot)
- LinkedIn: [Pooja Kada](https://www.linkedin.com/in/pooja-kada)
