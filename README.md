# DocuMind: Semantic Developer Assistant

DocuMind is an AI-powered Knowledge Base assistant that uses Retrieval-Augmented Generation (RAG) to instantly answer developer questions based on local markdown and text documents.

## Project Overview and Problem Statement
Developers often spend countless hours sifting through documentation to find specific technical details, APIs, or configuration instructions. Keyword searches are often insufficient because they lack semantic understanding of the queries.

**DocuMind** solves this by leveraging **Endee**, a high-performance vector database, to provide instant semantic search over technical documentation. Users can upload their documents, which are then chunked, converted into semantic vector embeddings, and indexed into Endee. When a developer asks a question, DocuMind retrieves the most relevant documentation contexts to provide an accurate answer, complete with source citations. 

## System Design and Technical Approach
DocuMind employs a modular, decoupled architecture consisting of a Python backend and a Streamlit frontend.

- **Vector Database**: [Endee](https://github.com/endee-io/endee) provides lightning-fast semantic retrieval.
- **Embedding Model**: `sentence-transformers/all-MiniLM-L6-v2` runs locally to generate 384-dimensional dense vectors from text chunks.
- **Backend**: FastAPI manages document ingestion and retrieval logic seamlessly. Langchain's Text Splitters handle intelligent document chunking.
- **Frontend**: Streamlit offers a simple, intuitive user interface for uploading files and querying the knowledge base.

## Explanation of how Endee is used
Endee acts as the core retrieval engine of the application. The system connects to Endee securely over its HTTP API leveraging the official Python SDK `endee`. 

1. **Index Creation**: On startup, the backend automatically validates or creates an Endee index (`documind_kb`) specifying the vector dimensions (`384`) and the distance metric (`Cosine Similarity`).
2. **Ingestion (Upsert)**: When documents are uploaded, they are chunked and converted into vectors. These vectors, along with essential metadata (the original text chunk and the source filename), are bulk-upserted (`index.upsert()`) into Endee.
3. **Retrieval (Query)**: When a user submits a question, it is vectorized using the same local model. The system queries the Endee index (`index.query()`) for the Top-K nearest neighbors. Endee executes an ultra-fast semantic search to retrieve the most contextually relevant chunks which are passed to the user for answering.

## Setup and Execution Instructions

### Prerequisites
- Python 3.9+
- The Endee Vector Database running locally. (Requires Docker or Linux/macOS)

### 1. Start the Endee Vector Database
Run Endee using Docker in your terminal:
```bash
docker run -p 8080:8080 -v ./endee-data:/data --name endee-server endeeio/endee-server:latest
```
*Endee will startup instantly and listen on port `8080`.*

### 2. Setup the Python Environment
Navigate to the `documind` project directory:
```bash
cd documind
python -m venv venv
```

Activate the virtual environment:
- **Windows**: `venv\Scripts\activate`
- **Linux/Mac**: `source venv/bin/activate`

Install the required dependencies:
```bash
pip install -r requirements.txt
pip install endee
```

### 3. Run the Backend API
Start the FastAPI server (keep this terminal open):
```bash
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```

### 4. Run the Streamlit Interface
In a **new terminal** (with the active virtual environment), start the frontend UI:
```bash
streamlit run frontend/ui.py
```

### 5. Using the App
1. Open your browser to `http://localhost:8501`.
2. Use the left sidebar to upload any Markdown (`.md`) or text (`.txt`) documentation file.
3. Once ingested successfully, type a question in the main chat area to search the knowledge base using Endee's semantic search.
