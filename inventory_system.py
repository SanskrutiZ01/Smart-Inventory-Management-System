"""
╔══════════════════════════════════════════════════════════════╗
║       Smart Inventory Management System with Prediction      ║
║              Built with Python, Pandas & Matplotlib          ║
╚══════════════════════════════════════════════════════════════╝

Author  : Smart Inventory Project
Purpose : Manage stock, predict shortages, and visualize data
Level   : Beginner-Friendly with Real-World Logic
"""

# ─────────────────────────────────────────────
# STEP 1: Import Required Libraries
# ─────────────────────────────────────────────
import pandas as pd          # For reading/writing CSV and data manipulation
import numpy as np           # For numerical calculations
import matplotlib.pyplot as plt  # For plotting graphs
import os                    # For file existence checks
from datetime import datetime, timedelta  # For date calculations

# ─────────────────────────────────────────────
# STEP 2: Define the CSV File Path
# ─────────────────────────────────────────────
CSV_FILE = "inventory.csv"

# ─────────────────────────────────────────────────────────────
# STEP 3: Load Inventory Data from CSV
# Purpose: Read the CSV file into a Pandas DataFrame.
#          If the file doesn't exist, create a fresh empty one.
# ─────────────────────────────────────────────────────────────
def load_inventory():
    """
    Load inventory data from CSV.
    Returns a Pandas DataFrame with columns:
      - Item       : Name of the product
      - Stock      : Current units in stock
      - Daily_Usage: Units consumed per day on average
    """
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        print(f"\n✅ Inventory loaded from '{CSV_FILE}' ({len(df)} items found)\n")
    else:
        # Create an empty DataFrame with the right column structure
        df = pd.DataFrame(columns=["Item", "Stock", "Daily_Usage"])
        print(f"\n⚠️  No inventory file found. Starting with empty inventory.\n")
    return df


# ─────────────────────────────────────────────────────────────
# STEP 4: Save Inventory Data to CSV
# Purpose: Write the current DataFrame back to disk so
#          changes (add/update) are not lost.
# ─────────────────────────────────────────────────────────────
def save_inventory(df):
    """Save the current DataFrame to the CSV file."""
    df.to_csv(CSV_FILE, index=False)
    print(f"\n💾 Inventory saved to '{CSV_FILE}' successfully!\n")


# ─────────────────────────────────────────────────────────────
# STEP 5: Display the Full Inventory Table
# Purpose: Show the user a neat table of all items,
#          their stock, daily usage, and calculated days left.
# ─────────────────────────────────────────────────────────────
def view_inventory(df):
    """Display the inventory with a calculated 'Days_Left' column."""
    if df.empty:
        print("\n📭 Inventory is empty. Please add some items first.\n")
        return

    # Calculate Days Left = Stock / Daily_Usage
    # np.where handles division-by-zero: if Daily_Usage == 0, days left = ∞
    df_display = df.copy()
    df_display["Days_Left"] = np.where(
        df_display["Daily_Usage"] > 0,
        (df_display["Stock"] / df_display["Daily_Usage"]).round(1),
        float("inf")
    )

    print("\n" + "═" * 60)
    print("           📦  CURRENT INVENTORY STATUS")
    print("═" * 60)
    print(df_display.to_string(index=False))
    print("═" * 60 + "\n")

    # Show alerts for low-stock items (Days_Left < 3)
    _show_alerts(df_display)


# ─────────────────────────────────────────────────────────────
# STEP 6: Alert System
# Purpose: Warn the user if any item has fewer than 3 days left.
# ─────────────────────────────────────────────────────────────
def _show_alerts(df_with_days):
    """Private helper: print red-flag alerts for critical items."""
    # Filter rows where Days_Left is a real number (not inf) and < 3
    critical = df_with_days[
        (df_with_days["Days_Left"] != float("inf")) &
        (df_with_days["Days_Left"] < 3)
    ]
    if not critical.empty:
        print("🚨 " + "─" * 50)
        print("   ⚠️  CRITICAL STOCK ALERT — REORDER NEEDED!")
        print("─" * 52)
        for _, row in critical.iterrows():
            print(f"   🔴  {row['Item']} → Only {row['Days_Left']} day(s) of stock left!")
        print("─" * 52 + "\n")


# ─────────────────────────────────────────────────────────────
# STEP 7: Add a New Item
# Purpose: Let the user add a brand-new product to inventory.
# ─────────────────────────────────────────────────────────────
def add_item(df):
    """
    Prompt the user to enter a new inventory item.
    Validates that stock and daily usage are positive numbers.
    Returns the updated DataFrame.
    """
    print("\n─── ➕ ADD NEW ITEM ───────────────────────────────────")
    name = input("   Enter item name           : ").strip().title()

    # Check if item already exists (case-insensitive)
    if name.lower() in df["Item"].str.lower().values:
        print(f"\n⚠️  '{name}' already exists. Use 'Update Stock' to modify it.\n")
        return df

    # Validate stock input
    while True:
        try:
            stock = float(input("   Enter current stock (units): "))
            if stock < 0:
                raise ValueError
            break
        except ValueError:
            print("   ❌ Please enter a valid non-negative number.")

    # Validate daily usage input
    while True:
        try:
            usage = float(input("   Enter daily usage (units/day): "))
            if usage < 0:
                raise ValueError
            break
        except ValueError:
            print("   ❌ Please enter a valid non-negative number.")

    # Append new row using pd.concat (modern Pandas approach)
    new_row = pd.DataFrame([{"Item": name, "Stock": stock, "Daily_Usage": usage}])
    df = pd.concat([df, new_row], ignore_index=True)

    print(f"\n✅ '{name}' added successfully!\n")
    return df


# ─────────────────────────────────────────────────────────────
# STEP 8: Update Stock for an Existing Item
# Purpose: Allow increasing (restock) or decreasing (consume)
#          the stock of an already-listed item.
# ─────────────────────────────────────────────────────────────
def update_stock(df):
    """
    Update the stock level for an existing item.
    User can choose to increase or decrease stock.
    Returns the updated DataFrame.
    """
    if df.empty:
        print("\n📭 No items to update. Add items first.\n")
        return df

    print("\n─── 🔄 UPDATE STOCK ───────────────────────────────────")
    print("   Available items:", ", ".join(df["Item"].tolist()))

    name = input("\n   Enter item name to update: ").strip().title()

    # Find the item (case-insensitive match)
    mask = df["Item"].str.lower() == name.lower()
    if not mask.any():
        print(f"\n❌ '{name}' not found in inventory.\n")
        return df

    idx = df[mask].index[0]
    current_stock = df.at[idx, "Stock"]
    print(f"\n   Current stock of '{df.at[idx, 'Item']}': {current_stock} units")

    print("   Choose action:")
    print("     [1] Increase stock (restock / delivery)")
    print("     [2] Decrease stock (manual removal / correction)")
    choice = input("   Your choice (1/2): ").strip()

    while True:
        try:
            amount = float(input("   Enter quantity: "))
            if amount < 0:
                raise ValueError
            break
        except ValueError:
            print("   ❌ Please enter a valid positive number.")

    if choice == "1":
        df.at[idx, "Stock"] = current_stock + amount
        print(f"\n✅ Stock increased by {amount}. New stock: {df.at[idx, 'Stock']} units\n")
    elif choice == "2":
        if amount > current_stock:
            print(f"\n⚠️  Cannot remove {amount} units — only {current_stock} in stock. Setting to 0.\n")
            df.at[idx, "Stock"] = 0
        else:
            df.at[idx, "Stock"] = current_stock - amount
            print(f"\n✅ Stock decreased by {amount}. New stock: {df.at[idx, 'Stock']} units\n")
    else:
        print("\n❌ Invalid choice. No changes made.\n")

    return df


# ─────────────────────────────────────────────────────────────
# STEP 9: Stock Prediction
# Purpose: For each item, calculate the exact date it will
#          run out based on daily usage rate.
# ─────────────────────────────────────────────────────────────
def predict_stock(df):
    """
    Predict the run-out date for each inventory item.
    Formula: Days_Left = Stock / Daily_Usage
    Run-out Date = Today + Days_Left
    """
    if df.empty:
        print("\n📭 No items to predict. Add items first.\n")
        return

    print("\n" + "═" * 65)
    print("         🔮  STOCK DEPLETION PREDICTIONS")
    print("═" * 65)

    today = datetime.today()

    for _, row in df.iterrows():
        item = row["Item"]
        stock = row["Stock"]
        usage = row["Daily_Usage"]

        if usage == 0:
            print(f"   📦  {item:<20} → No daily usage recorded (∞ days)")
            continue

        days_left = stock / usage
        runout_date = today + timedelta(days=days_left)

        # Choose icon based on urgency
        if days_left < 3:
            icon = "🔴"
            urgency = "CRITICAL"
        elif days_left < 7:
            icon = "🟡"
            urgency = "LOW"
        else:
            icon = "🟢"
            urgency = "OK"

        print(f"   {icon}  {item:<20} → Finishes in {days_left:.1f} days "
              f"(~{runout_date.strftime('%d %b %Y')}) [{urgency}]")

    print("═" * 65 + "\n")


# ─────────────────────────────────────────────────────────────
# STEP 10: Data Analysis
# Purpose: Show statistical insights like average stock,
#          fastest-moving items, and slowest-moving items.
# ─────────────────────────────────────────────────────────────
def show_analysis(df):
    """
    Perform basic data analysis on the inventory:
      - Average stock across all items
      - Item with highest daily usage (fast-moving)
      - Item with lowest daily usage (slow-moving)
      - Item with lowest stock (needs attention)
    """
    if df.empty:
        print("\n📭 No data to analyze. Add items first.\n")
        return

    print("\n" + "═" * 60)
    print("         📊  INVENTORY DATA ANALYSIS")
    print("═" * 60)

    # --- Average Stock ---
    avg_stock = df["Stock"].mean()
    print(f"\n   📦 Average Stock Level   : {avg_stock:.2f} units")

    # --- Total Stock ---
    total_stock = df["Stock"].sum()
    print(f"   📦 Total Stock (all items): {total_stock:.0f} units")

    # --- Fast-Moving Item (highest Daily_Usage) ---
    fast_mover = df.loc[df["Daily_Usage"].idxmax()]
    print(f"\n   🚀 Fastest Moving Item    : {fast_mover['Item']} "
          f"({fast_mover['Daily_Usage']} units/day)")

    # --- Slow-Moving Item (lowest Daily_Usage > 0) ---
    non_zero = df[df["Daily_Usage"] > 0]
    if not non_zero.empty:
        slow_mover = non_zero.loc[non_zero["Daily_Usage"].idxmin()]
        print(f"   🐢 Slowest Moving Item    : {slow_mover['Item']} "
              f"({slow_mover['Daily_Usage']} units/day)")

    # --- Critical Item (lowest stock) ---
    critical = df.loc[df["Stock"].idxmin()]
    print(f"\n   ⚠️  Lowest Stock Item      : {critical['Item']} "
          f"({critical['Stock']} units remaining)")

    # --- Days Left summary using NumPy ---
    df_temp = df[df["Daily_Usage"] > 0].copy()
    if not df_temp.empty:
        days_arr = np.array(df_temp["Stock"] / df_temp["Daily_Usage"])
        print(f"\n   📅 Avg Days Until Stockout: {days_arr.mean():.1f} days")
        print(f"   📅 Min Days Until Stockout: {days_arr.min():.1f} days "
              f"({df_temp.iloc[days_arr.argmin()]['Item']})")

    print("\n" + "═" * 60 + "\n")


# ─────────────────────────────────────────────────────────────
# STEP 11: Visualization
# Purpose: Plot a bar chart comparing Stock vs Daily Usage
#          for all items, making it easy to spot imbalances.
# ─────────────────────────────────────────────────────────────
def plot_inventory(df):
    """
    Generate a grouped bar chart:
      - Blue bars  = Current Stock
      - Orange bars= Daily Usage
    Saves the chart as 'inventory_chart.png' and displays it.
    """
    if df.empty:
        print("\n📭 No data to plot. Add items first.\n")
        return

    items = df["Item"]
    stock = df["Stock"]
    usage = df["Daily_Usage"]

    x = np.arange(len(items))    # X-axis positions
    bar_width = 0.35              # Width of each bar group

    fig, ax = plt.subplots(figsize=(12, 6))
    fig.patch.set_facecolor("#0f1117")
    ax.set_facecolor("#1a1d2e")

    # Plot the two bar groups
    bars1 = ax.bar(x - bar_width/2, stock, bar_width,
                   label="Stock (units)", color="#4f8ef7", alpha=0.9, zorder=3)
    bars2 = ax.bar(x + bar_width/2, usage, bar_width,
                   label="Daily Usage", color="#f7854f", alpha=0.9, zorder=3)

    # Add value labels on top of each bar
    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{bar.get_height():.0f}', ha='center', va='bottom',
                fontsize=9, color='white', fontweight='bold')
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{bar.get_height():.0f}', ha='center', va='bottom',
                fontsize=9, color='white', fontweight='bold')

    # Style the chart
    ax.set_xlabel("Inventory Items", color="white", fontsize=12, labelpad=10)
    ax.set_ylabel("Units", color="white", fontsize=12, labelpad=10)
    ax.set_title("📦 Smart Inventory — Stock vs Daily Usage",
                 color="white", fontsize=15, fontweight="bold", pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(items, color="white", fontsize=10, rotation=15, ha="right")
    ax.tick_params(axis='y', colors='white')
    ax.spines[:].set_color("#333355")
    ax.grid(axis='y', linestyle='--', alpha=0.3, color='white', zorder=0)
    ax.legend(facecolor="#1a1d2e", labelcolor="white", fontsize=11)

    plt.tight_layout()

    # Save to file
    chart_file = "inventory_chart.png"
    plt.savefig(chart_file, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"\n📊 Chart saved as '{chart_file}'")
    plt.show()
    print()


# ─────────────────────────────────────────────────────────────
# STEP 12: Main Menu — The Program Entry Point
# Purpose: Display a menu loop and call the right function
#          based on the user's choice.
# ─────────────────────────────────────────────────────────────
def main():
    """
    Main function: loads inventory, runs the menu loop,
    and handles user input until they choose to exit.
    """
    print("\n" + "╔" + "═"*58 + "╗")
    print("║   🏪  SMART INVENTORY MANAGEMENT SYSTEM              ║")
    print("║       Powered by Python · Pandas · Matplotlib        ║")
    print("╚" + "═"*58 + "╝")

    # Load data at startup
    df = load_inventory()

    # ── Menu Loop ──────────────────────────────────────────────
    while True:
        print("┌─────────────────────────────────────────┐")
        print("│           📋  MAIN MENU                 │")
        print("├─────────────────────────────────────────┤")
        print("│  1. 👁️  View Inventory                   │")
        print("│  2. ➕  Add New Item                     │")
        print("│  3. 🔄  Update Stock                     │")
        print("│  4. 🔮  Predict Stock Depletion          │")
        print("│  5. 📊  Show Data Analysis               │")
        print("│  6. 📈  Plot Stock vs Usage Graph        │")
        print("│  7. 💾  Save Inventory                   │")
        print("│  8. 🚪  Exit                             │")
        print("└─────────────────────────────────────────┘")

        choice = input("   👉 Enter your choice (1–8): ").strip()

        if choice == "1":
            view_inventory(df)
        elif choice == "2":
            df = add_item(df)
        elif choice == "3":
            df = update_stock(df)
        elif choice == "4":
            predict_stock(df)
        elif choice == "5":
            show_analysis(df)
        elif choice == "6":
            plot_inventory(df)
        elif choice == "7":
            save_inventory(df)
        elif choice == "8":
            # Auto-save before exiting
            save_inventory(df)
            print("👋 Thank you for using Smart Inventory System. Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice. Please enter a number from 1 to 8.\n")


# ─────────────────────────────────────────────────────────────
# STEP 13: Entry Guard
# Purpose: Only run main() when this file is executed directly,
#          not when imported as a module by another script.
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
