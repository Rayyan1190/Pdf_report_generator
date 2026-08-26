# PDF report generator

## What this is

A small backend service built for the FlyRank internship Backend Track, Week 4, Assignment A8.
It stores data in a SQLite database, shapes it with SQL aggregation queries, renders the result
into a real PDF report using a headless browser, saves that PDF to disk, and hands it out through
an API by link. The full pipeline (query, render, store, serve) runs inside a single request, no
background jobs are used.

## Dataset chosen

Option B, the bookstore dataset. The 60 book records scraped from books.toscrape.com in a prior
assignment live in `data/books.json` and are loaded into a `books` table (id, title, price, rating,
url) by the seed script.

## Project structure

```
Pdf Report Generator/
  app/
    main.py         FastAPI app and all endpoints
    database.py      sqlite connection and table setup
    reports.py       aggregation queries for the report
    render.py        html template and pdf rendering with Playwright
  data/
    books.json       scraped book records used to seed the database
  seed.py            loads books.json into report.db, safe to run twice
  test_report.py     prints get_report_data() as json
  render_test.py     renders a sample pdf to reports/test.pdf
  requirements.txt   python dependencies
  report.db          sqlite database, generated, not committed
  reports/           generated pdf files, not committed
```

## How to run it

Install dependencies and the headless browser once:

```
pip install -r requirements.txt
playwright install chromium
```

Seed the database from `data/books.json` (safe to run more than once, it clears the table first):

```
python seed.py
```

Start the API:

```
uvicorn app.main:app --reload --port 8000
```

Generate a report and download it:

```
curl.exe -i -X POST http://localhost:8000/reports
curl.exe -o my_report.pdf http://localhost:8000/reports/1/file
```

Calling `POST /reports` again on the same day returns the same report instead of making a new one.
To force a brand new report anyway, send `force: true` in the body (PowerShell needs the double
quotes escaped with backticks like this):

```
curl.exe -i -X POST http://localhost:8000/reports -H "Content-Type: application/json" -d "{`"force`": true}"
```

## Aggregation SQL

These four queries live in `get_report_data()` in `app/reports.py` and feed the report:

```sql
-- Total number of books
SELECT COUNT(*) FROM books

-- Average price across all books
SELECT AVG(price) FROM books

-- Top 5 most expensive books
SELECT title, price FROM books ORDER BY price DESC LIMIT 5

-- Number of books grouped by star rating
SELECT rating, COUNT(*) FROM books GROUP BY rating ORDER BY rating
```

## POST then download proof

```
curl.exe -i -X POST http://localhost:8000/reports
HTTP/1.1 201 Created
content-type: application/json

{"id":1,"file":"/reports/1/file"}

curl.exe -i http://localhost:8000/reports/1
HTTP/1.1 200 OK
content-type: application/json

{"id":1,"path":"reports/1.pdf","created_at":"2026-08-26T20:23:14.458011","file":"/reports/1/file"}

curl.exe -o my_report.pdf http://localhost:8000/reports/1/file
  % Total    % Received % Xferd  Average Speed  Time    Time    Time   Current
100  70045 100  70045   0      0 249.4k      0
```

## When this would move out of the request

This work should move out of the request once report generation regularly takes more than a
couple of seconds under real traffic, for example once many users click generate at the same
time or the dataset grows large enough that rendering measurably slows down every other request.

## Why the once per day check exists

This check protects against a user double clicking the generate button and ending up with two
reports and two files for the same day when only one was intended. A missing check like this is
the same class of bug as a payment system charging a customer twice for one click, which directly
costs money and trust.

## Report screenshot

Add a screenshot of page 1 of a generated PDF here before submitting:

```
![Report page one](docs/report_page_one.png)
```
