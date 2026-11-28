
import sqlite3

conn = sqlite3.connect("travelmate.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS travel_packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    package_name TEXT NOT NULL,
    destination TEXT NOT NULL,
    price REAL NOT NULL,
    duration TEXT NOT NULL,
    description TEXT,
    agent_id INTEGER NOT NULL,
    FOREIGN KEY (agent_id) REFERENCES users(id)
)
""")


conn.commit()
conn.close()

print("Database created successfully!")
