# LLM-Based Source Code Retrieval

A semantic code search engine that lets you search across GitHub repositories using natural language. It uses an LLM to generate descriptions for each code file, stores them as vector embeddings in Pinecone, and serves results through a ChatGPT-style web interface.

## How It Works

1. GitHub repositories are cloned locally
2. Each source file is summarized by an LLM (Meta-Llama-3.3-70B via SambaNova)
3. Summaries + metadata are embedded using Cohere and stored in Pinecone
4. A Flask API accepts natural language queries and returns the most relevant files
5. A simple HTML frontend displays results in a chat interface

## Tech Stack

- **Backend:** Python, Flask
- **LLM:** Meta-Llama-3.3-70B-Instruct (SambaNova)
- **Embeddings:** Cohere `embed-english-v3.0`
- **Vector DB:** Pinecone
- **Frontend:** HTML + Tailwind CSS

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Fill in your API keys in `.env`:

```
PINECONE_API_KEY=...
COHERE_API_KEY=...
SAMBANOVA_API_KEY=...
```

### 3. Configure repositories

Edit `config.py` to add the GitHub repositories you want to index:

```python
REPOSITORIES = [
    "https://github.com/username/repo",
]
```

### 4. Clone repositories

```bash
python clone.py
```

### 5. Generate and index embeddings

```bash
python descriptions.py
```

### 6. Start the backend

```bash
python app.py
```

### 7. Open the frontend

Open `frontend/index.html` in your browser and start searching.

## License

MIT, see [LICENSE](LICENSE).
