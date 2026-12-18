# Palm Mind AI – Document Chatbot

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
- Store document vectors in Qdrant.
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
- Support booking cancellation.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Programming Language | Python |
| LLM | Ollama (Llama 3.2 1B) |
| LLM Client | OpenAI-compatible Python SDK |
| Embedding Model | sentence-transformers/all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Conversational Memory | Redis / Memurai |
| Metadata Database | SQLite |
| ORM | SQLAlchemy |
| Testing Framework | Pytest |

## Project Structure

```text
rag-backend/
│
├── app/
│   ├── api/
│   │   ├── chat.py
│   │   ├── documents.py
│   │   └── ingestion.py
│   │
│   ├── db/
│   │   ├── database.py
│   │   └── models.py
│   │
│   ├── services/
│   │   ├── booking.py
│   │   ├── chat.py
│   │   ├── chunking.py
│   │   ├── embeddings.py
│   │   ├── extraction.py
│   │   ├── ingestion.py
│   │   ├── llm.py
│   │   ├── memory.py
│   │   ├── rag.py
│   │   └── vector_store.py
│   │
│   ├── config.py
│   ├── main.py
│   └── schemas.py
│
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Ollama
- Redis-compatible server (Redis or Memurai)
- Git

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

Copy the example environment file:

```cmd
copy .env.example .env
```

Review the `.env` file and configure the required settings.

The default configuration uses local Ollama and does not require a paid OpenAI API key.

**Important:** Never upload your actual `.env` file or API credentials to GitHub.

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
5. Upload a PDF or TXT document.
6. Select the desired chunking strategy.
7. Submit the request.

The application extracts document text, creates chunks, generates embeddings, and stores the vectors and metadata.

### Conversational Chat

Example request:

```json
{
  "conversation_id": "demo-session",
  "message": "What does the uploaded document discuss?"
}
```

The response includes the conversation ID, generated answer, intent, and source documents.

Use the same conversation ID for subsequent messages to maintain conversational context.

### Interview Booking

Users can provide their booking details through conversation.

The assistant collects missing information, validates the details, and stores confirmed bookings in SQLite.

Saved bookings can be retrieved through:

`GET /api/v1/bookings`

## Data Storage

- **Qdrant:** Stores document embeddings and associated payloads.
- **Redis:** Stores conversational history and temporary booking state.
- **SQLite:** Stores document metadata and confirmed interview bookings.

## Running Tests

Run the automated test suite from the project root:
## Running Tests

```cmd
python -m pytest -v
```

The suite has 15 tests:

- **Schemas:** valid and empty chat requests, chat responses, valid bookings, and invalid emails.
- **Chunking:** both strategies respect the chunk size.
- **Booking logic**, with the LLM replaced by a fake so no Ollama is needed: an invented name is rejected, past dates are rejected, invalid times are rejected, a bare reply is accepted as a name when the bot asked for one, a booking request is not saved as a name, and fields are requested in order.

## Notes

- The default LLM runs locally through Ollama.
- The embedding model runs locally through Sentence Transformers.
- Qdrant uses local persistent storage by default.
- Redis stores conversation history with a configured expiration period.
- Runtime databases, uploaded files, and environment secrets should not be committed to GitHub.
- The application is designed to run locally without requiring a paid OpenAI API key.

## Author

Developed as part of the Palm Mind AI technical hiring assignment.
