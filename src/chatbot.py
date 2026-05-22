# chatbot.py
# The main chatbot brain
# Routes questions to SQL or RAG based on content
# Maintains conversation history

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sql_chain    import answer_sql_question
from rag_chain    import answer_review_question

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# ── Router LLM ────────────────────────────────────────────────
router_llm = ChatGroq(
    groq_api_key = os.getenv('GROQ_API_KEY'),
    model_name   = "llama-3.3-70b-versatile",
    temperature  = 0.0,
    max_tokens   = 10
)

ROUTER_PROMPT = """
You are a query router. Classify the question into one of two categories:

SQL - Use when the question asks about:
- Numbers, counts, totals, averages
- Revenue, orders, sales, prices
- Rankings, top N, best/worst
- Time trends, monthly/yearly data
- Specific states, cities, categories
- Delivery times as statistics

RAG - Use when the question asks about:
- Customer opinions, feelings, experiences
- Reviews, feedback, complaints, praise
- What customers say, think, feel
- Satisfaction, dissatisfaction
- Product quality opinions
- Service experience descriptions

Reply with ONLY one word: SQL or RAG
"""


def route_question(question: str) -> str:
    """
    Decides whether to use SQL or RAG for this question.
    Returns 'SQL' or 'RAG'.
    """
    response = router_llm.invoke([
        SystemMessage(content=ROUTER_PROMPT),
        HumanMessage(content=f"Question: {question}")
    ])

    route = response.content.strip().upper()

    # Fallback if unexpected response
    if route not in ['SQL', 'RAG']:
        # Default: check for review keywords
        review_keywords = [
            'customers say', 'opinion', 'review', 'complaint',
            'feedback', 'experience', 'feel', 'think', 'love',
            'hate', 'satisfied', 'disappointed', 'quality'
        ]
        q_lower = question.lower()
        route = 'RAG' if any(
            kw in q_lower for kw in review_keywords
        ) else 'SQL'

    return route


class BIChatbot:
    """
    Main chatbot class.
    Maintains conversation history and routes questions.
    """

    def __init__(self):
        self.conversation_history = []
        self.query_count          = 0
        self.sql_count            = 0
        self.rag_count            = 0
        self.log_path             = os.path.join(
            os.path.dirname(__file__), '..', 'logs', 'queries.jsonl'
        )
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        print("BI Chatbot initialized ✅")

    def chat(self, question: str) -> dict:
        """
        Main chat function.
        Takes a question → routes it → returns answer.
        """
        self.query_count += 1
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # ── Route the question ────────────────────────────────
        route = route_question(question)

        # ── Get answer ────────────────────────────────────────
        if route == 'SQL':
            self.sql_count += 1
            result = answer_sql_question(question)
        else:
            self.rag_count += 1
            result = answer_review_question(question)

        # ── Add metadata ──────────────────────────────────────
        result['route']     = route
        result['timestamp'] = timestamp
        result['query_num'] = self.query_count

        # ── Save to history ───────────────────────────────────
        self.conversation_history.append({
            'question': question,
            'route'   : route,
            'answer'  : result['answer'],
            'time'    : timestamp
        })

        # ── Log to file ───────────────────────────────────────
        with open(self.log_path, 'a') as f:
            log_entry = {
                'timestamp': timestamp,
                'question' : question,
                'route'    : route,
                'answer'   : result['answer'][:200]
            }
            f.write(json.dumps(log_entry) + '\n')

        return result

    def get_stats(self) -> dict:
        """Returns chatbot usage statistics."""
        return {
            'total_queries': self.query_count,
            'sql_queries'  : self.sql_count,
            'rag_queries'  : self.rag_count,
            'history_count': len(self.conversation_history)
        }

    def clear_history(self):
        """Clears conversation history."""
        self.conversation_history = []
        print("History cleared ✅")


# ── Test the chatbot ──────────────────────────────────────────
if __name__ == "__main__":
    bot = BIChatbot()

    test_questions = [
        # SQL questions
        "What is the total revenue from all delivered orders?",
        "What are the top 5 product categories by revenue?",
        "Which Brazilian state has the most customers?",
        "What is the average delivery time in days?",

        # RAG questions
        "What do customers complain about most?",
        "What do customers say about product quality?",
    ]

    print("=" * 55)
    print("  BI CHATBOT TEST")
    print("=" * 55)

    for question in test_questions:
        print(f"\n{'─'*55}")
        print(f"Q: {question}")

        result = bot.chat(question)

        print(f"Route : {result['route']}")

        if result['route'] == 'SQL' and 'sql' in result:
            print(f"SQL   : {result['sql'][:80]}...")

        print(f"\nAnswer: {result['answer']}")

    print(f"\n{'='*55}")
    print("STATS:", bot.get_stats())