C:\rag-test>type .env.example
# Palm Mind AI ΓÇô Document Chatbot

An AI-powered document chatbot built with **FastAPI, Retrieval-Augmented Generation (RAG), Qdrant, Redis, SQLite, and Ollama**.

The application allows users to upload PDF and TXT documents, ask questions based on document content, maintain conversational history, and book interviews through a conversational interface.

## Features

### 1. Document Ingestion
- Upload PDF and TXT documents.
- Extract text from uploaded documents.
- Support two selectable chunking strategies:
  - Fixed-size chunking
  - Sentence-based chunking
- Generate vector embeddings using Sentence Transformers.
- Store document vectors and associated payloads in Qdrant.
- Store document metadata in SQLite.

### 2. Conversational RAG
- Retrieve relevant document chunks using vector similarity search.
- Generate context-aware answers using an LLM.
- Maintain multi-turn conversation history using Redis.
- Return source document names with answers.

### 3. Interview Booking
- Collect interview details conversationally:
  - Full name
  - Email address
  - Booking date
  - Booking time
- Validate booking information.
- Store confirmed bookings in SQLite.
- Retrieve saved bookings through an API.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Programming Language | Python 3.10+ |
| LLM | Ollama (Llama 3.2 1B) |
| LLM Client | OpenAI-compatible Python SDK |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Conversational Memory | Redis / Memurai |
| Metadata Database | SQLite |
| ORM | SQLAlchemy |
| Configuration | Pydantic Settings |
| Testing Framework | Pytest |

## Project Structure

```text
rag-backend/
Γöé
Γö£ΓöÇΓöÇ app/
Γöé   Γö£ΓöÇΓöÇ api/
Γöé   Γöé   Γö£ΓöÇΓöÇ chat.py
Γöé   Γöé   Γö£ΓöÇΓöÇ documents.py
Γöé   Γöé   ΓööΓöÇΓöÇ ingestion.py
Γöé   Γöé
Γöé   Γö£ΓöÇΓöÇ db/
Γöé   Γöé   Γö£ΓöÇΓöÇ database.py
Γöé   Γöé   ΓööΓöÇΓöÇ models.py
Γöé   Γöé
Γöé   Γö£ΓöÇΓöÇ services/
Γöé   Γöé   Γö£ΓöÇΓöÇ booking.py
Γöé   Γöé   Γö£ΓöÇΓöÇ chat.py
Γöé   Γöé   Γö£ΓöÇΓöÇ chunking.py
Γöé   Γöé   Γö£ΓöÇΓöÇ embeddings.py
Γöé   Γöé   Γö£ΓöÇΓöÇ extraction.py
Γöé   Γöé   Γö£ΓöÇΓöÇ ingestion.py
Γöé   Γöé   Γö£ΓöÇΓöÇ llm.py
Γöé   Γöé   Γö£ΓöÇΓöÇ memory.py
Γöé   Γöé   Γö£ΓöÇΓöÇ rag.py
Γöé   Γöé   ΓööΓöÇΓöÇ vector_store.py
Γöé   Γöé
Γöé   Γö£ΓöÇΓöÇ config.py
Γöé   Γö£ΓöÇΓöÇ main.py
Γöé   ΓööΓöÇΓöÇ schemas.py
Γöé
Γö£ΓöÇΓöÇ tests/
Γö£ΓöÇΓöÇ .env.example
Γö£ΓöÇΓöÇ .gitignore
Γö£ΓöÇΓöÇ requirements.txt
ΓööΓöÇΓöÇ README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Ollama
- Redis-compatible server (Redis or Memurai)

### 1. Clone the repository

```bash
git clone https://github.com/iamNeer/rag-backend.git
cd rag-backend
```

### 2. Create and activate a virtual environment

For Windows:

```cmd
python -m venv neer
neer\Scripts\activate
```

### 3. Install dependencies

```cmd
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local environment file from the example:

```cmd
copy .env.example .env
```

Review `.env` and update settings if necessary.

The default configuration uses local Ollama and does not require a paid OpenAI API key.

### 5. Set up Ollama

Install Ollama and download the model:

```cmd
ollama pull llama3.2:1b
```

Make sure the Ollama service is running.

### 6. Start Redis

Start your Redis-compatible service.

For Windows users, Memurai can be used as a Redis-compatible alternative.

### 7. Run the application

From the project root:

```cmd
python -m uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## Environment Configuration

The application reads its configuration from `.env` using Pydantic Settings.

| Variable | Description | Default Value |
|---|---|---|
| `LLM_BASE_URL` | Base URL for the LLM API | `http://localhost:11434/v1` |
| `LLM_MODEL` | Language model used for responses | `llama3.2:1b` |
| `LLM_API_KEY` | API key or compatible-server credential | `ollama` |
| `EMBEDDING_MODEL` | Local embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| `QDRANT_URL` | Qdrant server URL; empty uses local storage | Empty |
| `QDRANT_API_KEY` | Qdrant server authentication key | Empty |
| `QDRANT_PATH` | Local Qdrant storage directory | `./qdrant_data` |
| `QDRANT_COLLECTION` | Qdrant collection name | `documents` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `DATABASE_URL` | SQLAlchemy database connection URL | `sqlite:///./app.db` |

The default configuration is designed for local development:

- Ollama runs the language model locally.
- Sentence Transformers generates embeddings locally.
- Qdrant uses local persistent storage when no server URL is configured.
- Redis stores conversational history and temporary booking state.
- SQLite stores document metadata and confirmed interview bookings.

**Security:** Never commit your actual `.env` file or credentials to GitHub.

## API Documentation

FastAPI provides interactive API documentation through Swagger UI:

`http://127.0.0.1:8000/docs`

### Main Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check application status |
| POST | `/api/v1/documents` | Upload and ingest documents |
| POST | `/api/v1/chat` | Chat with the document assistant |
| DELETE | `/api/v1/chat/{conversation_id}` | Clear a conversation |
| GET | `/api/v1/bookings` | Retrieve interview bookings |

### Document Ingestion

The document ingestion endpoint accepts a multipart/form-data request containing:

| Parameter | Description |
|---|---|
| `file` | PDF or TXT document |
| `strategy` | Chunking strategy: `fixed` or `sentence` |
| `chunk_size` | Chunk size |
| `chunk_overlap` | Chunk overlap |

To test document ingestion:

1. Start the FastAPI application.
2. Open `http://127.0.0.1:8000/docs`.
3. Expand `POST /api/v1/documents`.
4. Select **Try it out**.
5. Upload a PDF or TXT file.
6. Select the chunking strategy and other parameters.
7. Submit the request.

### Conversational Chat

Example request:

```json
{
  "conversation_id": "demo-session",
  "message": "What does the uploaded document discuss?"
}
```

The response provides the generated answer, conversation information, intent, and source documents according to the API response schema.

Use the same conversation ID for subsequent messages to maintain conversational context.

### Interview Booking

Users can provide their booking details conversationally.

The assistant collects missing information, validates the details, and stores confirmed bookings in SQLite.

Saved bookings can be retrieved through:

`GET /api/v1/bookings`

## Data Storage

| Storage | Purpose |
|---|---|
| Qdrant | Document embeddings and associated payloads |
| Redis | Conversation history and temporary booking state |
| SQLite | Document metadata and confirmed bookings |

## Running Tests

Run the automated test suite from the project root:

## Running Tests

```cmd
python -m pytest -v
```

The suite has 15 tests, all passing:

- **Schemas:** valid and empty chat requests, chat responses, valid bookings, and invalid emails.
- **Chunking:** the supported chunking strategies.
- **Booking logic**, with the LLM replaced by a fake so no Ollama is needed: an invented name is rejected, past dates are rejected, invalid times are rejected, a bare reply is accepted as a name when the bot asked for one, a booking request is not saved as a name, and fields are requested in order.

The upload and chat endpoints are not covered by automated tests, because they need Ollama and Redis running.

## Notes

- The default LLM runs locally through Ollama.
- The embedding model runs locally through Sentence Transformers.
- Qdrant supports local persistent storage or a configured server.
- Redis manages conversational history with a configured expiration period.
- Runtime databases, uploaded files, and environment secrets should not be committed to GitHub.
- A paid OpenAI API key is not required with the default local Ollama configuration.

## Author

Developed as part of the Palm Mind AI technical hiring assignment.

C:\rag-test>