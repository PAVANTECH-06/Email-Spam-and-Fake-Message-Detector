import argparse
from utils import load_joblib
from features import clean_text

def predict(text, model_path, vectorizer_path):
    clf = load_joblib(model_path)
    vec = load_joblib(vectorizer_path)
    x = vec.transform([clean_text(text)])
    pred = clf.predict(x)[0]
    return pred

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", type=str, required=True)
    parser.add_argument("--model", type=str, default="artifacts/model.joblib")
    parser.add_argument("--vectorizer", type=str, default="artifacts/vectorizer.joblib")
    args = parser.parse_args()
    label = predict(args.text, args.model, args.vectorizer)
    print(label)
