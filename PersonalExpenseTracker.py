import csv
from datetime import datetime
from pathlib import Path

CSV_FILE = Path("expenses.csv")
FIELDNAMES = ["date", "category", "description", "amount"]


def load_expenses(file_path: Path = CSV_FILE) -> list[dict]:
    """Load expenses from CSV and convert valid amounts to float."""
    if not file_path.exists():
        return []

    expenses: list[dict] = []
    with open(file_path, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            try:
                date_str = row["date"].strip()
                datetime.strptime(date_str, "%Y-%m-%d")
                category = row["category"].strip().title()
                description = row["description"].strip()
                amount = float(row["amount"])
                if category and amount > 0:
                    expenses.append(
                        {
                            "date": date_str,
                            "category": category,
                            "description": description,
                            "amount": amount,
                        }
                    )
            except (KeyError, ValueError, TypeError):
                continue
    return expenses


def save_expenses(expenses: list[dict], file_path: Path = CSV_FILE) -> None:
    """Write all expenses to CSV using newline='' for cross-platform safety."""
    with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for item in expenses:
            writer.writerow(
                {
                    "date": item["date"],
                    "category": item["category"],
                    "description": item["description"],
                    "amount": f"{item['amount']:.2f}",
                }
            )


def prompt_valid_date() -> str:
    """Validate YYYY-MM-DD date input immediately."""
    while True:
        raw_date = input("Enter date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(raw_date, "%Y-%m-%d")
            return raw_date
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD (e.g., 2026-10-15).")


def prompt_valid_amount() -> float:
    """Validate positive numeric amount immediately."""
    while True:
        raw_amount = input("Enter amount: ").strip()
        try:
            amount = float(raw_amount)
            if amount <= 0:
                print("Amount must be greater than zero.")
                continue
            return amount
        except ValueError:
            print("Invalid amount. Please enter a numeric value.")


def prompt_non_empty(prompt_text: str) -> str:
    """Ensure required text fields like category are not blank."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("This field cannot be empty.")


def add_expense(expenses: list[dict]) -> None:
    """Add a new validated expense and persist it to CSV."""
    print("\n--- Add Expense ---")
    date_str = prompt_valid_date()
    category = prompt_non_empty("Enter category (e.g., Food, Travel, Bills): ").title()
    description = input("Enter description (optional): ").strip()
    amount = prompt_valid_amount()

    expenses.append(
        {
            "date": date_str,
            "category": category,
            "description": description,
            "amount": amount,
        }
    )
    save_expenses(expenses)
    print("Expense saved.")


def print_expense_table(expenses: list[dict]) -> None:
    """Display expenses cleanly."""
    if not expenses:
        print("No matching expenses found.")
        return

    print(f"\n{'Date':<12} {'Category':<15} {'Amount':>10}   {'Description'}")
    print("-" * 62)
    for item in expenses:
        print(
            f"{item['date']:<12} {item['category']:<15} "
            f"{item['amount']:>10.2f}   {item['description']}"
        )


def filter_expenses(expenses: list[dict]) -> None:
    """Filter expenses by category or month (YYYY-MM)."""
    print("\n--- Filter Expenses ---")
    print("1. Filter by category")
    print("2. Filter by month (YYYY-MM)")
    choice = input("Choose filter option (1 or 2): ").strip()

    if choice == "1":
        target_category = prompt_non_empty("Enter category to filter: ").lower()
        matches = [e for e in expenses if e["category"].lower() == target_category]
        print_expense_table(matches)
    elif choice == "2":
        while True:
            target_month = input("Enter month (YYYY-MM): ").strip()
            try:
                datetime.strptime(target_month, "%Y-%m")
                break
            except ValueError:
                print("Invalid month format. Use YYYY-MM (e.g., 2026-10).")
        matches = [e for e in expenses if e["date"].startswith(target_month)]
        print_expense_table(matches)
    else:
        print("Invalid filter option.")


def show_category_summary(expenses: list[dict]) -> None:
    """Show totals per category and overall grand total."""
    print("\n--- Category Summary ---")
    if not expenses:
        print("No expenses recorded yet. Grand Total: 0.00")
        return

    totals_by_category: dict[str, float] = {}
    for item in expenses:
        cat = item["category"]
        totals_by_category[cat] = totals_by_category.get(cat, 0.0) + item["amount"]

    for category in sorted(totals_by_category):
        print(f"  {category:<18}: {totals_by_category[category]:>10.2f}")

    grand_total = sum(totals_by_category.values())
    print("-" * 32)
    print(f"  {'Grand Total':<18}: {grand_total:>10.2f}")


def show_menu() -> None:
    """Display main menu options."""
    print("\n=== Expense Tracker ===")
    print("1. Add expense")
    print("2. View all expenses")
    print("3. Filter expenses (by category or month)")
    print("4. Category summary")
    print("Q. Quit")


def main() -> None:
    """Run the expense tracker loop."""
    expenses = load_expenses()
    while True:
        show_menu()
        choice = input("Select an option: ").strip().lower()
        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            print_expense_table(expenses)
        elif choice == "3":
            filter_expenses(expenses)
        elif choice == "4":
            show_category_summary(expenses)
        elif choice == "q":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please pick 1–4 or Q.")


if __name__ == "__main__":
    main()
