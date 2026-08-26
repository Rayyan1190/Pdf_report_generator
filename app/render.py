# Turns report data into an html page and prints that page to a pdf file
import os
import html
from datetime import date
from playwright.sync_api import sync_playwright

# Print css that stops a table row from being sliced across a page break
PAGE_BREAK_CSS = """
table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
th, td { border: 1px solid #999; padding: 6px; text-align: left; font-size: 12px; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
"""

# Build one table row of html cells from a list of values
def build_row(values):
    cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in values)
    return f"<tr>{cells}</tr>"

# Build the full html page for the report from the aggregation data and full book list
def build_html(report, books):
    top_rows = "".join(
        build_row([book["title"], book["price"]]) for book in report["top_expensive_books"]
    )
    book_rows = "".join(
        build_row([book["title"], book["price"], book["rating"]]) for book in books
    )
    today = date.today().isoformat()

    return f"""
    <html>
    <head>
    <style>{PAGE_BREAK_CSS}</style>
    </head>
    <body>
    <h1>Bookstore report</h1>
    <p>Generated on {today}</p>
    <p>Total books: {report["total_books"]}</p>
    <p>Average price: {report["average_price"]:.2f}</p>

    <h2>Top 5 most expensive books</h2>
    <table>
    <thead><tr><th>Title</th><th>Price</th></tr></thead>
    <tbody>{top_rows}</tbody>
    </table>

    <h2>All books</h2>
    <table>
    <thead><tr><th>Title</th><th>Price</th><th>Rating</th></tr></thead>
    <tbody>{book_rows}</tbody>
    </table>
    </body>
    </html>
    """

# Launch headless chromium and print the given html string to a pdf file
def render_pdf(html_content, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.set_content(html_content)
        page.pdf(path=path, format="A4", print_background=True)
        browser.close()
