from pathlib import Path
import joblib

AI_DIR = Path(__file__).resolve().parent
MODEL_PATH = AI_DIR / "models" / "complaint_classifier_v2.joblib"

model = joblib.load(MODEL_PATH)

test_complaints = [
    # English
    ("There is a deep pothole near the school gate.", "Pothole / Road Damage"),
    ("Garbage has not been collected from our street.", "Garbage / Waste Management"),

    # Roman Hinglish
    ("Hamari gali ki street light teen din se band hai.", "Streetlight"),
    ("Nali jam hone ki wajah se sadak par pani bhar gaya hai.", "Drainage / Sewage"),

    # Devanagari Hindi
    ("हमारे मोहल्ले में पानी की पाइप टूट गई है।", "Water Leakage"),
    ("पार्क में बच्चों के खेलने वाला झूला टूट गया है।", "Other"),
]

print("Independent Model V2 Testing")
print("----------------------------")

correct = 0

for complaint, expected in test_complaints:
    predicted = model.predict([complaint])[0]
    is_correct = predicted == expected

    if is_correct:
        correct += 1

    print(f"\nComplaint: {complaint}")
    print(f"Expected:  {expected}")
    print(f"Predicted: {predicted}")
    print(f"Result:    {'PASS' if is_correct else 'FAIL'}")

print("\n----------------------------")
print(f"Correct: {correct}/{len(test_complaints)}")
print(f"Accuracy: {correct / len(test_complaints):.2%}")