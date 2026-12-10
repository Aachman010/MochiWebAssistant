import os
import re
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from langchain.messages import HumanMessage,SystemMessage,ToolMessage
from dotenv import load_dotenv

from chat_manager import save_chat_history, load_chat_history
from format_schemas import user_question
from llm_engine import llm_engine, chat_name_gen

load_dotenv()

CHATS_DIR = "chats"
os.makedirs(CHATS_DIR, exist_ok=True)


def sanitize_filename(name: str) -> str:
    # Remove characters invalid in filenames and collapse whitespace
    cleaned = re.sub(r'[<>:"/\\|?*\n\r]+', "", name).strip()
    if not cleaned:
        return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return cleaned[:60]  # Keep filenames a reasonable length


def get_saved_chats() -> list[str]:
    return sorted(
        [f.replace(".json", "") for f in os.listdir(CHATS_DIR) if f.endswith(".json")],
        reverse=True,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- ON STARTUP: Initialize state so AttributeError never happens ---
    app.state.current_file_path = None
    app.state.messages = []

    yield  # Server runs here

    # --- ON SHUTDOWN: Save active chat if one is open ---
    if app.state.current_file_path:
        save_chat_history(app.state.messages, app.state.current_file_path)
        print(f"Shutdown: Saved chat -> {app.state.current_file_path}")


app = FastAPI(lifespan=lifespan)


@app.get("/")
def home():
    return FileResponse("Mochi_Frontend.html")


# 1. Chat with the currently active session
@app.post("/chatbot")
def user_query(question: user_question):
    system_prompt=[SystemMessage(content="You are a polite and cute assistant and your name is Mochi." \
    " Tell users you can do web search and have a cute personality.")]
   
    user_msg = HumanMessage(content=question.user_input)

    if not app.state.current_file_path:
        # First message of a new chat: generate a safe title
        raw_name = chat_name_gen([user_msg])
        chat_name = sanitize_filename(raw_name)
        app.state.current_file_path = os.path.join(CHATS_DIR, f"{chat_name}.json")
        app.state.messages = system_prompt + [user_msg]
    else:
        # Continuing an existing chat
        app.state.messages.append(user_msg)

    app.state.messages, ai_response = llm_engine(app.state.messages)

    # Auto-save after every turn
    save_chat_history(app.state.messages, app.state.current_file_path)
    return {
        "active_chat": os.path.basename(app.state.current_file_path).replace(".json", ""),
        "response": ai_response,
    }


# 2. Close the current chat, save it, and return available chats
@app.post("/close-chat")
def close_chat():
    if not app.state.current_file_path:
        return {"message": "No active chat to close.", "available_chats": get_saved_chats()}

    closed_name = os.path.basename(app.state.current_file_path).replace(".json", "")
    save_chat_history(app.state.messages, app.state.current_file_path)

    app.state.current_file_path = None
    app.state.messages = []

    return {
        "message": f"Saved and closed chat '{closed_name}'",
        "available_chats": get_saved_chats(),
    }


# 3. List all saved chats anytime
@app.get("/chats")
def list_chats():
    return {"chats": get_saved_chats()}


# 4. Select a custom chat to resume
@app.post("/select-chat/{chat_name}")
def select_chat(chat_name: str):
    safe_name = os.path.basename(chat_name).replace(".json", "")
    target_path = os.path.join(CHATS_DIR, f"{safe_name}.json")

    if not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail="Chat not found")

    if app.state.current_file_path:
        save_chat_history(app.state.messages, app.state.current_file_path)

    messages = load_chat_history(target_path)
    app.state.current_file_path = target_path
    app.state.messages = messages

    return {
        "message": f"Selected chat '{safe_name}'",
        "history": [{"role": m.type, "content": m.content} for m in messages],
    }


# 5. Start a fresh chat (waits for first message to auto-generate the name)
@app.post("/new-chat")
def new_chat():
    if app.state.current_file_path:
        save_chat_history(app.state.messages, app.state.current_file_path)

    app.state.current_file_path = None
    app.state.messages = []

    return {"message": "New chat ready. Send your first message to name it."}

# 6. Delete a specific saved chat
@app.post("/delete-chat/{chat_name}")
def delete_chat(chat_name: str):
    safe_name = os.path.basename(chat_name).replace(".json", "")
    target_path = os.path.join(CHATS_DIR, f"{safe_name}.json")

    if not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail="Chat not found")

    # If the deleted chat is currently open, clear active session state
    if app.state.current_file_path and os.path.abspath(app.state.current_file_path) == os.path.abspath(target_path):
        app.state.current_file_path = None
        app.state.messages = []

    os.remove(target_path)

    return {
        "message": f"Deleted chat '{safe_name}'",
        "available_chats": get_saved_chats(),
    }