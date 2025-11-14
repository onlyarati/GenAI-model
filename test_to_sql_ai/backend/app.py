from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from db import get_db
from sql_generator import generate_sql
from validator import is_safe_select
import mysql.connector

app = FastAPI()

class QueryInput(BaseModel):
    question: str


@app.post("/query")
def ai_query(payload: QueryInput):

    natural_text = payload.question

    # Step 1: Generate SQL using LLM
    sql = generate_sql(natural_text)

    # Step 2: Check for unsupported query
    if sql.strip() == "--UNSUPPORTED_QUERY--":
        raise HTTPException(status_code=400, detail="Unsupported request")

    # Step 3: Validate SQL for safety
    if not is_safe_select(sql):
        raise HTTPException(status_code=400, detail="Unsafe SQL generated")

    # Step 4: Run SQL query
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
    except mysql.connector.Error as e:
        raise HTTPException(status_code=400, detail=f"MySQL Error: {e.msg}")
    finally:
        cursor.close()
        conn.close()

    # Step 5: Convert result to JSON format
    result = [dict(zip(columns, row)) for row in rows]

    return {
        "sql_generated": sql,
        "result": result
    }
