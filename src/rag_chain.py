# rag_chain.py
# Searches customer reviews using semantic search
# then uses LLM to summarize findings

import os
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import warnings
warnings.filterwarnings('ignore')

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# ── Load models ────────────────────────────────────────────────
print("Loading RAG components...")

VECTORSTORE_PATH = os.path.join(
    os.path.dirname(__file__), '..', 'vectorstore'
)

# Load ChromaDB
chroma_client = chromadb.PersistentClient(path=VECTORSTORE_PATH)
collection    = chroma_client.get_collection("olist_reviews")

# Load embedding model
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# Load LLM
llm = ChatGroq(
    groq_api_key = os.getenv('GROQ_API_KEY'),
    model_name   = "llama-3.3-70b-versatile",
    temperature  = 0.3,
    max_tokens   = 600
)

print("RAG components loaded ✅")

REVIEW_SYSTEM_PROMPT = """
You are a customer insights analyst for an e-commerce company.
You have been given actual customer reviews to analyze.

Your job:
1. Answer the question based ONLY on the reviews provided
2. Quote specific customer language where relevant
3. Mention sentiment distribution if relevant
4. Give 1 actionable recommendation
5. Be specific — use actual review content, not generic statements

Keep response under 200 words.
"""


def search_reviews(query: str, n_results: int = 8) -> list:
    """
    Searches ChromaDB for reviews relevant to the query.
    Uses semantic search — finds meaning, not just keywords.
    """
    query_embedding = embedder.encode(query).tolist()

    results = collection.query(
        query_embeddings = [query_embedding],
        n_results        = n_results
    )

    reviews = []
    for doc, meta, distance in zip(
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    ):
        reviews.append({
            'text'      : doc,
            'score'     : meta.get('score', 'N/A'),
            'sentiment' : meta.get('sentiment', 'N/A'),
            'relevance' : round(1 - distance, 3)
        })

    return reviews


def answer_review_question(question: str) -> dict:
    """
    Main function: question → semantic search → LLM summary

    Step 1: Embed the question
    Step 2: Find most relevant reviews in ChromaDB
    Step 3: LLM reads reviews and answers question
    """

    # ── Step 1+2: Search reviews ──────────────────────────────
    relevant_reviews = search_reviews(question, n_results=8)

    if not relevant_reviews:
        return {
            'type'    : 'rag',
            'question': question,
            'answer'  : "No relevant reviews found.",
            'reviews' : []
        }

    # ── Format reviews for LLM ────────────────────────────────
    reviews_text = "\n\n".join([
        f"Review {i+1} "
        f"(Rating: {r['score']}/5, "
        f"Sentiment: {r['sentiment']}, "
        f"Relevance: {r['relevance']}):\n{r['text']}"
        for i, r in enumerate(relevant_reviews)
    ])

    # Sentiment summary
    sentiments = [r['sentiment'] for r in relevant_reviews]
    pos = sentiments.count('positive')
    neg = sentiments.count('negative')
    neu = sentiments.count('neutral')

    # ── Step 3: LLM answers ───────────────────────────────────
    response = llm.invoke([
        SystemMessage(content=REVIEW_SYSTEM_PROMPT),
        HumanMessage(content=f"""
Question: {question}

Sentiment breakdown of retrieved reviews:
Positive: {pos} | Negative: {neg} | Neutral: {neu}

Retrieved customer reviews:
{reviews_text}

Please answer the question based on these reviews.
""")
    ])

    return {
        'type'           : 'rag',
        'question'       : question,
        'answer'         : response.content.strip(),
        'reviews_found'  : len(relevant_reviews),
        'sentiment_breakdown': {
            'positive': pos,
            'negative': neg,
            'neutral' : neu
        },
        'top_reviews'    : relevant_reviews[:3]
    }


# ── Quick test ─────────────────────────────────────────────────
if __name__ == "__main__":
    test_questions = [
        "What do customers say about delivery speed?",
        "What are the most common complaints?",
        "What do customers love most about their purchases?"
    ]

    for q in test_questions:
        print(f"\nQ: {q}")
        result = answer_review_question(q)
        print(f"Reviews found: {result['reviews_found']}")
        print(f"Answer: {result['answer']}")
        print("-" * 50)