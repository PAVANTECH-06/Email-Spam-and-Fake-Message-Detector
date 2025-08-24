from flask import Flask, request, jsonify
from utils import load_joblib
from features import clean_text

app = Flask(__name__)
model = load_joblib("artifacts/model.joblib")
vectorizer = load_joblib("artifacts/vectorizer.joblib")

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True)
    text = data.get("text","")
    x = vectorizer.transform([clean_text(text)])
    pred = model.predict(x)[0]
    return jsonify({"label": pred})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
