# Mochi — AI Web Research & Multi-Chat Assistant

Mochi is a lightweight, full-stack AI research assistant powered by **FastAPI**, **LangChain**, and live web search. It features a warm, editorial single-file web interface, automatic conversation naming, and persistent multi-chat history stored locally as JSON.

---

## Features

- **Live Web Search:** Fetches up-to-date information from the web to answer current-event and research queries.
- **Multi-Chat Memory:** Maintains separate conversation histories stored locally in `chats/`, allowing you to switch between threads seamlessly.
- **Auto-Named Conversations:** Automatically generates a short, descriptive title on the first message of every new chat.
- **Session Lifecycle Management:** Uses FastAPI `lifespan` events to initialize server state cleanly and auto-save active conversations on shutdown.
- **Zero-Build Frontend:** Served directly by FastAPI via `FileResponse` (`Mochi_Frontend.html`) with Markdown rendering, code-block copy buttons, live chat filtering, and one-click thread deletion.

---

## Project Structure

```text
mochiai/
├── README.md
└── MochiAssistant/
    ├── .env                  # Local API keys (ignored by Git)
    ├── .gitignore
    ├── main.py               # FastAPI server & REST endpoints
    ├── llm_engine.py         # LangChain LLM, web search & title generator
    ├── chat_manager.py       # JSON chat history save/load utilities
    ├── format_schemas.py     # Pydantic request/response schemas
    ├── Mochi_Frontend.html   # Single-file web UI
    └── chats/                # Auto-created folder for saved JSON threads
