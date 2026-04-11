from flask import Flask, render_template, request, redirect, session, jsonify
from bot import get_response
import os

app = Flask(__name__)
app.secret_key = "secret123"

ADMIN_PASSWORD = "admin123"
unanswered = []

def get_user_chat():
    if "chat_history" not in session:
        session["chat_history"] = []
    return session["chat_history"]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/messages")
def messages():
    return jsonify(get_user_chat())

@app.route("/send", methods=["POST"])
def send():
    user_input = request.form["message"].strip()

    if not user_input:
        return jsonify({"error": "empty"}), 400

    chat_history = get_user_chat()

    chat_history.append({"sender": "Ты", "text": user_input})

    response = get_response(user_input)
    chat_history.append({"sender": "Бот", "text": response})

    session["chat_history"] = chat_history
    session.modified = True

    if "не знаю точного ответа" in response.lower():
        if user_input not in unanswered:
            unanswered.append(user_input)

    return jsonify({"ok": True})

@app.route("/clear", methods=["POST"])
def clear():
    session["chat_history"] = []
    session.modified = True
    return jsonify({"ok": True})

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form["password"]
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/admin")
    return render_template("login.html")

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):
        return redirect("/login")

    if request.method == "POST":
        question = request.form["question"]
        answer = request.form["answer"].strip()

        if question in unanswered:
            unanswered.remove(question)

        return redirect("/admin")

    return render_template("admin.html", questions=unanswered)

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
