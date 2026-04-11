import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import re

df = pd.read_csv("data.csv", encoding="utf-8")

def clean_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text

df["question_clean"] = df["question"].apply(clean_text)

question_answer_map = dict(zip(df["question_clean"], df["answer"]))

X = df["question_clean"]
y = df["answer"]

vectorizer = TfidfVectorizer()
X_vec = vectorizer.fit_transform(X)

model = LogisticRegression(max_iter=1000)
model.fit(X_vec, y)

def get_response(text):
    cleaned = clean_text(text)

    if cleaned == "привет":
        return "Здравствуйте! 👋 Чем я могу вам помочь?"
    if cleaned == "здравствуйте":
        return "Здравствуйте! 👋 Задайте ваш вопрос, и я постараюсь помочь."
    if cleaned == "добрый день":
        return "Добрый день! 😊 Чем могу быть полезен?"
    if cleaned == "салам":
        return "Здравствуйте! 👋 Чем я могу вам помочь?"
    if cleaned == "спасибо":
        return "Пожалуйста! 😊 Обращайтесь, если будут ещё вопросы."
    if cleaned == "пока" or cleaned == "до свидания":
        return "До свидания! 👋 Хорошего дня!"

    if cleaned in question_answer_map:
        return question_answer_map[cleaned]

    text_vec = vectorizer.transform([cleaned])
    probs = model.predict_proba(text_vec)[0]
    max_prob = max(probs)

    if max_prob < 0.35:
        return "Я не знаю точного ответа. Сейчас свяжу вас с администратором."

    return model.predict(text_vec)[0]
