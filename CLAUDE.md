# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A full-stack RAG (Retrieval-Augmented Generation) chatbot system for querying course materials. Python/FastAPI backend with vanilla JavaScript frontend.

## Development Commands

```bash
# Install dependencies
uv sync

# Run the application (from project root)
./run.sh

# Or manually (from backend directory)
cd backend
uv run uvicorn app:app --reload --port 8000
```

**Endpoints:**
- Web interface: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs

## Architecture

```
backend/
├── app.py              # FastAPI entrypoint, serves API + static frontend
├── rag_system.py       # Main orchestrator: coordinates all components
├── document_processor.py   # Parses docs, chunks text (800 chars, 100 overlap)
├── vector_store.py     # ChromaDB wrapper, embedding via all-MiniLM-L6-v2
├── ai_generator.py     # Claude API integration (claude-sonnet-4-20250514)
├── search_tools.py     # Tool definitions for Claude tool-calling
├── session_manager.py  # Conversation history per session
├── config.py           # All configuration constants
└── models.py           # Pydantic models: Course, Lesson, CourseChunk

frontend/
├── index.html          # Single-page chat interface
├── script.js           # Client-side logic, session management
└── style.css

docs/                   # Course materials (loaded on startup)
```

**Data flow:** User query → FastAPI → RAGSystem.query() → VectorStore search → AIGenerator (Claude with tools) → Response with sources

## Key API Endpoints

- `POST /api/query` - Submit question with `session_id` for multi-turn conversation
- `GET /api/courses` - Returns course metadata and statistics

## Configuration

All settings in `backend/config.py`:
- `CHUNK_SIZE` / `CHUNK_OVERLAP` - Text chunking parameters
- `MAX_RESULTS` - Number of search results per query
- `MAX_HISTORY` - Conversation messages retained
- `CHROMA_PATH` - Vector database location (`./chroma_db`)

Environment: `.env` file in root with `ANTHROPIC_API_KEY`

## Adding Course Materials

Place text files in `docs/` folder. Documents are auto-loaded on startup. Supports TXT, PDF, DOCX formats.
