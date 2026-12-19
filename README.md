
# Enterprise RAG Agent

An AI-powered enterprise knowledge assistant that uses Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and intelligent agent workflows to answer questions from enterprise documents.

## Overview

Enterprise RAG Agent is designed to help organizations retrieve and understand information from internal documents using natural language queries.

The system combines document ingestion, text chunking, embeddings, vector search, retrieval, and LLM-based response generation.

## Key Features

- Retrieval-Augmented Generation (RAG)
- Document ingestion and processing
- Semantic search and vector retrieval
- LLM-powered question answering
- LangGraph-based agent workflows
- Conversation memory
- REST API backend
- Interactive web interface
- Automated evaluation and testing

## Architecture

```mermaid
flowchart TD
    A[Enterprise Documents] --> B[Document Ingestion]
    B --> C[Text Chunking]
    C --> D[Embedding Generation]
    D --> E[(ChromaDB Vector Store)]

    F[User Query] --> G[Application Interface]
    G --> H[LangGraph Agent]

    H --> I{Tool Routing}

    I -->|RAG| J[Document Retrieval]
    I -->|Calculator| K[Calculator]
    I -->|RAG + Calculator| J

    E --> J
    J --> L[Groq LLM]
    K --> L

    L --> M[Context-Aware Response]
    M --> G


## Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| LLM | Groq API |
| Agent Framework | LangGraph |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Evaluation | Custom evaluation framework |

## Project Structure

```text
Enterprise-RAG-Agent/
|
├── data/
│   └── raw/
├── evaluation/
│   ├── evaluate.py
│   ├── evaluation_report.json
│   └── test_cases.json
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── src/
│   ├── agent/
│   ├── api/
│   ├── auth/
│   ├── database/
│   ├── ingestion/
│   ├── memory/
│   └── retrieval/
├── ui/
├── app.py
├── ingest.py
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/kataakhil5/Enterprise-RAG-Agent.git
cd Enterprise-RAG-Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your API keys or `.env` file.

## Running the Project

Run the application using the appropriate entry point configured in the project.

Document ingestion:

```bash
python ingest.py
```

## Evaluation

The project includes an evaluation framework with test cases and evaluation reports to assess answer quality and system performance.

## Future Improvements

- Docker containerization
- Cloud deployment
- Advanced RAG evaluation
- Improved observability
- Production-grade authentication
- Scalable document processing

## Author

**Akhil**

GitHub: https://github.com/kataakhil5

---

If you find this project interesting, feel free to explore the repository.
