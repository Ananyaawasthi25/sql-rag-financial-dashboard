import sqlite3
import os

os.makedirs("data", exist_ok=True)

# 1. Create SQLite Database
conn = sqlite3.connect("data/financials.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS financial_records")
cursor.execute("""
CREATE TABLE financial_records (
    id INTEGER PRIMARY KEY,
    quarter TEXT,
    department TEXT,
    revenue REAL,
    expenses REAL,
    profit REAL
)
""")

sample_data = [
    ("Q1", "Cloud Services", 450000, 210000, 240000),
    ("Q1", "Enterprise Sales", 620000, 310000, 310000),
    ("Q1", "Marketing", 120000, 180000, -60000),
    ("Q2", "Cloud Services", 510000, 225000, 285000),
    ("Q2", "Enterprise Sales", 680000, 330000, 350000),
    ("Q2", "Marketing", 140000, 195000, -55000),
    ("Q3", "Cloud Services", 590000, 240000, 350000),
    ("Q3", "Enterprise Sales", 710000, 345000, 365000),
    ("Q3", "Marketing", 150000, 320000, -170000),
]

cursor.executemany(
    "INSERT INTO financial_records (quarter, department, revenue, expenses, profit) VALUES (?, ?, ?, ?, ?)",
    sample_data
)
conn.commit()
conn.close()

# 2. Create Sample Financial Report for RAG
notes = """
Q3 2026 EXECUTIVE FINANCIAL COMMENTARY & AUDIT NOTES:
1. Marketing Expense Spike: In Q3, Marketing expenses rose from $195k to $320k due to a one-time global product launch campaign and annual SaaS conference sponsorship ($110k).
2. Cloud Services Growth: Cloud Services profit margin improved to 59.3% following infrastructure optimization and migration to reserved instances.
3. Risk & Compliance Policy: Any departmental quarterly expense exceeding $300k requires CFO sign-off and a post-campaign ROI audit within 30 days.
4. Q4 Outlook: Management projects a 12% reduction in marketing spend while maintaining Q3 lead velocity.
"""

with open("data/q3_financial_notes.txt", "w") as f:
    f.write(notes.strip())

print("✅ SQLite database and RAG financial notes created successfully!")