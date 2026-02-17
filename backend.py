from flask import Flask, request, jsonify
import csv
import random
from difflib import SequenceMatcher

app = Flask(__name__)

# -----------------------------
# Load Questions from CSV
# -----------------------------
def load_questions(domain):
    file_name = f"{domain}_questions.csv"
    questions = []

    try:
        with open(file_name, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                questions.append({
                    "question": row["question"],
                    "answer": row["answer"]
                })
    except FileNotFoundError:
        return []

    return questions


# -----------------------------
# Answer Scoring Logic
# -----------------------------
def score_answer(user_answer, correct_answer):
    if not user_answer.strip():
        return 0, "No answer provided"

    similarity = SequenceMatcher(
        None,
        user_answer.lower(),
        correct_answer.lower()
    ).ratio()

    if similarity >= 0.8:
        return 5, "Excellent"
    elif similarity >= 0.6:
        return 4, "Good"
    elif similarity >= 0.4:
        return 3, "Fair"
    elif similarity >= 0.2:
        return 2, "Poor"
    else:
        return 1, "Very Poor"


# -----------------------------
# Generate Interview Questions
# -----------------------------
@app.route("/generate", methods=["POST"])
def generate_questions():
    data = request.json
    domain = data.get("domain")

    questions = load_questions(domain)

    if not questions:
        return jsonify({"error": "No questions found"}), 404

    selected = random.sample(questions, min(5, len(questions)))

    return jsonify({"questions": selected})


# -----------------------------
# Submit Answers
# -----------------------------
@app.route("/submit", methods=["POST"])
def submit_answers():
    data = request.json
    responses = data.get("responses")

    results = []
    total_score = 0

    for r in responses:
        score, feedback = score_answer(
            r["user_answer"],
            r["correct_answer"]
        )

        total_score += score

        results.append({
            "question": r["question"],
            "score": score,
            "feedback": feedback
        })

    percentage = (total_score / (len(results) * 5)) * 100

    if percentage >= 80:
        level = "Excellent"
    elif percentage >= 60:
        level = "Good"
    elif percentage >= 40:
        level = "Average"
    else:
        level = "Needs Improvement"

    return jsonify({
        "results": results,
        "total_score": total_score,
        "percentage": round(percentage, 2),
        "performance_level": level
    })


if __name__ == "__main__":
    app.run(debug=True)
