# Research notebooks and analysis scripts — ijtm-4696702

This directory accompanies the manuscript **Deep Learning for Binary Skin Lesion Classification: Comparative Evaluation, External Validation, and a Web-Based Prototype Study** by Hana Bejaoui and Dávid Fülep.

## Scope and status

The notebooks are archived research code, not a fully automated reproduction pipeline. Code cells were preserved from the supplied notebook files; saved outputs, execution counts and Colab-specific metadata were removed to avoid distributing embedded images and local session information. Original filenames and SHA-256 checksums are recorded in `source_manifest.csv`. Python syntax and notebook structure were checked; the experiments were not rerun. Some historical comments and intermediate analyses remain, and the manuscript's task-specific positive/negative lesion-group definitions take precedence over older malignant/benign shorthand in source comments.

## Contents

- `01_dataset_preparation/`: exploratory analysis and lesion-disjoint HAM10000 split generation.
- `02_model_training/`: original seed-42 ResNet-50, EfficientNet-B0 and EfficientNet-B4 notebooks. The B0 notebook includes the TensorFlow SavedModel export.
- `03_internal_evaluation/`: calibration, lesion-clustered statistics, diagnosis and melanoma subgroup analyses, checkpoint and threshold checks, prevalence scenarios. These include original and intermediate analysis workflows; not all are the final revision scripts.
- `04_external_validation/`: original B0 external evaluation and final lesion-exclusion reanalysis for the 11,819-image cohort. The initial notebook is not itself the final cohort evaluation. The reanalysis script expects saved files named `BCN_EfficientNetB0_external_predictions (1).csv` and `BCN_overlap_audit (3).csv` beside it; use the corresponding verified original files rather than unrelated predictions.
- `05_gradcam/`: original Grad-CAM workflow including the four-case EfficientNet-B0 panel.
- `06_deployment_benchmark/`: model-level timing notebook; web app source and request-level benchmarking are in the separate `web-app/` directory of the repository, when uploaded.

## Environment and inputs

The notebooks were written for Google Colab with Google Drive mounted at `/content/drive`. GPU availability, package versions, archive layouts and file locations may differ in other environments. Install the necessary packages from `requirements-research.txt` and choose the TensorFlow version for the relevant experiment; the file is a dependency inventory, not a verified lockfile. The manuscript reports TensorFlow 2.19.0 for original experiments and 2.21.0 for additional runs and external inference. Colab provides its own `google.colab` package. Some notebooks use `unrar` or `unar` for archive extraction.

Obtain the original datasets from their authorized repositories: https://challenge.isic-archive.com/data/ and the corresponding HAM10000 and BCN20000 collection records. Follow their applicable data-use and attribution requirements. No raw dermoscopic images are included in this package.

The original paths include `/content/drive/MyDrive/HAM10000.rar`, `/content/drive/MyDrive/IJTM_lesion_split_v3/` (train.csv, val.csv, test.csv, split_manifest.csv), and architecture-specific checkpoint directories `IJTM_ResNet50_v3`, `IJTM_EfficientNetB0_v3`, and `IJTM_EfficientNetB4_v3`. Adapt input paths to your environment. Use the original frozen partition for exact reproduction; do not silently substitute a newly generated split. Some code writes checkpoints and outputs to these paths, so use a separate working directory and back up originals before execution.

## Materials not included in this export

The actual frozen partition CSVs, saved prediction CSVs, model checkpoints, full repeated-training code for seeds 43–45 (including recovery procedures), and final revision scripts for the three-model external comparison and additional sensitivity analyses are not included here. The original source files and outputs for these analyses must be added separately for a complete reproduction package. This archive does not establish that all materials promised in the manuscript are already available.

Research and educational use only; not a medical diagnostic tool.
