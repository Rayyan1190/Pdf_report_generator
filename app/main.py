# FastAPI app entry point for the pdf report generator service
from datetime import datetime, date
from fastapi import FastAPI, HTTPException, Body
from fastapi.responses import FileResponse, JSONResponse

from app.database import get_connection, create_books_table, create_reports_table
from app.reports import get_report_data, get_all_books
from app.render import build_html, render_pdf

# Create the FastAPI application instance
app = FastAPI()

# Make sure the required tables exist before the app starts handling requests
def ensure_tables():
    connection = get_connection()
    create_books_table(connection)
    create_reports_table(connection)
    connection.close()

ensure_tables()

# Health check endpoint to confirm the server is running
@app.get("/health")
def health():
    return {"status": "ok"}

# Run the full query render store pipeline, or reuse today's report unless force is set
@app.post("/reports")
def create_report(payload: dict | None = Body(default=None)):
    force = bool(payload.get("force")) if payload else False
    connection = get_connection()
    today = date.today().isoformat()

    # Reuse the newest report from today instead of generating a duplicate
    if not force:
        existing = connection.execute(
            "SELECT id FROM reports WHERE created_at LIKE ? ORDER BY id DESC LIMIT 1",
            (f"{today}%",),
        ).fetchone()
        if existing is not None:
            report_id = existing[0]
            connection.close()
            return JSONResponse(
                status_code=200,
                content={"id": report_id, "file": f"/reports/{report_id}/file"},
            )

    now = datetime.now().isoformat()

    # Insert a placeholder row first so we get an id to name the pdf file after
    cursor = connection.execute(
        "INSERT INTO reports (path, created_at) VALUES (?, ?)", ("", now)
    )
    report_id = cursor.lastrowid
    path = f"reports/{report_id}.pdf"

    # Query the data and render it to a pdf file on disk
    report = get_report_data()
    books = get_all_books()
    html_content = build_html(report, books)
    render_pdf(html_content, path)

    # Save the final file path now that the pdf has been written
    connection.execute("UPDATE reports SET path = ? WHERE id = ?", (path, report_id))
    connection.commit()
    connection.close()

    return JSONResponse(
        status_code=201,
        content={"id": report_id, "file": f"/reports/{report_id}/file"},
    )

# Return the report row including its file link, or 404 if it does not exist
@app.get("/reports/{report_id}")
def get_report(report_id: int):
    connection = get_connection()
    row = connection.execute(
        "SELECT id, path, created_at FROM reports WHERE id = ?", (report_id,)
    ).fetchone()
    connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Report not found")

    return {
        "id": row[0],
        "path": row[1],
        "created_at": row[2],
        "file": f"/reports/{row[0]}/file",
    }

# Serve the pdf file itself from disk, or 404 if the report does not exist
@app.get("/reports/{report_id}/file")
def get_report_file(report_id: int):
    connection = get_connection()
    row = connection.execute(
        "SELECT path FROM reports WHERE id = ?", (report_id,)
    ).fetchone()
    connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(row[0], media_type="application/pdf")
