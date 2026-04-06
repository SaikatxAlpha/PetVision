from flask import Flask, render_template, request, jsonify
import base64, random, time, os

app = Flask(__name__)

EMOTIONS = ["Calm", "Anxious", "Excited", "Aggressive"]
EMOTION_META = {
    "Calm": {
        "color": "#00e5ff",
        "icon": "🟢",
        "advice": "Animal is relaxed and comfortable. No immediate action needed.",
        "confidence_range": (80, 97)
    },
    "Anxious": {
        "color": "#ffb300",
        "icon": "🟡",
        "advice": "Animal shows signs of stress. Consider soothing interaction or environment change.",
        "confidence_range": (70, 92)
    },
    "Excited": {
        "color": "#7c4dff",
        "icon": "🔵",
        "advice": "Animal is energetic and stimulated. Provide play or exercise opportunity.",
        "confidence_range": (75, 95)
    },
    "Aggressive": {
        "color": "#ff1744",
        "icon": "🔴",
        "advice": "Animal is showing aggression. Alert caretaker immediately. Maintain distance.",
        "confidence_range": (65, 90)
    }
}

history = []

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    image_data = data.get("image", "")

    time.sleep(0.5)  # Simulate processing

    detected_emotion = random.choice(EMOTIONS)
    meta = EMOTION_META[detected_emotion]
    confidence = random.randint(*meta["confidence_range"])

    all_scores = {}
    remaining = 100 - confidence
    others = [e for e in EMOTIONS if e != detected_emotion]
    for i, e in enumerate(others):
        if i == len(others) - 1:
            all_scores[e] = remaining
        else:
            score = random.randint(1, remaining - (len(others) - i - 1))
            all_scores[e] = score
            remaining -= score
    all_scores[detected_emotion] = confidence

    entry = {
        "emotion": detected_emotion,
        "confidence": confidence,
        "color": meta["color"],
        "advice": meta["advice"],
        "icon": meta["icon"],
        "scores": all_scores,
        "timestamp": time.strftime("%H:%M:%S")
    }
    history.append(entry)
    if len(history) > 20:
        history.pop(0)

    return jsonify(entry)

@app.route("/history")
def get_history():
    return jsonify(history[-10:])

@app.route("/stats")
def get_stats():
    if not history:
        return jsonify({"total": 0, "dominant": "N/A", "breakdown": {}})
    breakdown = {}
    for h in history:
        e = h["emotion"]
        breakdown[e] = breakdown.get(e, 0) + 1
    dominant = max(breakdown, key=breakdown.get)
    return jsonify({"total": len(history), "dominant": dominant, "breakdown": breakdown})

if __name__ == "__main__":
    app.run(debug=True)