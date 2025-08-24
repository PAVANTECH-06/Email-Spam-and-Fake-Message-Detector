import argparse
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from features import clean_text
from utils import save_joblib

def load_data(csv_path: str):
    df = pd.read_csv(csv_path)
    # minimal column normalization
    if "text" not in df.columns or "label" not in df.columns:
        raise ValueError("CSV must have columns: text, label")
    df = df.dropna(subset=["text","label"]).copy()
    df["text"] = df["text"].astype(str).map(clean_text)
    df["label"] = df["label"].astype(str).str.lower().map(lambda x: "spam" if x.strip()!="ham" and x.strip()!="0" else "ham")
    return df

def build_pipelines():
    vectorizer = TfidfVectorizer(max_features=30000, ngram_range=(1,2), min_df=2)
    models = {
        "LinearSVC": LinearSVC(),
        "LogReg": LogisticRegression(max_iter=2000, n_jobs=1),
        "MultinomialNB": MultinomialNB()
    }
    pipes = {name: Pipeline([("tfidf", vectorizer), ("clf", model)]) for name, model in models.items()}
    return pipes

def main(args):
    df = load_data(args.data)
    X_train, X_test, y_train, y_test = train_test_split(df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"])

    pipes = build_pipelines()
    best_name, best_pipe, best_f1 = None, None, -1.0

    # Simple hyperparameters for two models
    grids = {
        "LinearSVC": {"clf__C":[0.5, 1.0, 2.0]},
        "LogReg": {"clf__C":[0.5,1.0,2.0]},
        "MultinomialNB": {"clf__alpha":[0.5,1.0,1.5]}
    }

    for name, pipe in pipes.items():
        print(f"\n=== Tuning {name} ===")
        grid = GridSearchCV(pipe, grids[name], scoring="f1_weighted", cv=3, n_jobs=-1, verbose=1)
        grid.fit(X_train, y_train)
        y_pred = grid.predict(X_test)
        print(f"Best params: {grid.best_params_}")
        print(classification_report(y_test, y_pred, digits=4))
        f1 = grid.best_score_
        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_pipe = grid.best_estimator_

    print(f"\nSelected model: {best_name} (CV f1_weighted={best_f1:.4f})")
    # Export artifacts
    artifacts_dir = Path(args.artifacts)
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    save_joblib(best_pipe.named_steps["tfidf"], artifacts_dir/"vectorizer.joblib")
    save_joblib(best_pipe.named_steps["clf"], artifacts_dir/"model.joblib")
    print(f"Saved vectorizer + model to {artifacts_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, required=True, help="Path to CSV with columns text,label")
    parser.add_argument("--artifacts", type=str, default="artifacts", help="Where to save vectorizer/model")
    args = parser.parse_args()
    main(args)
