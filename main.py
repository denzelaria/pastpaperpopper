from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from worksheet import generate_worksheet
import sqlite3, json
import psycopg

app = FastAPI()

@app.get('/')
def root():
    return {}

@app.get('/worksheet/{subject}')
def read_item(subject: str):
    file_path = "worksheet.pdf"
    try:
        # no ms return yet
        count = generate_worksheet(subject, ["3.1","3.2"])
        return FileResponse(
            path=file_path,
            media_type="application/pdf",
            filename="worksheet.pdf"
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,content={"error" : f"{str(e)}"}
        )