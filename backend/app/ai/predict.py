
from pathlib import Path
from functools import lru_cache

import joblib


AI_DIR = Path(__file__).resolve().parent
MODEL_PATH = AI_DIR / "models" / "complaint_classifier_v2.joblib"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Complaint classification model not found. "
            "Please train the model first."
        )

    return joblib.load(MODEL_PATH)


def predict_category(complaint_text: str):
    if not isinstance(complaint_text, str) or not complaint_text.strip():
        raise ValueError("Complaint text cannot be empty.")

    model = load_model()

    prediction = model.predict([complaint_text])[0]

    probabilities = model.predict_proba([complaint_text])[0]
    confidence = max(probabilities)

    return {
        "predicted_category": prediction,
        "confidence": round(float(confidence), 4)
    }


if __name__ == "__main__":
    complaint = (
        "There is a large pothole on the road "
        "causing problems for vehicles."
    )

    result = predict_category(complaint)

    print("Complaint:", complaint)
    print("Prediction:", result["predicted_category"])
    print("Confidence:", result["confidence"])
