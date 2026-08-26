# Tiny test script that renders the current report data to reports/test.pdf
from app.reports import get_report_data, get_all_books
from app.render import build_html, render_pdf

if __name__ == "__main__":
    report = get_report_data()
    books = get_all_books()
    html_content = build_html(report, books)
    render_pdf(html_content, "reports/test.pdf")
    print("Saved reports/test.pdf")
