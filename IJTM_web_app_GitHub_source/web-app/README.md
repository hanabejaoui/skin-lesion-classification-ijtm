# Web-based skin lesion classification research prototype

Companion source code for the IJTM manuscript ijtm-4696702,
"Deep Learning for Binary Skin Lesion Classification: Comparative Evaluation,
External Validation, and a Web-Based Prototype Study."

This is a local research and educational prototype, not a medical device,
diagnostic tool, or production-ready clinical service.

## Architecture and output

- Node.js/Express backend, SQLite user accounts, bcrypt password hashing and
  session-based authentication; HTML/CSS/JavaScript frontend.
- TensorFlow EfficientNet-B0 SavedModel inference using RGB JPEG images resized
  to 224 × 224 pixels. Each prediction starts a new Python process, loads the
  model and performs warm-up before inference.
- The positive group is MEL, BCC and AKIEC; the negative group is NV, BKL,
  DF and VASC. The threshold is 0.448558. The output score is not a calibrated
  probability of cancer. The prediction endpoint requires authentication.
- JPEG upload limit: 10 MB. Do not upload identifiable or confidential patient
  images. The prototype has not undergone a formal security or privacy audit.

## Setup (Windows, PowerShell)

Run commands from this `web-app` directory. Install Node.js/npm and a Python
version compatible with TensorFlow 2.19.0 first.

The original database initialization source `db/database.js` is included.
It creates a fresh `db/users.db` with empty tables on first launch; never copy
or distribute a populated user database. The trained model export must be
supplied separately at `ML/models/B0_savedmodel/`, containing the SavedModel
files and its `serve` signature. Model weights are not included in this
source-only export. Obtain the actual study model export before attempting
to reproduce predictions.

```powershell
npm ci
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r ML\requirements.txt
node server.js
```

Open http://localhost:3000/login.html, register a local test account and log in.
Upload an authorized JPEG image and acknowledge the research-only disclaimer.
The server uses the optional `SESSION_SECRET` environment variable or an
ephemeral random secret. The default development server is not intended for
public deployment. The server does not explicitly bind to a loopback-only address; restrict access using your local firewall or bind it to a loopback address before running on a shared network. Do not expose it to untrusted networks.

## Benchmarking

- `ML/benchmark_memory.py`: Python process RSS memory measurement, using the
  same exported model and synthetic input; run with the virtual environment's
  Python.
- The frontend records successful browser response times. In the browser
  developer console, run `downloadLatencyCSV()` to export measurements.
- `verify_web_agreement.py`: requires `IJTM_web_agreement/expected_predictions.csv`
  and the corresponding authorized JPEGs. The CSV must contain `filename` and
  `offline_probability` columns (the latter represents the offline
  positive-class score). Set `IJTM_SESSION_COOKIE` locally to the authenticated
  session cookie, run the script using Python, and clear the variable afterward.
  Never commit session cookies, user databases or private images.

## Source release notes

For the public source export, the hardcoded session cookie was removed, the
default session secret was replaced with an ephemeral random secret, and the
agreement script was aligned with the revised API field and lesion-group
labels. A debug email log was removed, `psutil` was added to the dependency
list, and documentation was updated. These are release-preparation changes,
not new benchmarking results. The inference script and threshold were
preserved unchanged. The updated agreement script has not been rerun against
the deployed model. Exact versions of unpinned Python dependencies should be
recorded from the study environment.
