import os
import sqlite3
from reporter.database_manager import DatabaseManager

DB_FILE = "test_duplicate.db"
print("Running verification for Task 2.2...")
if os.path.exists(DB_FILE):
    os.remove(DB_FILE)

# Initialize DatabaseManager with a connection object
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Create schema for 'members' table
# This is crucial for the UNIQUE constraint on 'phone' to be tested.
schema = """
CREATE TABLE members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT UNIQUE,
    email TEXT,
    join_date TEXT,
    is_active INTEGER DEFAULT 1
);
"""
cursor.executescript(schema)
conn.commit()

db_manager = DatabaseManager(connection=conn)

# First add_member call - should succeed
member1_id = db_manager.add_member("First Member", "555-1234", "first@test.com")
if member1_id is None:
    print("FAILURE: Could not add the first member, which is unexpected.")
    with open("task_2_2_status.txt", "w") as f:
        f.write("FAILURE_SETUP")
    conn.close()
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    exit()

try:
    # Second add_member call with the same phone number - should raise ValueError
    db_manager.add_member("Second Member", "555-1234", "second@test.com")
    # If it reaches here, the ValueError was not raised
    print("FAILURE: ValueError was NOT raised for a duplicate phone number.")
    with open("task_2_2_status.txt", "w") as f:
        f.write("FAILURE")
except ValueError:
    print("SUCCESS: ValueError was correctly raised for a duplicate phone number.")
    with open("task_2_2_status.txt", "w") as f:
        f.write("SUCCESS")
except Exception as e:
    print(f"FAILURE: An unexpected error occurred: {e}")
    with open("task_2_2_status.txt", "w") as f:
        f.write("FAILURE_UNEXPECTED_EXCEPTION")
finally:
    conn.close() # Close the connection
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
