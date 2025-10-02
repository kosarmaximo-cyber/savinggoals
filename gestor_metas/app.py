from flask import Flask, render_template, request, redirect, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = "metas.json"

# -----------------------
# Funciones auxiliares
# -----------------------
def load_goals():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_goals(goals):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(goals, f, indent=4, ensure_ascii=False)

# -----------------------
# Rutas principales
# -----------------------
@app.route("/")
def index():
    goals = load_goals()
    today = datetime.now().date()
    for goal in goals:
        deadline = datetime.strptime(goal["deadline"], "%Y-%m-%d").date()
        goal["days_left"] = (deadline - today).days
        goal["progress_percentage"] = round((goal["saved"] / goal["total"]) * 100, 1)
    return render_template("index.html", goals=goals)

@app.route("/add_goal", methods=["POST"])
def add_goal():
    name = request.form["name"]
    total = float(request.form["total"])
    deadline = request.form["deadline"]

    goals = load_goals()
    goals.append({
        "id": len(goals) + 1,
        "name": name,
        "total": total,
        "saved": 0,
        "deadline": deadline,
        "created_at": datetime.now().strftime("%Y-%m-%d")
    })
    save_goals(goals)
    return redirect("/")

@app.route("/add_money/<int:goal_id>", methods=["POST"])
def add_money(goal_id):
    amount = float(request.form["amount"])
    goals = load_goals()
    for goal in goals:
        if goal["id"] == goal_id:
            goal["saved"] += amount
            break
    save_goals(goals)
    return redirect("/")

@app.route("/delete/<int:goal_id>")
def delete_goal(goal_id):
    goals = load_goals()
    goals = [g for g in goals if g["id"] != goal_id]
    save_goals(goals)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
