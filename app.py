from flask import Flask, render_template, request, redirect, session, jsonify
from bot import get_response
import os
import uuid

app = Flask(__name__)
app.secret_key = "secret123"

ADMIN_PASSWORD = "admin123"
user_chats = {}
unanswered = []

def get_user_id():
    if "user_id" not in session:
        session["user_id"] = str(uuid.uuid4())
        session.modified = True
    return session["user_id"]

def get_user_chat():
    user_id = get_user_id()
    if user_id not in user_chats:
        user_chats[user_id] = []
    return user_chats[user_id]

@app.route("/")
def index():
    get_user_id()
    return render_template("index.html")

@app.route("/messages")
def messages():
    user_id = get_user_id()
    if user_id not in user_chats:
        user_chats[user_id] = []
    return jsonify(user_chats[user_id])

@app.route("/send", methods=["POST"])
def send():
    user_input = request.form["message"].strip()

    if not user_input:
        return jsonify({"error": "empty"}), 400

    user_id = get_user_id()

    if user_id not in user_chats:
        user_chats[user_id] = []

    user_chats[user_id].append({"sender": "Ты", "text": user_input})

    response = get_response(user_input)
    user_chats[user_id].append({"sender": "Бот", "text": response})

    if "не знаю точного ответа" in response.lower():
        already_exists = False
        for item in unanswered:
            if item["user_id"] == user_id and item["question"] == user_input:
                already_exists = True
                break

        if not already_exists:
            unanswered.append({
                "user_id": user_id,
                "question": user_input
            })

    return jsonify({"ok": True})

@app.route("/clear", methods=["POST"])
def clear():
    user_id = get_user_id()
    user_chats[user_id] = []
    return jsonify({"ok": True})

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form["password"]
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            session.modified = True
            return redirect("/admin")
    return render_template("login.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):
        return redirect("/login")

    if request.method == "POST":
        user_id = request.form["user_id"]
        question = request.form["question"]
        answer = request.form["answer"].strip()

        if user_id not in user_chats:
            user_chats[user_id] = []

        if answer:
            user_chats[user_id].append({
                "sender": "Админ",
                "text": answer
            })

        unanswered[:] = [
            item for item in unanswered
            if not (item["user_id"] == user_id and item["question"] == question)
        ]

        return redirect("/admin")

    return render_template("admin.html", questions=unanswered)

@app.route("/logout")
def logout():
    session.pop("admin", None)
    session.modified = True
    return redirect("/login")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
