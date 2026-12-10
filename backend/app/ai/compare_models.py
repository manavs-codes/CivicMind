from pathlib import Path
import joblib

AI_DIR = Path(__file__).resolve().parent
MODEL_DIR = AI_DIR / "models"

MODEL_V1 = joblib.load(MODEL_DIR / "complaint_classifier.joblib")
MODEL_V2 = joblib.load(MODEL_DIR / "complaint_classifier_v2.joblib")

test_complaints = [
    (
        "There is a deep pothole near the school gate.",
        "Pothole / Road Damage"
    ),
    (
        "Garbage has not been collected from our street.",
        "Garbage / Waste Management"
    ),
    (
        "Hamari gali ki street light teen din se band hai.",
        "Streetlight"
    ),
    (
        "Nali jam hone ki wajah se sadak par pani bhar gaya hai.",
        "Drainage / Sewage"
    ),
    (
        "हमारे मोहल्ले में पानी की पाइप टूट गई है।",
        "Water Leakage"
    ),
    (
        "पार्क में बच्चों के खेलने वाला झूला टूट गया है।",
        "Other"
    )
]

models = {
    "Model V1": MODEL_V1,
    "Model V2": MODEL_V2
}

results = {name: 0 for name in models}

for complaint, expected in test_complaints:
    print(f"\nComplaint: {complaint}")
    print(f"Expected: {expected}")

    for name, model in models.items():
        prediction = model.predict([complaint])[0]
        correct = prediction == expected

        if correct:
            results[name] += 1

        print(
            f"{name}: {prediction} "
            f"({'PASS' if correct else 'FAIL'})"
        )

print("\n========== FINAL COMPARISON ==========")

for name, correct in results.items():
    accuracy = correct / len(test_complaints) * 100
    print(
        f"{name}: {correct}/{len(test_complaints)} "
        f"({accuracy:.2f}%)"
    )