import os
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Database schema (very important for accurate SQL)
SCHEMA = """
Table: services
Columns:
  id (int)
  category (varchar)
  amount (decimal)
  service_date (date)
"""

SYSTEM_PROMPT = """
You are an expert MySQL generator.
Convert the user request into a valid MySQL SELECT query.
Use only the given table and columns.
Return ONLY the SQL query. No explanation.
If impossible, return: --UNSUPPORTED_QUERY--
"""

def generate_sql(natural_text: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Schema:\n{SCHEMA}\n\nUser request: {natural_text}"
        }
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini-free",
        messages=messages
    )

    sql_query = response.choices[0].message.content.strip()
    return sql_query
