
import csv
import json
import os
import time
import urllib.request
import urllib.error
import uuid

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "IJTM_web_agreement")
EXPECTED = os.path.join(DATA, "expected_predictions.csv")
OUTPUT = os.path.join(DATA, "web_agreement_results.csv")

URL = "http://localhost:3000/predict"
THRESHOLD = 0.448558

# Supply the authenticated cookie locally; never commit it.
SESSION_COOKIE = os.environ.get("IJTM_SESSION_COOKIE")
if not SESSION_COOKIE:
    raise SystemExit("Set IJTM_SESSION_COOKIE to your local authenticated session cookie.")


def predict_web(image_path):
    boundary = "----IJTM" + uuid.uuid4().hex

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    filename = os.path.basename(image_path)

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode() + image_bytes + f"\r\n--{boundary}--\r\n".encode()

    request = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Cookie": SESSION_COOKIE,
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


with open(EXPECTED, newline="", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))

results = []

for i, case in enumerate(cases, 1):
    filename = case["filename"]
    image_path = os.path.join(DATA, filename)
    offline = float(case["offline_probability"])

    print(f"[{i}/{len(cases)}] {filename}", flush=True)

    try:
        response = predict_web(image_path)
        online = float(response["positive_class_score"])

        difference = abs(offline - online)
        offline_label = "Positive lesion group" if offline >= THRESHOLD else "Negative lesion group"
        online_label = response["prediction"]

        result = {
            "filename": filename,
            "offline_probability": offline,
            "online_probability": online,
            "absolute_difference": difference,
            "offline_prediction": offline_label,
            "online_prediction": online_label,
            "classification_match": offline_label == online_label,
            "status": "SUCCESS",
        }

        print(
            f"  Offline={offline:.8f} | Online={online:.8f} "
            f"| Difference={difference:.8f} | Match={result['classification_match']}",
            flush=True,
        )

    except Exception as exc:
        result = {
            "filename": filename,
            "offline_probability": offline,
            "online_probability": "",
            "absolute_difference": "",
            "offline_prediction": "Positive lesion group" if offline >= THRESHOLD else "Negative lesion group",
            "online_prediction": "",
            "classification_match": "",
            "status": f"ERROR: {exc}",
        }
        print("  ERROR:", exc, flush=True)

    results.append(result)

    # Save progressively, including failures
    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

successful = [r for r in results if r["status"] == "SUCCESS"]

print("\nWEB AGREEMENT SUMMARY")
print("=" * 45)
print("Total images:", len(cases))
print("Successful requests:", len(successful))
print("Failed requests:", len(cases) - len(successful))

if successful:
    differences = [r["absolute_difference"] for r in successful]
    matches = [r["classification_match"] for r in successful]

    print("Mean absolute difference:", sum(differences) / len(differences))
    print("Maximum absolute difference:", max(differences))
    print("Classification agreement:", f"{100 * sum(matches) / len(matches):.2f}%")

print("Results saved:", OUTPUT)
