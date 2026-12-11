
const input = document.getElementById("imageInput");
const preview = document.getElementById("preview");
const predictBtn = document.getElementById("predictBtn");
const resultDiv = document.getElementById("result");
const consentCheckbox = document.getElementById("consentCheckbox");
const logoutBtn = document.getElementById("logoutBtn");

let selectedFile = null;
let latencyResults = [];

// Image selection
input.addEventListener("change", () => {
  selectedFile = input.files[0] || null;

  if (!selectedFile) {
    predictBtn.disabled = true;
    preview.style.display = "none";
    resultDiv.textContent = "";
    return;
  }

  preview.src = URL.createObjectURL(selectedFile);
  preview.style.display = "block";
  predictBtn.disabled = !consentCheckbox.checked;
  resultDiv.textContent = "";
});

// Consent
consentCheckbox.addEventListener("change", () => {
  predictBtn.disabled = !(selectedFile && consentCheckbox.checked);
});

// Prediction
predictBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  const startTime = performance.now();

  resultDiv.textContent = "⏳ Analyzing image...";
  predictBtn.disabled = true;

  const formData = new FormData();
  formData.append("image", selectedFile);

  try {
    const response = await fetch("/predict", {
      method: "POST",
      credentials: "same-origin",
      body: formData
    });

    if (response.status === 401) {
      window.location.href = "login.html";
      return;
    }

    const data = await response.json();

    if (!response.ok) {
      resultDiv.textContent =
        data.error || "Prediction failed.";
      return;
    }

    const positiveScore = Number(data.positive_class_score);
const threshold = Number(data.threshold);

if (
  !Number.isFinite(positiveScore) ||
  positiveScore < 0 ||
  positiveScore > 1 ||
  !Number.isFinite(threshold)
) {
  throw new Error("Invalid model prediction response");
}

const isPositive = positiveScore >= threshold;

const predictionLabel = isPositive
  ? "Positive lesion group"
  : "Negative lesion group";

const scorePercent = (positiveScore * 100).toFixed(2);

    
resultDiv.innerHTML = `
  <div style="
    padding: 24px;
    border-radius: 14px;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    text-align: center;
  ">
    <p style="margin: 0; font-size: 15px; color: #475569;">
      Research classification result
    </p>

    <h2 style="
      margin: 10px 0;
      color: #1e293b;
      font-size: 27px;
    ">
      ${predictionLabel}
    </h2>

    <p style="margin: 0; font-size: 16px;">
      Positive-class model score:
      <strong>${scorePercent}%</strong>
    </p>

    <p style="
      margin: 12px 0 0;
      font-size: 13px;
      color: #475569;
      line-height: 1.5;
    ">
      Positive group: MEL, BCC, AKIEC.<br>
      Negative group: NV, BKL, DF, VASC.
    </p>

    <p style="
      margin: 12px 0 0;
      font-size: 13px;
      color: #92400e;
      line-height: 1.5;
    ">
      This score is not a calibrated probability of
      cancer and does not constitute a medical diagnosis.
    </p>
  </div>
`;

    // Browser click-to-DOM-update latency
    const browserMs = performance.now() - startTime;

    const record = {
      run: latencyResults.length + 1,
      model: data.model || "Unknown",
      image_bytes: selectedFile.size,
      browser_latency_ms: Number(browserMs.toFixed(2)),
      backend_latency_ms: data.backend_latency_ms ?? null,
      python_elapsed_ms: data.python_elapsed_ms ?? null,
      model_loading_ms: data.model_loading_ms ?? null,
      warmup_ms: data.warmup_ms ?? null,
      preprocessing_ms: data.preprocessing_ms ?? null,
      inference_latency_ms: data.inference_latency_ms ?? null
    };

    latencyResults.push(record);

    console.log("Latency result:", record);
    console.log("Successful runs:", latencyResults.length);

  } catch (err) {
    console.error("Prediction error:", err);
    resultDiv.textContent =
      "Something went wrong during prediction.";
  } finally {
    predictBtn.disabled =
      !(selectedFile && consentCheckbox.checked);
  }
});

// Export latency measurements
window.downloadLatencyCSV = function () {
  if (latencyResults.length === 0) {
    console.log("No measurements collected.");
    return;
  }

  const headers = Object.keys(latencyResults[0]);

  const rows = latencyResults.map(record =>
    headers.map(key => record[key] ?? "").join(",")
  );

  const csv = [
    headers.join(","),
    ...rows
  ].join("\r\n");

  const blob = new Blob([csv], {
    type: "text/csv;charset=utf-8"
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = "IJTM_B0_web_latency.csv";
  document.body.appendChild(link);
  link.click();
  link.remove();

  setTimeout(() => URL.revokeObjectURL(url), 1000);
};

// Logout
if (logoutBtn) {
  logoutBtn.addEventListener("click", async () => {
    try {
      const response = await fetch("/logout", {
        method: "POST",
        credentials: "same-origin"
      });

      if (response.ok) {
        window.location.href = "login.html";
      } else {
        alert("Logout failed");
      }
    } catch (err) {
      console.error("Logout error:", err);
    }
  });
}
