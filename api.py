import os
import subprocess
import sqlite3
import pandas as pd
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from sql_engine import query_financial_sql
from rag_engine import query_financial_rag

load_dotenv()

if not os.path.exists("data/financials.db"):
    subprocess.run(["python", "setup_data.py"], check=True)

app = FastAPI(title="FinSight AI API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ACTIVE_DOC_PATH = "data/q3_financial_notes.txt"

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/overview")
def get_overview():
    conn = sqlite3.connect("data/financials.db")
    df = pd.read_sql_query("SELECT * FROM financial_records", conn)
    conn.close()
    return {
        "total_revenue": float(df["revenue"].sum()),
        "total_expenses": float(df["expenses"].sum()),
        "net_profit": float(df["profit"].sum()),
        "records": df.to_dict(orient="records"),
    }

@app.post("/api/upload")
async def upload_files(
    csv_file: UploadFile | None = File(None),
    pdf_file: UploadFile | None = File(None),
):
    global ACTIVE_DOC_PATH
    messages = []

    if csv_file and csv_file.filename:
        df = pd.read_csv(csv_file.file)
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        table_name = csv_file.filename.rsplit(".", 1)[0].lower().replace(" ", "_").replace("-", "_")
        conn = sqlite3.connect("data/financials.db")
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
        messages.append(f"Loaded SQL table: {table_name}")

    if pdf_file and pdf_file.filename:
        os.makedirs("data", exist_ok=True)
        ACTIVE_DOC_PATH = f"data/{pdf_file.filename}"
        with open(ACTIVE_DOC_PATH, "wb") as f:
            f.write(await pdf_file.read())
        messages.append(f"Indexed RAG PDF: {pdf_file.filename}")

    return {"status": "ok", "messages": messages}

@app.post("/api/analyze")
def analyze(question: str = Form(...), mode: str = Form("hybrid")):
    result = {"sql_query": None, "sql_rows": [], "sql_error": None, "rag_answer": None, "rag_sources": None}

    if mode in ("sql", "hybrid"):
        sql_code, sql_df, err = query_financial_sql(question)
        result["sql_query"] = sql_code
        result["sql_error"] = err
        if sql_df is not None:
            result["sql_rows"] = sql_df.to_dict(orient="records")

    if mode in ("rag", "hybrid"):
        rag_answer, sources = query_financial_rag(question, ACTIVE_DOC_PATH)
        result["rag_answer"] = rag_answer
        result["rag_sources"] = sources

    return result