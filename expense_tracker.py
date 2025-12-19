import csv
from datetime import datetime

# file where transactions are saved
file_name = "expenses.csv"


# load data from csv
def load_data():
    data = []

    try:
        with open(file_name, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # use .get() so old rows without date/note won't crash
                data.append({
                    "type": row["type"],                      # income or expense
                    "amount": float(row["amount"]),           # number
                    "category": row["category"],              # text
                    "date": row.get("date", ""),              # YYYY-MM-DD
                    "note": row.get("note", "")               # optional text
                })
    except FileNotFoundError:
        # first run: file doesn't exist yet
        pass

    return data


# save one transaction to csv
def save_one(txn):
    # check if file exists so we know whether to write the header
    file_exists = True
    try:
        open(file_name, "r").close()
    except FileNotFoundError:
        file_exists = False

    with open(file_name, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["type", "amount", "category", "date", "note"])

        # if new file, write the header row first
        if not file_exists:
            writer.writeheader()

        writer.writerow(txn)


#rewrite csv file
def rewrite_file(data):
    with open(file_name, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["type", "amount", "category", "date", "note"])
        writer.writeheader()
        for txn in data:
            writer.writerow(txn)


# adding transactions
def add_transaction(data):
    t = input("Type (income/expense): ").strip().lower()
    if t not in ["income", "expense"]:
        print("Invalid type\n")
        return

    try:
        amount = float(input("Amount: ").strip())
    except ValueError:
        print("Amount must be a number\n")
        return

    if amount <= 0:
        print("Amount must be greater than 0\n")
        return

    category = input("Category: ").strip()
    if category == "":
        print("Category cannot be empty\n")
        return

    note = input("Note (optional): ").strip()
    today = datetime.now().strftime("%Y-%m-%d")

    txn = {
        "type": t,
        "amount": amount,
        "category": category,
        "date": today,
        "note": note
    }

    data.append(txn)      # save in memory
    save_one(txn)         # save to file
    print("Saved!\n")


#listing transactions
def list_transactions(data):
    if not data:
        print("No transactions yet\n")
        return

    print("\nTransactions:")
    for i, x in enumerate(data, start=1):
        sign = "+" if x["type"] == "income" else "-"
        # if date is missing (old rows), show "NO-DATE" to make it obvious
        date_show = x["date"] if x["date"] else "NO-DATE"
        print(f"{i}. {date_show} | {x['category']} | {sign}${x['amount']:.2f} | {x['note']}")
    print()


#for monthly summary
def monthly_summary(data):
    month = input("Enter month (YYYY-MM): ").strip()

    income = 0.0
    expense = 0.0
    matched = 0

    for x in data:
        if x["date"] and x["date"].startswith(month):
            matched += 1
            if x["type"] == "income":
                income += x["amount"]
            else:
                expense += x["amount"]

    print(f"\nSummary for {month}:")
    if matched == 0:
        print("No transactions found for that month.\n")
        return

    print(f"Income:  ${income:.2f}")
    print(f"Expense: ${expense:.2f}")
    print(f"Balance: ${(income - expense):.2f}\n")


# clear all transactions
def clear_all(data):
    confirm = input("Are you sure? This deletes EVERYTHING (type YES): ").strip()
    if confirm != "YES":
        print("Cancelled\n")
        return

    data.clear()          # clear in memory
    rewrite_file(data)    # overwrite CSV with just the header
    print("All transactions cleared!\n")


# delete one transaction
def delete_one(data):
    if not data:
        print("No transactions to delete.\n")
        return

    list_transactions(data)
    choice = input("Enter the transaction number to delete: ").strip()

    try:
        num = int(choice)
    except ValueError:
        print("Please enter a valid number.\n")
        return

    if num < 1 or num > len(data):
        print("That number is out of range.\n")
        return

    removed = data.pop(num - 1)  # remove from list (index is num-1)
    rewrite_file(data)           # rewrite file without that item

    sign = "+" if removed["type"] == "income" else "-"
    print(f"Deleted: {removed.get('date','')} | {removed['category']} | {sign}${removed['amount']:.2f}\n")


# main 
def main():
    data = load_data()  # load saved data once at start

    while True:
        print("Budget Tracker")
        print("1) Add transaction")
        print("2) List transactions")
        print("3) Monthly summary")
        print("4) Delete a transaction")
        print("5) Clear all transactions")
        print("6) Exit")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_transaction(data)
        elif choice == "2":
            list_transactions(data)
        elif choice == "3":
            monthly_summary(data)
        elif choice == "4":
            delete_one(data)
        elif choice == "5":
            clear_all(data)
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid option\n")


if __name__ == "__main__":
    main()
