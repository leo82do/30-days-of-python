import csv
from pathlib import Path
from datetime import date

FILE = Path("expenses.csv")
FIELDS = ["date", "category", "amount", "note"]


def add_expense(category, amount, note=""):
    file_is_new = not FILE.exists()
    with open(FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if file_is_new:
            writer.writeheader()
        writer.writerow({
            "date": date.today().isoformat(),
            "category": category,
            "amount": amount,
            "note": note,
        })


def main():
    add_expense("food", 288, "dinner")


if __name__ == "__main__":
    main()