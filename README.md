# 📦 Smart Inventory Management System — README

## 🚀 How to Run

### Step 1: Install Dependencies
Open your terminal and run:
```bash
pip install pandas numpy matplotlib
```

### Step 2: Place Files Together
Make sure both files are in the SAME folder:
```
📁 your-project-folder/
    ├── inventory_system.py   ← Main program
    └── inventory.csv         ← Sample dataset
```

### Step 3: Run the Program
```bash
python inventory_system.py
```

---

## 📋 Menu Guide

| Option | What it Does |
|--------|-------------|
| 1 — View Inventory | Shows full table with Days Left + alerts |
| 2 — Add Item | Add a new product to inventory |
| 3 — Update Stock | Increase or decrease stock quantity |
| 4 — Predict Stock | Shows when each item will run out |
| 5 — Show Analysis | Avg stock, fast/slow movers, insights |
| 6 — Plot Graph | Opens a bar chart of Stock vs Usage |
| 7 — Save Inventory | Saves current state to inventory.csv |
| 8 — Exit | Auto-saves and exits |

---

## 🔴 Alert System
- If any item has < 3 days of stock, a **CRITICAL ALERT** is shown automatically
- Predictions use color codes: 🔴 Critical | 🟡 Low | 🟢 OK

---

## 📊 Output Files
- `inventory.csv` — Updated dataset
- `inventory_chart.png` — Saved bar chart after plotting

---

## 💡 Tips
- You can edit `inventory.csv` directly in Excel or Notepad
- Add your own products by editing the CSV or using the menu
- Run the program daily to track stock depletion accurately
