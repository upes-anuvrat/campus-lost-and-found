"""
Campus Lost & Found Management System
Course: 2026CSAE100 - Computational Thinking and Programming

A menu-driven Python application using functions, dictionaries, lists, sets,
CSV file handling, loops, conditionals and exception handling.
"""

import csv
import os
import re
from datetime import date

DATA_DIR = "data"
LOST_FILE = os.path.join(DATA_DIR, "lost_items.csv")
FOUND_FILE = os.path.join(DATA_DIR, "found_items.csv")

FIELDNAMES = [
    "id", "item_name", "category", "description",
    "location", "date", "contact", "status"
]
VALID_STATUSES = {"OPEN", "MATCHED", "CLAIMED", "RESOLVED"}
STOP_WORDS = {
    "a", "an", "the", "and", "or", "with", "of", "for",
    "in", "on", "at", "to", "is", "it", "my", "this"
}


def initialize_files():
    """Create the data directory and CSV files with headers if necessary."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for filename in (LOST_FILE, FOUND_FILE):
        if not os.path.exists(filename):
            with open(filename, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
                writer.writeheader()


def read_items(filename):
    """Read all item records from a CSV file and return a list of dictionaries."""
    initialize_files()
    try:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, csv.Error) as error:
        print(f"Could not read {filename}: {error}")
        return []


def write_items(filename, records):
    """Rewrite a CSV file with the supplied records."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(records)
        return True
    except (OSError, csv.Error) as error:
        print(f"Could not save data to {filename}: {error}")
        return False


def next_item_id(filename):
    """Generate the next numeric ID for one of the CSV files."""
    records = read_items(filename)
    numeric_ids = []
    for record in records:
        try:
            numeric_ids.append(int(record["id"]))
        except (ValueError, KeyError):
            continue
    return str(max(numeric_ids, default=0) + 1)


def get_required_input(prompt):
    """Keep asking until a non-empty value is entered."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def report_item(item_type):
    """Collect and save a lost-item or found-item report."""
    if item_type == "lost":
        filename = LOST_FILE
        print("\n--- REPORT A LOST ITEM ---")
        location_prompt = "Last seen location: "
    else:
        filename = FOUND_FILE
        print("\n--- REPORT A FOUND ITEM ---")
        location_prompt = "Found location: "

    item = {
        "id": next_item_id(filename),
        "item_name": get_required_input("Item name: "),
        "category": get_required_input("Category (e.g. Wallet, ID Card): "),
        "description": get_required_input("Description: "),
        "location": get_required_input(location_prompt),
        "date": date.today().isoformat(),
        "contact": get_required_input("Contact details: "),
        "status": "OPEN"
    }

    records = read_items(filename)
    records.append(item)
    if write_items(filename, records):
        print(f"Report saved successfully. Your item report ID is {item['id']}.")


def display_items(records, title):
    """Display a list of item dictionaries in a readable format."""
    print(f"\n--- {title} ---")
    if not records:
        print("No records found.")
        return

    for item in records:
        print("-" * 58)
        print(f"ID          : {item.get('id', '')}")
        print(f"Item        : {item.get('item_name', '')}")
        print(f"Category    : {item.get('category', '')}")
        print(f"Description : {item.get('description', '')}")
        print(f"Location    : {item.get('location', '')}")
        print(f"Date        : {item.get('date', '')}")
        print(f"Status      : {item.get('status', '')}")
        print(f"Contact     : {item.get('contact', '')}")
    print("-" * 58)


def view_items(item_type):
    """Display lost or found reports."""
    if item_type == "lost":
        records = read_items(LOST_FILE)
        display_items(records, "LOST ITEM RECORDS")
    else:
        records = read_items(FOUND_FILE)
        display_items(records, "FOUND ITEM RECORDS")


def search_items():
    """Search both files by item name, category, description or location."""
    query = input("\nEnter a search keyword: ").strip().lower()
    if not query:
        print("Search keyword cannot be empty.")
        return

    matches = []
    for filename, label in ((LOST_FILE, "LOST"), (FOUND_FILE, "FOUND")):
        for item in read_items(filename):
            searchable_text = " ".join([
                item.get("item_name", ""),
                item.get("category", ""),
                item.get("description", ""),
                item.get("location", "")
            ]).lower()
            if query in searchable_text:
                result = dict(item)
                result["record_type"] = label
                matches.append(result)

    if not matches:
        print("No matching records found.")
        return

    print(f"\nFound {len(matches)} matching record(s):")
    for item in matches:
        print(f"\n[{item['record_type']}] ID: {item['id']} | "
              f"{item['item_name']} | {item['category']} | "
              f"{item['location']} | Status: {item['status']}")


def extract_keywords(description):
    """Convert a description into a set of useful lowercase keywords."""
    words = re.findall(r"[a-z0-9]+", description.lower())
    return {word for word in words if word not in STOP_WORDS and len(word) > 1}


def calculate_match_score(lost_item, found_item):
    """
    Calculate a score out of 100:
    category match = 40, location match = 30,
    at least one common meaningful description keyword = 30.
    """
    score = 0

    if lost_item.get("category", "").strip().casefold() == \
            found_item.get("category", "").strip().casefold():
        score += 40

    if lost_item.get("location", "").strip().casefold() == \
            found_item.get("location", "").strip().casefold():
        score += 30

    lost_words = extract_keywords(lost_item.get("description", ""))
    found_words = extract_keywords(found_item.get("description", ""))
    common_words = lost_words.intersection(found_words)
    if common_words:
        score += 30

    return score


def find_matches():
    """Compare every open lost report with every open found report."""
    lost_records = [
        item for item in read_items(LOST_FILE)
        if item.get("status", "").upper() == "OPEN"
    ]
    found_records = [
        item for item in read_items(FOUND_FILE)
        if item.get("status", "").upper() == "OPEN"
    ]

    print("\n--- POSSIBLE LOST-FOUND MATCHES ---")
    if not lost_records or not found_records:
        print("There must be at least one OPEN lost report and one OPEN found report.")
        return

    candidate_count = 0
    for lost_item in lost_records:
        for found_item in found_records:
            score = calculate_match_score(lost_item, found_item)
            if score >= 60:
                candidate_count += 1
                print("-" * 58)
                print(f"Lost report : #{lost_item['id']} - {lost_item['item_name']}")
                print(f"Found report: #{found_item['id']} - {found_item['item_name']}")
                print(f"Match score : {score}/100")
                print("Result      : POSSIBLE MATCH")
    if candidate_count == 0:
        print("No possible matches (score >= 60) were found.")

    print("\nNote: A score is only a suggestion. Verify ownership before handing over an item.")


def update_status():
    """Update the status of a lost or found report using its ID."""
    print("\n1. Update a lost-item report")
    print("2. Update a found-item report")
    choice = input("Choose record type: ").strip()

    if choice == "1":
        filename = LOST_FILE
    elif choice == "2":
        filename = FOUND_FILE
    else:
        print("Invalid record type.")
        return

    records = read_items(filename)
    item_id = input("Enter the report ID: ").strip()

    target = None
    for item in records:
        if item.get("id") == item_id:
            target = item
            break

    if target is None:
        print("No report found with that ID.")
        return

    print("Allowed statuses: OPEN, MATCHED, CLAIMED, RESOLVED")
    new_status = input("Enter new status: ").strip().upper()
    if new_status not in VALID_STATUSES:
        print("Invalid status. No changes were made.")
        return

    target["status"] = new_status
    if write_items(filename, records):
        print(f"Report #{item_id} status updated to {new_status}.")


def show_summary():
    """Display counts by report type, status and item category."""
    lost_records = read_items(LOST_FILE)
    found_records = read_items(FOUND_FILE)

    print("\n--- DATA SUMMARY ---")
    print(f"Total lost reports : {len(lost_records)}")
    print(f"Total found reports: {len(found_records)}")

    for label, records in (("LOST", lost_records), ("FOUND", found_records)):
        print(f"\n{label} report status counts:")
        for status in sorted(VALID_STATUSES):
            count = sum(1 for item in records
                        if item.get("status", "").upper() == status)
            print(f"  {status:<10}: {count}")

    category_counts = {}
    for item in lost_records + found_records:
        category = item.get("category", "").strip().title() or "Unspecified"
        category_counts[category] = category_counts.get(category, 0) + 1

    print("\nReports by category (lost + found):")
    if not category_counts:
        print("  No category data available yet.")
    else:
        for category, count in sorted(
                category_counts.items(), key=lambda pair: (-pair[1], pair[0])):
            print(f"  {category:<20}: {count}")


def display_menu():
    print("\n" + "=" * 58)
    print("          CAMPUS LOST & FOUND MANAGEMENT SYSTEM")
    print("=" * 58)
    print("1. Report Lost Item")
    print("2. Report Found Item")
    print("3. View Lost Items")
    print("4. View Found Items")
    print("5. Search Items")
    print("6. Find Possible Matches")
    print("7. Update Item Status")
    print("8. View Data Summary")
    print("9. Exit")
    print("=" * 58)


def main():
    """Run the main menu until the user chooses Exit."""
    initialize_files()
    print("Welcome to the Campus Lost & Found Management System!")

    while True:
        display_menu()
        choice = input("Enter your choice (1-9): ").strip()

        if choice == "1":
            report_item("lost")
        elif choice == "2":
            report_item("found")
        elif choice == "3":
            view_items("lost")
        elif choice == "4":
            view_items("found")
        elif choice == "5":
            search_items()
        elif choice == "6":
            find_matches()
        elif choice == "7":
            update_status()
        elif choice == "8":
            show_summary()
        elif choice == "9":
            print("Thank you for using the system. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
