# RAG-Powered Business Intelligence Chatbot

> Ask anything about your business data in plain English.
> The chatbot automatically decides whether to query the SQL 
> database or search customer reviews — powered by 
> LangChain + ChromaDB + Groq Llama 3.

![Chatbot Demo](screenshots/chatbot_demo.png)

---

## What This Does

Most BI tools require you to know SQL or use dropdown menus.
This chatbot lets anyone ask questions in plain English:

| Question Type | Example | How It's Answered |
|---|---|---|
| Data/Numbers | "What is total revenue?" | SQL Agent → SQLite |
| Reviews/Opinions | "What do customers complain about?" | ChromaDB → RAG |
| Mixed | "Which states have delivery issues?" | SQL + RAG combined |

---

## Architecture

```
User Question
      ↓
LangChain Router (SQL or RAG?)
      ↓                 ↓
SQL Agent           ChromaDB Search
(Text-to-SQL)       (Semantic Search)
      ↓                 ↓
SQLite Database     5,000 Embeddings
      ↓                 ↓
         Groq Llama 3 (70B)
              ↓
      Plain English Answer
              ↓
       Streamlit Chat UI
```

---

## Key Features

- **Intelligent routing** — automatically detects question type
- **Text-to-SQL** — converts English to SQL, executes, explains
- **Semantic search** — finds relevant reviews by meaning not keywords
- **Source transparency** — shows SQL query and raw data for every answer
- **Sentiment analysis** — breaks down positive/negative/neutral reviews
- **Session memory** — tracks conversation history
- **Query logging** — saves all queries to JSONL for audit trail

---

## Tech Stack

| Tool | Purpose |
|---|---|
| LangChain | Orchestration + routing |
| ChromaDB | Vector database for reviews |
| sentence-transformers | Free embeddings (all-MiniLM-L6-v2) |
| Groq Llama 3 70B | LLM for SQL generation + answers |
| SQLite + SQLAlchemy | Structured data storage |
| Streamlit | Chat UI |
| Pandas | Data processing |

---

## Project Structure

```
rag-bi-chatbot/
├── src/
│   ├── database.py    # Schema + SQL execution
│   ├── sql_chain.py   # Text-to-SQL pipeline
│   ├── rag_chain.py   # ChromaDB search + LLM
│   ├── chatbot.py     # Router + conversation manager
│   └── app.py         # Streamlit UI
├── notebooks/
│   ├── 01_setup_database.ipynb    # SQLite setup
│   └── 02_setup_vectorstore.ipynb # ChromaDB + embeddings
├── data/              # Output CSVs + SQLite DB
├── vectorstore/       # ChromaDB persistent storage
├── logs/              # Query history (JSONL)
├── screenshots/       # Demo screenshots
├── requirements.txt
└── README.md
```

---

## Example Questions

**Data Questions (SQL):**
- "What is the total revenue from delivered orders?"
- "What are the top 5 product categories by revenue?"
- "Which state has the most customers?"
- "What is the average delivery time?"
- "Show me monthly revenue trends"

**Review Questions (RAG):**
- "What do customers complain about most?"
- "What do customers say about delivery speed?"
- "What do people love about their purchases?"
- "How satisfied are customers with product quality?"

---

## How to Run

**1. Clone the repo**
```bash
git clone https://github.com/Harsh24Chandak/rag-bi-chatbot.git
cd rag-bi-chatbot
```

**2. Setup virtual environment**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**3. Add Groq API key**
```bash
echo GROQ_API_KEY=your_key_here > .env
```
Get a free key at: https://console.groq.com

**4. Add dataset**

Download Olist dataset from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place CSVs in `data/`

**5. Run setup notebooks**
```bash
jupyter notebook
# Run: 01_setup_database.ipynb
# Run: 02_setup_vectorstore.ipynb
```

**6. Launch chatbot**
```bash
streamlit run src/app.py
```

Open `http://localhost:8501`

---

## Dataset

- **Source**: [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Structured**: 100,000+ orders across 6 tables
- **Unstructured**: 5,000 customer reviews embedded in ChromaDB
- **Embedding model**: all-MiniLM-L6-v2 (384 dimensions)

---

## Author

**Harsh Chandak**  
Computer Engineering — KIT's College of Engineering, Kolhapur  
[LinkedIn](linkedin.com/in/harsh-chandak-170b60288) · 
[GitHub](https://github.com/Harsh24Chandak)