"""
Campus Lost and Found Management System
Course: Computational Thinking and Programming (2026CSAE100)
Institution: Bennett University (Batch 105 / Section S53)
Team Members:
- Manvi Yadav (S26CSEU2846)
- Avika Agarwal (S26CSEU2857)
- Bhavika Arora (S26CSEU3070)
- Priyanshi Kaushik (S26CSEU2837)
"""

import csv
import os
from datetime import datetime

DATA_FILE = "lost_and_found_records.csv"
FIELDNAMES = [
    "record_id",
    "record_type",   # "Lost" or "Found"
    "item_name",
    "category",
    "colour",
    "location",
    "date",
    "description",
    "contact",
    "status"         # "Open" or "Resolved"
]


def load_records():
    """Load existing lost and found records from the CSV file."""
    records = []
    if not os.path.exists(DATA_FILE):
        return records
    try:
        with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                records.append(dict(row))
    except Exception as error:
        print(f"[Warning] Could not read existing data file: {error}")
    return records


def save_records(records):
    """Save all records to the CSV file for persistent storage."""
    try:
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(records)
    except Exception as error:
        print(f"[Error] Failed to save records: {error}")


def generate_record_id(records, record_type):
    """Generate a sequential ID such as L001 for Lost or F001 for Found."""
    prefix = "L" if record_type == "Lost" else "F"
    count = 1
    for rec in records:
        if rec["record_type"] == record_type:
            count += 1
    return f"{prefix}{count:03d}"


def get_non_empty_input(prompt_text):
    """Prompt the user repeatedly until a non-empty string is entered."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("Invalid input: This field is required and cannot be blank.")


def get_valid_date(prompt_text):
    """Validate that the entered date follows YYYY-MM-DD format."""
    while True:
        date_str = input(prompt_text).strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2026-10-16).")


def report_item(records, record_type):
    """Collect details, validate input, and save a new Lost or Found item report."""
    print(f"\n--- Report a {record_type} Item ---")
    item_name = get_non_empty_input("Item name: ")
    category = get_non_empty_input("Category (e.g., Bottle, Electronics, ID Card, Bag, Keys): ")
    colour = get_non_empty_input("Colour: ")
    loc_label = "Last-seen location: " if record_type == "Lost" else "Location found: "
    location = get_non_empty_input(loc_label)
    date_label = f"Date {record_type.lower()} (YYYY-MM-DD): "
    date_val = get_valid_date(date_label)
    description = input("Description (optional, press Enter to skip): ").strip()
    if not description:
        description = "No additional description"
    contact = get_non_empty_input("Contact details (Phone / Email / Help Desk): ")

    record_id = generate_record_id(records, record_type)
    new_record = {
        "record_id": record_id,
        "record_type": record_type,
        "item_name": item_name,
        "category": category,
        "colour": colour,
        "location": location,
        "date": date_val,
        "description": description,
        "contact": contact,
        "status": "Open"
    }

    records.append(new_record)
    save_records(records)

    print(f"\nSUCCESS: {record_type}-item report saved.")
    print(f"Record ID: {record_id}")

    # If a Lost item was just reported, automatically check for possible Found matches
    if record_type == "Lost":
        print("\nChecking existing Found items for possible matches...")
        find_possible_matches(records, new_record)


def calculate_match_score(lost_item, found_item):
    """
    Rule-based scoring (0 to 5 points) comparing a Lost record and a Found record:
    - +2 points: Item name keyword overlap
    - +1 point:  Matching category (case-insensitive)
    - +1 point:  Matching or partial colour overlap
    - +1 point:  Matching or partial location overlap
    """
    score = 0

    lost_words = set(lost_item["item_name"].lower().split())
    found_words = set(found_item["item_name"].lower().split())
    if lost_words.intersection(found_words):
        score += 2

    if lost_item["category"].strip().lower() == found_item["category"].strip().lower():
        score += 1

    lost_col = lost_item["colour"].strip().lower()
    found_col = found_item["colour"].strip().lower()
    if lost_col == found_col or lost_col in found_col or found_col in lost_col:
        score += 1

    lost_loc = lost_item["location"].strip().lower()
    found_loc = found_item["location"].strip().lower()
    if lost_loc == found_loc or lost_loc in found_loc or found_loc in lost_loc:
        score += 1

    return score


def find_possible_matches(records, target_lost_item=None):
    """Rank Found items against a Lost item by rule-based match score (highest first)."""
    found_items = [r for r in records if r["record_type"] == "Found" and r["status"] == "Open"]
    if not found_items:
        print("No open Found-item records available to compare.")
        return

    if target_lost_item is None:
        print("\n--- Match Finder (Compare Against Found Items) ---")
        query_name = get_non_empty_input("Enter lost item name: ")
        query_cat = input("Enter category (optional): ").strip()
        query_col = input("Enter colour (optional): ").strip()
        query_loc = input("Enter last-seen location (optional): ").strip()
        target_lost_item = {
            "item_name": query_name,
            "category": query_cat,
            "colour": query_col,
            "location": query_loc
        }

    scored_matches = []
    for f_item in found_items:
        score = calculate_match_score(target_lost_item, f_item)
        if score >= 2:
            scored_matches.append((score, f_item))

    # Sort matches from highest score to lowest score
    scored_matches.sort(key=lambda pair: pair[0], reverse=True)

    print(f"\nSearch: lost item = '{target_lost_item['item_name']}'")
    print(f"Possible matches found: {len(scored_matches)}")

    if not scored_matches:
        print("No strong matches found yet. Check back later as new found items are logged.")
        return

    for idx, (score, item) in enumerate(scored_matches, start=1):
        print(f"{idx}) [{item['record_id']}] {item['item_name']} | Category: {item['category']} | Colour: {item['colour']}")
        print(f"   Location: {item['location']} | Date: {item['date']} | Match score: {score}/5")
        print(f"   Contact: {item['contact']}")
    print("NOTE: Matches are rule-based suggestions; ownership must be verified before handover.")


def search_and_filter(records):
    """Search records by keyword across item name, category, colour, or location."""
    if not records:
        print("\nNo records stored yet.")
        return

    print("\n--- Search and Filter Records ---")
    print("Search by item name, category, colour, or location.")
    keyword = get_non_empty_input("Enter search keyword: ").lower()

    results = []
    for rec in records:
        if (
            keyword in rec["item_name"].lower()
            or keyword in rec["category"].lower()
            or keyword in rec["colour"].lower()
            or keyword in rec["location"].lower()
        ):
            results.append(rec)

    print(f"\nMatching records found: {len(results)}")
    for rec in results:
        print(
            f"- [{rec['record_id']}] ({rec['record_type']}) {rec['item_name']} | "
            f"{rec['category']} | {rec['colour']} | {rec['location']} | "
            f"Date: {rec['date']} | Status: {rec['status']}"
        )


def view_all_reports(records):
    """Display all stored records along with summary statistics."""
    if not records:
        print("\nNo records available in the system.")
        return

    print("\n" + "=" * 72)
    print(f"{'ID':<6} {'Type':<6} {'Item Name':<18} {'Category':<12} {'Colour':<10} {'Location':<15}")
    print("-" * 72)
    for rec in records:
        print(
            f"{rec['record_id']:<6} {rec['record_type']:<6} {rec['item_name'][:17]:<18} "
            f"{rec['category'][:11]:<12} {rec['colour'][:9]:<10} {rec['location'][:14]:<15}"
        )
    print("=" * 72)

    lost_count = sum(1 for r in records if r["record_type"] == "Lost")
    found_count = sum(1 for r in records if r["record_type"] == "Found")
    unique_categories = sorted(set(r["category"].title() for r in records))
    print(f"Total Records: {len(records)} | Lost: {lost_count} | Found: {found_count}")
    print(f"Active Categories ({len(unique_categories)}): {', '.join(unique_categories)}")


def display_menu():
    """Display the main application menu."""
    print("\n" + "=" * 46)
    print("   CAMPUS LOST AND FOUND MANAGEMENT SYSTEM")
    print("=" * 46)
    print("1. Report a Lost Item")
    print("2. Report a Found Item")
    print("3. Search Records (Name / Category / Colour / Location)")
    print("4. Find Possible Matches (Rule-Based Scoring)")
    print("5. View All Reports & Summary")
    print("6. Exit")


def main():
    """Main program loop."""
    records = load_records()
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-6): ").strip()

        if choice == "1":
            report_item(records, "Lost")
        elif choice == "2":
            report_item(records, "Found")
        elif choice == "3":
            search_and_filter(records)
        elif choice == "4":
            find_possible_matches(records)
        elif choice == "5":
            view_all_reports(records)
        elif choice == "6":
            print("Saving records and exiting Campus Lost and Found System. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
