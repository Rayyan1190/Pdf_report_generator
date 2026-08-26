# Seed script that loads data/books.json into the books table of report.db
import json
from app.database import get_connection, create_books_table

# Path to the scraped book data
BOOKS_JSON_PATH = "data/books.json"

# Map the word form rating text to a numeric star rating
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

# Read the books json file and return the list of book records
def load_books():
    with open(BOOKS_JSON_PATH, encoding="utf8") as file:
        return json.load(file)

# Insert one clean copy of the book records into the books table
def seed_books():
    connection = get_connection()
    create_books_table(connection)
    # Delete existing rows first so running this script twice stays safe
    connection.execute("DELETE FROM books")
    books = load_books()
    for book in books:
        connection.execute(
            "INSERT INTO books (title, price, rating, url) VALUES (?, ?, ?, ?)",
            (
                book["title"],
                book["price_gbp"],
                RATING_WORDS[book["rating_text"]],
                book["product_url"],
            ),
        )
    connection.commit()
    connection.close()

if __name__ == "__main__":
    seed_books()
