

from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
)


# Project paths
AI_DIR = Path(__file__).resolve().parent
DATASET_PATH = AI_DIR / "datasets" / "complaints.csv"
MODEL_DIR = AI_DIR / "models"
MODEL_PATH = MODEL_DIR / "complaint_classifier_v2.joblib"


def train_model():
    # 1. Load dataset
    print("Loading complaint dataset...")

    data = pd.read_csv(DATASET_PATH)

    X = data["text"]
    y = data["category"]

    print(f"Total examples: {len(data)}")
    print(f"Categories: {y.nunique()}")

    # 2. Split dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # 3. Create ML pipeline
    model = Pipeline([
        (
            "tfidf",
            
             TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2)
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced"
            )
        )
    ])

    # 4. Train model
    print("\nTraining complaint classifier...")
    model.fit(X_train, y_train)

    # 5. Evaluate model
    predictions = model.predict(X_test)
    # Evaluate performance by writing script
    hindi_mask = X_test.str.contains(r'[\u0900-\u097F]', na=False)

    print("\nLanguage-wise Evaluation")
    print("------------------------")

    for label, mask in [
        ("Devanagari Hindi", hindi_mask),
        ("English / Roman Hinglish", ~hindi_mask)
    ]:
        if mask.sum() > 0:
            score = accuracy_score(y_test[mask], predictions[mask])
            print(f"{label}: {score:.2%} ({mask.sum()} samples)")
        else:
            print(f"{label}: No test samples")

    accuracy = accuracy_score(y_test, predictions)
    weighted_f1 = f1_score(
        y_test,
        predictions,
        average="weighted"
    )
    print("\nModel Evaluation")
    print("----------------")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Weighted F1-Score: {weighted_f1:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    # 6. Save trained model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print(f"\nModel saved successfully at: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
