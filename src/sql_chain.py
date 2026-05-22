# sql_chain.py
# Converts natural language questions into SQL
# then executes and returns results

import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from database import run_query, get_table_info
import re

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# ── LLM Setup ─────────────────────────────────────────────────
llm = ChatGroq(
    groq_api_key = os.getenv('GROQ_API_KEY'),
    model_name   = "llama-3.3-70b-versatile",
    temperature  = 0.0,   # zero temperature = deterministic SQL
    max_tokens   = 1000
)

SQL_SYSTEM_PROMPT = f"""
You are an expert SQL analyst for an e-commerce company.
Your job is to write correct SQLite SQL queries.

{get_table_info()}

RULES:
1. Return ONLY the SQL query — nothing else
2. No markdown, no backticks, no explanation
3. Always end with a semicolon
4. Never use DROP, DELETE, UPDATE, INSERT
5. If you cannot answer with SQL, return: SELECT 'Cannot answer this with data' AS message;
"""

EXPLAIN_SYSTEM_PROMPT = """
You are a friendly business analyst explaining data insights.
You receive a question and query results in a table format.

Your job:
1. Answer the question directly using the data
2. Highlight the most important insight in bold
3. Add 1-2 business observations
4. Keep it concise — max 5 sentences
5. Use plain English — no SQL or technical jargon
"""


def extract_sql(text: str) -> str:
    """
    Extracts clean SQL from LLM response.
    Removes markdown code blocks if present.
    """
    # Remove markdown code blocks
    text = re.sub(r'```sql\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()

    # Add semicolon if missing
    if not text.endswith(';'):
        text += ';'

    return text


def answer_sql_question(question: str) -> dict:
    """
    Main function: question → SQL → results → English answer

    Step 1: LLM generates SQL from question
    Step 2: Execute SQL against database
    Step 3: LLM explains results in plain English
    """

    # ── Step 1: Generate SQL ──────────────────────────────────
    sql_response = llm.invoke([
        SystemMessage(content=SQL_SYSTEM_PROMPT),
        HumanMessage(content=f"Question: {question}\nSQL Query:")
    ])

    raw_sql = sql_response.content.strip()
    clean_sql = extract_sql(raw_sql)

    # ── Step 2: Execute SQL ───────────────────────────────────
    results_df = run_query(clean_sql)

    # Check for errors
    if 'error' in results_df.columns:
        return {
            'type'   : 'sql',
            'question': question,
            'sql'    : clean_sql,
            'error'  : results_df['error'].iloc[0],
            'answer' : f"I couldn't execute that query: {results_df['error'].iloc[0]}"
        }

    # ── Step 3: Explain results ───────────────────────────────
    if len(results_df) == 0:
        answer = "The query returned no results."
    else:
        results_text = results_df.to_string(index=False)

        explain_response = llm.invoke([
            SystemMessage(content=EXPLAIN_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Question: {question}

Query Results:
{results_text}

Please answer the question based on this data.
""")
        ])
        answer = explain_response.content.strip()

    return {
        'type'      : 'sql',
        'question'  : question,
        'sql'       : clean_sql,
        'data'      : results_df.to_dict('records') if len(results_df) <= 20
                      else results_df.head(20).to_dict('records'),
        'row_count' : len(results_df),
        'answer'    : answer
    }


# ── Quick test ────────────────────────────────────────────────
if __name__ == "__main__":
    test_questions = [
        "What is the total revenue from delivered orders?",
        "What are the top 3 product categories by revenue?",
        "Which state has the most customers?"
    ]

    for q in test_questions:
        print(f"\nQ: {q}")
        result = answer_sql_question(q)
        print(f"SQL: {result['sql']}")
        print(f"Answer: {result['answer']}")
        print("-" * 50)