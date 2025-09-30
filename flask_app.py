import os
from uuid import uuid4
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session
from langchain.chains import ConversationChain
from langchain.chains.conversation.memory import ConversationBufferWindowMemory
from langchain_groq import ChatGroq

load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
DEFAULT_MODEL = "mixtral-8x7b-32768"
DEFAULT_TEMP = 0.4
DEFAULT_MEM_K = 5


# ----------------------
# Conversation utilities
# ----------------------
def _ensure_conversations():
    """Initialize conversations storage in the session if missing."""
    if "conversations" not in session:
        session["conversations"] = {}
        # Create an initial conversation
        conv_id = _create_conversation(title="New chat")
        session["active_conv_id"] = conv_id


def _create_conversation(title: str = "New chat") -> str:
    conv_id = uuid4().hex
    session.setdefault("conversations", {})
    session["conversations"][conv_id] = {
        "id": conv_id,
        "title": title,
        "history": [],
    }
    return conv_id


def _get_active_conversation():
    _ensure_conversations()
    convs = session.get("conversations", {})
    active_id = session.get("active_conv_id")
    # If active missing or stale, make one
    if not active_id or active_id not in convs:
        active_id = _create_conversation(title="New chat")
        session["active_conv_id"] = active_id
    return convs[active_id]


def get_llm(model: str, temperature: float):
    return ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name=model,
        temperature=temperature,
    )


def build_memory(mem_k: int, history: list):
    memory = ConversationBufferWindowMemory(k=mem_k)
    # Rehydrate memory from stored history (simple user->assistant pairing)
    for i in range(0, len(history) - 1):
        if history[i].get("role") == "user" and history[i + 1].get("role") == "assistant":
            memory.save_context(
                {"input": history[i]["content"]},
                {"output": history[i + 1]["content"]},
            )
    return memory


@app.route("/")
def index():
    # Initialize session defaults
    _ensure_conversations()
    session.setdefault("mem_k", DEFAULT_MEM_K)
    session.setdefault("temperature", DEFAULT_TEMP)
    session.setdefault("model", DEFAULT_MODEL)
    return render_template("index.html")


@app.route("/api/history", methods=["GET"]) 
def get_history():
    conv = _get_active_conversation()
    return jsonify({
        "active_id": conv["id"],
        "title": conv.get("title", "New chat"),
        "history": conv.get("history", []),
        "mem_k": session.get("mem_k", DEFAULT_MEM_K),
        "temperature": session.get("temperature", DEFAULT_TEMP),
        "model": session.get("model", DEFAULT_MODEL),
    })


@app.route("/api/settings", methods=["POST"]) 
def update_settings():
    data = request.get_json(force=True)
    # Update settings from client
    mem_k = int(data.get("mem_k", session.get("mem_k", DEFAULT_MEM_K)))
    temperature = float(data.get("temperature", session.get("temperature", DEFAULT_TEMP)))
    model = data.get("model", session.get("model", DEFAULT_MODEL))

    session["mem_k"] = mem_k
    session["temperature"] = temperature
    session["model"] = model
    return jsonify({"ok": True})


@app.route("/api/chat", methods=["POST"]) 
def chat():
    data = request.get_json(force=True)
    message = data.get("message", "").strip()
    clear = bool(data.get("clear", False))

    conv = _get_active_conversation()
    history = conv.get("history", [])

    if clear:
        conv["history"] = []
        return jsonify({"history": []})

    if not message:
        return jsonify({"error": "Message is empty"}), 400

    # Append user message
    history.append({"role": "user", "content": message})

    # Prepare LLM & memory
    mem_k = session.get("mem_k", DEFAULT_MEM_K)
    temperature = session.get("temperature", DEFAULT_TEMP)
    model = session.get("model", DEFAULT_MODEL)

    memory = build_memory(mem_k, history)
    llm = get_llm(model, temperature)
    conversation = ConversationChain(llm=llm, memory=memory)

    result = conversation(message)
    assistant_text = result.get("response", "")

    history.append({"role": "assistant", "content": assistant_text})
    conv["history"] = history

    return jsonify({"history": history})


# ----------------------
# Conversation management APIs
# ----------------------
@app.route("/api/conversations", methods=["GET"])
def list_conversations():
    _ensure_conversations()
    convs = session.get("conversations", {})
    active_id = session.get("active_conv_id")
    items = []
    for c in convs.values():
        last = c.get("history", [])[-1]["content"] if c.get("history") else ""
        items.append({
            "id": c["id"],
            "title": c.get("title", "New chat"),
            "preview": (last[:64] + "…") if last and len(last) > 64 else last,
        })
    return jsonify({"active_id": active_id, "conversations": items})


@app.route("/api/conversations", methods=["POST"])
def create_conversation_route():
    _ensure_conversations()
    title = (request.get_json(silent=True) or {}).get("title", "New chat")
    conv_id = _create_conversation(title=title)
    session["active_conv_id"] = conv_id
    return jsonify({"id": conv_id})


@app.route("/api/conversations/set_active", methods=["POST"])
def set_active_conversation():
    _ensure_conversations()
    data = request.get_json(force=True)
    conv_id = data.get("id")
    if not conv_id:
        return jsonify({"error": "Missing id"}), 400
    if conv_id not in session.get("conversations", {}):
        return jsonify({"error": "Conversation not found"}), 404
    session["active_conv_id"] = conv_id
    return jsonify({"ok": True})


@app.route("/api/conversations/<conv_id>", methods=["PATCH"])
def rename_conversation(conv_id: str):
    _ensure_conversations()
    data = request.get_json(force=True)
    title = data.get("title", "").strip()
    convs = session.get("conversations", {})
    if conv_id not in convs:
        return jsonify({"error": "Conversation not found"}), 404
    if not title:
        return jsonify({"error": "Title required"}), 400
    convs[conv_id]["title"] = title
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)