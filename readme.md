# LangGraph Chatbot with PDF RAG, Tool Usage & Multi-Threaded Memory

A powerful AI chatbot built using **LangGraph**, **LangChain**, and **Streamlit**, featuring:

* 🧠 **Multi-threaded conversations** (each with its own memory)
* 📄 **PDF ingestion + RAG** using FAISS + OpenAI Embeddings
* 🔧 **LLM tool calling** (Web search, Stock prices, Calculator, RAG retrieval)
* 💾 **Persistent memory** using SQLite Checkpointing
* 🧵 **Multiple chat sessions** with automatic title generation
* 🌐 **Real-time streaming responses**
* 🎛️ **Sidebar UI** for switching chats & uploading PDFs

This repository includes both the **backend LangGraph engine** and the **Streamlit frontend UI**.

---

## 🚀 Features

### **1. Per-thread PDF RAG**

Each conversation has its own uploaded PDF retriever:

* Upload a PDF in the sidebar
* It is indexed using FAISS
* The chatbot automatically uses the `rag_tool` for relevant questions

### **2. Multi-Thread Chat Sessions**

* Each chat thread gets a unique `thread_id`
* Every conversation is persisted in SQLite
* You can switch between chats from the sidebar
* Titles are generated automatically from the user’s first message

### **3. AI Tool Calling**

The LLM is configured with:

* `rag_tool` → answers from uploaded PDFs
* `calculator` → supports + – × ÷
* `get_stock_price` → AlphaVantage API
* `search_tool` → DuckDuckGo web search

### **4. Full Streaming UI**

* Assistant responses stream token-by-token
* Tool execution shows a “🔧 Using <tool>...” status card
* Cleanly switches back to LLM when tool is done

---

## 🏗️ Project Structure

```
.
├── langgraph_backend.py      # LangGraph workflow, tools, retriever, FAISS, RAG logic
├── app.py / streamlit_app.py # Streamlit frontend
├── chatbot.db                # SQLite checkpoint database
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### **1. Clone the repository**

```bash
git clone https://github.com/chetanshetty9/chatbot_rag_Agent.git
cd yourrepo
```

### **2. Create a virtual environment**

```bash
python -m venv venv
chatenv\Scripts\activate      # Windows
```

### **3. Install dependencies**

```bash
pip install -r requirements.txt
```

### **4. Add environment variables**

Create `.env`:

```
OPENAI_API_KEY=your_key_here
```

(Also add your AlphaVantage API key if needed.)

---

## ▶️ Running the App

Start the Streamlit frontend:

```bash
streamlit run streamlit_frontend.py
```

Or whatever your file is named.

The app will open at:

```
http://localhost:8501/
```

---

## 📁 PDF RAG Workflow

1. Upload a PDF in the sidebar
2. System ingests → splits → embeds → stores in FAISS
3. LLM automatically calls:

```
rag_tool(query="your question", thread_id=...)
```

4. The retrieved PDF text is summarized and sent back to the user

---

## 🧩 LangGraph Workflow Overview

```mermaid
flowchart TD

    A[START] --> B[Chat Node]
    B -->|Tool Call| C[Tool Node]
    C --> B
    B --> D[END]
```

---

## 🧠 Persistent Memory (SQLite)

This project uses `SqliteSaver` to store:

* Messages
* Tool interactions
* Thread metadata

This enables:

* Auto-loading previous conversations
* Switching between threads instantly
* Long-term memory per conversation

---

## 🖥️ Frontend UI (Streamlit)

The UI includes:

* Sidebar:

  * New chat
  * List of all threads
  * PDF upload per thread
* Chat panel:

  * User/assistant messages
  * Streaming tokens
  * Tool execution progress

---

## 🧪 Example Tools

### Calculator

```
{"first_num": 4, "second_num": 6, "operation": "add"}
```

### Stock Prices

```
get_stock_price("AAPL")
```

### Web Search

```
search_tool("latest AI news")
```

---

## 🛠️ Technologies Used

* **LangGraph**
* **LangChain**
* **Streamlit**
* **FAISS**
* **OpenAI API**
* **DuckDuckGo Search API**
* **AlphaVantage**
* **Python 3.10+**

---

## ⭐ If you use this project…

Please **star the repo** on GitHub — it helps visibility!
