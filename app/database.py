# Shared sqlite connection and schema setup for report.db
import sqlite3

# Path to the sqlite database file
DB_PATH = "report.db"

# Open and return a connection to report.db
def get_connection():
    return sqlite3.connect(DB_PATH)

# Create the books table if it does not already exist
def create_books_table(connection):
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            rating INTEGER NOT NULL,
            url TEXT NOT NULL
        )
        """
    )
    connection.commit()

# Create the reports table if it does not already exist
def create_reports_table(connection):
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY,
            path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    connection.commit()
