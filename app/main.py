# FastAPI app entry point for the pdf report generator service
from fastapi import FastAPI

# Create the FastAPI application instance
app = FastAPI()

# Health check endpoint to confirm the server is running
@app.get("/health")
def health():
    return {"status": "ok"}
