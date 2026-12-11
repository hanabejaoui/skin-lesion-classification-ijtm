
import os
import time
import threading
import psutil
import numpy as np
import tensorflow as tf

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "models", "B0_savedmodel"
)

process = psutil.Process(os.getpid())
samples = []
stop_monitor = threading.Event()

def memory_mb():
    return process.memory_info().rss / (1024 ** 2)

def monitor_memory():
    while not stop_monitor.is_set():
        samples.append(memory_mb())
        time.sleep(0.01)

baseline = memory_mb()

monitor = threading.Thread(target=monitor_memory, daemon=True)
monitor.start()

print("Loading EfficientNet-B0...", flush=True)
model = tf.saved_model.load(MODEL_PATH)
after_load = memory_mb()

signature = model.signatures["serve"]
input_spec = next(iter(signature.structured_input_signature[1].values()))
input_shape = [1 if d is None else int(d) for d in input_spec.shape]

print("Input shape:", input_shape, flush=True)

# Synthetic input measures computational memory, not diagnostic accuracy.
x = tf.zeros(input_shape, dtype=input_spec.dtype)

print("Running 20 warm-ups and 100 inference iterations...", flush=True)
for _ in range(20):
    signature(x)

after_warmup = memory_mb()

for _ in range(100):
    signature(x)

after_inference = memory_mb()

stop_monitor.set()
monitor.join()

peak = max(samples + [baseline, after_load, after_warmup, after_inference])

print("\n=== MEMORY BENCHMARK RESULTS ===")
print(f"Baseline process RAM: {baseline:.2f} MB")
print(f"After model loading: {after_load:.2f} MB")
print(f"After warm-up: {after_warmup:.2f} MB")
print(f"After inference: {after_inference:.2f} MB")
print(f"Peak observed process RAM: {peak:.2f} MB")
print(f"Peak increase above baseline: {peak - baseline:.2f} MB")
print("Measurement: Python-process RSS, sampled approximately every 10 ms")
