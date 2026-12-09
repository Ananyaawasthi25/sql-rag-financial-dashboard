import sqlite3
import pandas as pd
from langchain_google_genai import ChatGoogleGenerativeAI

def get_text(resp) -> str:
    c = getattr(resp, "content", resp)
    if isinstance(c, list):
        return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in c).strip()
    return str(c).strip()

def get_dynamic_schema(conn) -> str:
    cursor = conn.cursor()
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    return "\n\n".join([f"Table: {name}\nDDL: {ddl}" for name, ddl in tables if ddl])

def query_financial_sql(user_question: str):
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)
    conn = sqlite3.connect("data/financials.db")

    try:
        schema = get_dynamic_schema(conn)
        prompt = f"""
        You are a senior SQL data analyst. Convert the user's question into a valid SQLite SELECT query.
        Return ONLY the raw SQL query without markdown formatting, backticks, or explanations.

        Database Schema:
        {schema}

        Question: {user_question}
        """

        sql_query = get_text(llm.invoke(prompt)).replace("```sql", "").replace("```", "").strip()
        df = pd.read_sql_query(sql_query, conn)
        return sql_query, df, None
    except Exception as e:
        return locals().get("sql_query", ""), None, str(e)
    finally:
        conn.close()