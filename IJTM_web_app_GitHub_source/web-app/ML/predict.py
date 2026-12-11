
import sys
import json
import os
import time

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
process_start = time.perf_counter()

import tensorflow as tf
from tensorflow.keras.applications.efficientnet import preprocess_input

tf.get_logger().setLevel("ERROR")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR, "models", "B0_savedmodel"
)

THRESHOLD = 0.448558
IMG_SIZE = 224

# Load exported EfficientNet-B0 SavedModel
load_start = time.perf_counter()

model = tf.saved_model.load(MODEL_PATH)
infer = model.signatures["serve"]

model_loading_ms = (
    time.perf_counter() - load_start
) * 1000


def run_inference(image_batch):
    outputs = infer(
        tf.convert_to_tensor(image_batch, dtype=tf.float32)
    )
    return next(iter(outputs.values())).numpy()


# Warm up the inference endpoint
warmup_start = time.perf_counter()

dummy = tf.zeros(
    (1, IMG_SIZE, IMG_SIZE, 3),
    dtype=tf.float32
)

_ = run_inference(dummy)

warmup_ms = (
    time.perf_counter() - warmup_start
) * 1000


def preprocess_image(image_path):
    image = tf.io.read_file(image_path)
    image = tf.image.decode_jpeg(image, channels=3)
    image = tf.image.resize(
        image, (IMG_SIZE, IMG_SIZE)
    )
    image = tf.cast(image, tf.float32)
    image = preprocess_input(image)

    return tf.expand_dims(image, axis=0)


def predict(image_path):
    # Measure image preprocessing
    start = time.perf_counter()

    image_batch = preprocess_image(image_path)

    preprocessing_ms = (
        time.perf_counter() - start
    ) * 1000

    # Measure model inference
    start = time.perf_counter()

    output = run_inference(image_batch)

    inference_ms = (
        time.perf_counter() - start
    ) * 1000

    positive_score = float(output[0][0])
    negative_score = 1.0 - positive_score

    label = (
    "Positive lesion group"
    if positive_score >= THRESHOLD
    else "Negative lesion group"
    )



    return {
        "model": "EfficientNet-B0",
        "prediction": label,
        "positive_class_score": positive_score,
        "negative_class_score": negative_score,
        "threshold": THRESHOLD,
        "disclaimer": (
            "Research classification only. "
            "The model score is not a calibrated "
            "probability of cancer or a medical diagnosis."
        ),
        "model_loading_ms": round(model_loading_ms, 2),
        "warmup_ms": round(warmup_ms, 2),
        "preprocessing_ms": round(preprocessing_ms, 2),
        "inference_latency_ms": round(inference_ms, 2),
        "python_elapsed_ms": round(
            (time.perf_counter() - process_start) * 1000, 2
        )
    }


if __name__ == "__main__":
    try:
        if len(sys.argv) < 2:
            raise ValueError("Image path not provided")

        image_path = sys.argv[1]

        if not os.path.isfile(image_path):
            raise FileNotFoundError(image_path)

        result = predict(image_path)
        print(json.dumps(result))

    except Exception as exc:
        print(
            json.dumps({"error": str(exc)}),
            file=sys.stderr
        )
        sys.exit(1)
