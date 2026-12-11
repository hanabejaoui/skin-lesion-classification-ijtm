# Revision analyses — IJTM-4696702

This notebook is the original iterative Colab research workflow, with saved outputs and nonessential metadata removed for public sharing. All 48 original code cells are retained in their original order. It is an archival record, not a clean one-click executable pipeline.

## Contents

- Cells 1–10: setup, checkpoint and split verification, threshold analyses and threshold stability.
- Cells 11–30: additional training, diagnostics, checkpoint recovery and intermediate robustness analyses.
- Cell 32: final four-seed verification (Step 30.4 V3, seeds 42–45).
- Cell 33: supplementary-results export.
- Cells 34–42: melanoma errors, lesion-level evaluation, reference standards, harmonization, calibration, subgroup and dataset-shift analyses.
- Cells 43–48: external three-model comparison and perceptual-hash sensitivity analyses.

Cell numbers refer to the original notebook (one-based). Earlier attempts are preserved for provenance; the original saved outputs contained errors in cells 7, 31 and 41. Do not treat those attempts as completed analyses. Cell 32 is the later four-seed audit; cell 31 is its earlier version.

## Running the notebook

Do not use Run all. Inspect the intended cell, its preceding setup, required inputs and output paths. Some cells train models, recover interrupted runs, write results, and delete or replace incomplete downloaded archives. Use a separate working copy of the experiment files. The notebook assumes Google Colab, mounted Google Drive, original dataset archives, partition manifests, saved checkpoints and intermediate predictions/results. These are not bundled here. GPU availability and the original software environments affect reproducibility. Use the manuscript and supplementary material for the actual reported results and training/recovery limitations. No raw dermoscopic images or weights are included in this archive.

Source code is unchanged; no experiments were rerun during repository preparation. A credential-pattern scan is not a comprehensive security audit.
