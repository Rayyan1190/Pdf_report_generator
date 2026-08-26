# Aggregation queries that turn the books table into report numbers
from app.database import get_connection

# Run all four aggregation queries and return one combined report dict
def get_report_data():
    connection = get_connection()

    # Total number of books in the table
    total_books = connection.execute("SELECT COUNT(*) FROM books").fetchone()[0]

    # Average price across all books
    average_price = connection.execute("SELECT AVG(price) FROM books").fetchone()[0]

    # Top 5 most expensive books
    top_rows = connection.execute(
        "SELECT title, price FROM books ORDER BY price DESC LIMIT 5"
    ).fetchall()
    top_expensive_books = [{"title": row[0], "price": row[1]} for row in top_rows]

    # Number of books grouped by star rating
    rating_rows = connection.execute(
        "SELECT rating, COUNT(*) FROM books GROUP BY rating ORDER BY rating"
    ).fetchall()
    books_per_rating = [{"rating": row[0], "count": row[1]} for row in rating_rows]

    connection.close()

    return {
        "total_books": total_books,
        "average_price": average_price,
        "top_expensive_books": top_expensive_books,
        "books_per_rating": books_per_rating,
    }

# Fetch every book row for the full listing table in the pdf
def get_all_books():
    connection = get_connection()
    rows = connection.execute(
        "SELECT title, price, rating FROM books ORDER BY id"
    ).fetchall()
    connection.close()
    return [{"title": row[0], "price": row[1], "rating": row[2]} for row in rows]
