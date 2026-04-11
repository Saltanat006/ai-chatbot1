import pandas as pd
import re

df = pd.read_csv("data.csv", encoding="utf-8")

def clean_text(text):
    text = str(text).lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text

df["question_clean"] = df["question"].apply(clean_text)

question_answer_map = dict(zip(df["question_clean"], df["answer"]))

def get_response(text):
    cleaned = clean_text(text)

    if cleaned in question_answer_map:
        return question_answer_map[cleaned]

    for question, answer in question_answer_map.items():
        if cleaned in question or question in cleaned:
            return answer

    return "Я не знаю точного ответа. Сейчас свяжу вас с администратором."
