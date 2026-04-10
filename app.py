from flask import Flask, render_template, request, redirect, session, jsonify
from bot import get_response
import os

app = Flask(__name__)
app.secret_key = "secret123"

chat_history = []
unanswered = []
admin_replies = []

ADMIN_PASSWORD = "admin123"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/messages")
def messages():
    return jsonify(chat_history)

@app.route("/send", methods=["POST"])
def send():
    user_input = request.form["message"].strip()

    if not user_input:
        return jsonify({"error": "empty"}), 400

    chat_history.append(("Ты", user_input))

    response = get_response(user_input)
    chat_history.append(("Бот", response))

    if "не знаю точного ответа" in response.lower():
        unanswered.append(user_input)

    return jsonify({"ok": True})

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin"):
        return redirect("/login")

    if request.method == "POST":
        question = request.form["question"]
        answer = request.form["answer"].strip()

        if answer:
            admin_replies.append((question, answer))
            chat_history.append(("Админ", answer))

        if question in unanswered:
            unanswered.remove(question)

        return redirect("/admin")

    return render_template("admin.html", questions=unanswered)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form["password"]
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/admin")
    return render_template("login.html")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=True)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)