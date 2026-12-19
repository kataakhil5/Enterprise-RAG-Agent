# Enterprise RAG Agent 🚀

**An intelligent enterprise knowledge assistant powered by Retrieval-Augmented Generation (RAG), Large Language Models, LangGraph, and ChromaDB.**

Enterprise RAG Agent is an AI-powered knowledge assistant designed to help users retrieve information from enterprise documents through natural language queries. It combines semantic search, document processing, intelligent agent orchestration, and LLM-powered response generation to provide context-aware answers.

---

## 🎯 Project Overview

Traditional document search systems rely on keyword matching and manual information retrieval. Enterprise RAG Agent uses Retrieval-Augmented Generation to retrieve relevant document context and generate meaningful answers using an LLM.

The system also supports intelligent tool routing, conversation memory, document ingestion, and evaluation workflows.

## ✨ Key Features

- **Retrieval-Augmented Generation:** Retrieves relevant information from enterprise documents.
- **Document Ingestion:** Processes PDF and text-based documents.
- **Semantic Search:** Finds relevant information using embeddings and vector search.
- **AI Agent Orchestration:** Uses LangGraph to route queries between different tools.
- **LLM Integration:** Uses Groq API for language model inference.
- **Conversation Memory:** Maintains conversational context.
- **Calculator Tool:** Supports numerical queries through tool-based execution.
- **REST API:** Provides backend API functionality.
- **Authentication:** Includes authentication and dependency modules.
- **Evaluation Framework:** Includes test cases and evaluation reports.
- **Interactive Interface:** Provides a user-facing application.

---

## 🏗️ System Architecture

The following diagram illustrates the high-level architecture of the system.

```mermaid
flowchart TD
    A["Enterprise Documents"] --> B["Document Ingestion"]
    B --> C["Text Extraction and Chunking"]
    C --> D["Embedding Generation"]
    D --> E[("ChromaDB Vector Store")]

    U["User Query"] --> F["Application Interface"]
    F --> G["LangGraph Agent"]

    G --> H{"Tool Routing"}

    H -->|"RAG"| I["Document Retrieval"]
    H -->|"Calculator"| J["Calculator Tool"]
    H -->|"RAG + Calculator"| I

    E --> I
    I --> K["Context Construction"]
    J --> L["LLM Processing"]
    K --> L

    L --> M["Groq LLM"]
    M --> N["Context-Aware Response"]
    N --> F

    G <--> O[("Conversation Memory")]
```

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| LLM Provider | Groq |
| Agent Framework | LangGraph |
| AI Architecture | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| Embeddings | Embedding models |
| Backend API | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Application Interface | Streamlit |
| Database | SQLite |
| Evaluation | Custom evaluation framework |

---

## 📂 Project Structure

```text
Enterprise-RAG-Agent/
│
├── assets/
│   └── images/
│
├── data/
│   └── raw/
│
├── evaluation/
│   ├── evaluate.py
│   ├── evaluation_report.json
│   └── test_cases.json
│
├── frontend/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
├── src/
│   ├── agent/
│   │   ├── agent.py
│   │   └── agent_backup.py
│   │
│   ├── api/
│   │   └── main.py
│   │
│   ├── auth/
│   │   ├── auth.py
│   │   ├── dependencies.py
│   │   └── routes.py
│   │
│   ├── database/
│   │   └── database.py
│   │
│   ├── ingestion/
│   │   ├── chunker.py
│   │   ├── embedder.py
│   │   └── loader.py
│   │
│   ├── memory/
│   │   └── memory_store.py
│   │
│   └── retrieval/
│       ├── rag.py
│       ├── retriever.py
│       └── vector_store.py
│
├── ui/
│   └── style.css
│
├── app.py
├── ingest.py
├── requirements.txt
├── test_groq.py
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/kataakhil5/Enterprise-RAG-Agent.git

cd Enterprise-RAG-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your actual Groq API key.

**Security:** Never upload your `.env` file, API keys, or other sensitive credentials to GitHub.

---

## ▶️ Running the Application

### Document Ingestion

Run the ingestion script:

```bash
python ingest.py
```

### Streamlit Application

```bash
streamlit run app.py
```

### FastAPI Backend

```bash
uvicorn src.api.main:app --reload
```

After starting the API, access the interactive API documentation at:

```text
http://127.0.0.1:8000/docs
```

*Note: These commands assume the corresponding entry points and dependencies are configured as shown.*

---

## 🧠 Agent Workflow

The LangGraph agent supports three query-routing paths:

| Route | Purpose |
|---|---|
| RAG | Retrieves information from enterprise documents |
| CALCULATOR | Handles numerical calculations |
| RAG + CALCULATOR | Combines document retrieval and calculations |

This allows the system to select an appropriate processing path depending on the user's query.

---

## 📊 Evaluation

The project includes an evaluation module containing:

- Evaluation scripts
- Test cases
- Evaluation reports

The evaluation framework is intended to assess the quality and reliability of generated answers.

---

## 🔐 Security Considerations

- API keys are stored in environment variables.
- Sensitive configuration files are excluded through `.gitignore`.
- Authentication-related modules are included in the backend.
- Local database files and vector database storage are excluded from Git tracking.

---

## 🚀 Future Improvements

- Docker containerization.
- Cloud deployment.
- Advanced RAG evaluation and benchmarking.
- Improved retrieval and reranking.
- Production-grade authentication and authorization.
- Monitoring, logging, and observability.
- Scalable document ingestion.
- Automated CI/CD pipelines.

---

## 👨‍💻 Author

**Akhil**

GitHub: [@kataakhil5](https://github.com/kataakhil5)

### Project Repository

[Enterprise-RAG-Agent](https://github.com/kataakhil5/Enterprise-RAG-Agent)

---

⭐ If you find this project interesting, consider giving the repository a star!
