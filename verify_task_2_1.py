import os
import sqlite3
from reporter.database_manager import DatabaseManager

DB_FILE = "test_renewal.db"
print("Running verification for Task 2.1...")
if os.path.exists(DB_FILE): os.remove(DB_FILE)

# Create a single connection to be used throughout the script
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Define and execute schema creation
schema = """
CREATE TABLE members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT UNIQUE NOT NULL,
    email TEXT,
    join_date TEXT,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE group_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    duration_days INTEGER,
    default_amount REAL,
    display_name TEXT UNIQUE NOT NULL,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE group_class_memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER,
    plan_id INTEGER,
    start_date TEXT,
    end_date TEXT,
    amount_paid REAL,
    purchase_date TEXT,
    membership_type TEXT,
    is_active INTEGER DEFAULT 1,
    FOREIGN KEY (member_id) REFERENCES members (id),
    FOREIGN KEY (plan_id) REFERENCES group_plans (id)
);
"""
cursor.executescript(schema)
conn.commit()

db_manager = DatabaseManager(connection=conn)

member_id = db_manager.add_member("Test Member", "555-0101", "test@test.com")
if member_id is None:
    print("FAILURE: Could not create member.")
    with open("task_2_1_status.txt", "w") as f: f.write("FAILURE_MEMBER_CREATION")
    conn.close()
    if os.path.exists(DB_FILE): os.remove(DB_FILE)
    exit()

plan_id = db_manager.add_group_plan("Test Plan", 30, 100.0) # duration_days, default_amount
if plan_id is None:
    print("FAILURE: Could not create group plan.")
    with open("task_2_1_status.txt", "w") as f: f.write("FAILURE_PLAN_CREATION")
    conn.close()
    if os.path.exists(DB_FILE): os.remove(DB_FILE)
    exit()

db_manager.create_group_class_membership(member_id, plan_id, "2025-06-16", 50.0) # Should be New
db_manager.create_group_class_membership(member_id, plan_id, "2025-07-16", 50.0) # Should be Renewal

results = [row[0] for row in conn.cursor().execute("SELECT membership_type FROM group_class_memberships ORDER BY start_date")]
conn.close()

if results == ["New", "Renewal"]:
    print("SUCCESS: Membership types are correctly assigned as 'New' then 'Renewal'.")
    with open("task_2_1_status.txt", "w") as f:
        f.write("SUCCESS")
else:
    print(f"FAILURE: Expected ['New', 'Renewal'], but got {results}.")
    with open("task_2_1_status.txt", "w") as f:
        f.write("FAILURE")

if os.path.exists(DB_FILE): os.remove(DB_FILE)
