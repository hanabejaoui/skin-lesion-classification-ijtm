# Deep Learning for Binary Skin Lesion Classification

Official research code repository for the manuscript:

**Deep Learning for Binary Skin Lesion Classification: Comparative Evaluation, External Validation, and a Web-Based Prototype Study**

**Authors:** Hana Bejaoui and Dávid Fülep  
**Affiliation:** Széchenyi István University, Győr, Hungary

## 1. Overview

This repository provides the research implementation for binary skin lesion classification using three deep learning architectures:

- ResNet-50
- EfficientNet-B0
- EfficientNet-B4

The study investigates model discrimination, sensitivity-oriented threshold selection, calibration, robustness across repeated training runs, external generalization, and integration into a web-based research prototype.

## 2. Repository Contents

The repository includes:

- Dataset preparation and lesion-disjoint partitioning code.
- Model training and fine-tuning notebooks.
- Internal evaluation and statistical analysis.
- External validation using BCN20000.
- Calibration and threshold stability analysis.
- Multiple-seed training and robustness assessment.
- Lesion-level and subgroup evaluation.
- Reference-standard and diagnostic harmonization analyses.
- Perceptual-hash overlap assessment.
- Grad-CAM visualizations.
- Web application source code and inference benchmarking.

## 3. Datasets

The study uses two publicly available dermoscopic image datasets:

| Dataset | Purpose |
|---|---|
| HAM10000 | Model development and internal evaluation |
| BCN20000 | Independent external evaluation |

Original dataset references:

- HAM10000: https://doi.org/10.1038/sdata.2018.161
- BCN20000: https://doi.org/10.1038/s41597-024-03387-w

The original images, dataset partition CSV files, prediction files and intermediate numerical results are not redistributed in this repository.

Users must obtain the datasets from their original sources and generate or supply the required intermediate files before executing the corresponding analysis notebooks.

## 4. Software Requirements

The research implementation primarily uses:

- Python
- TensorFlow and Keras
- NumPy
- Pandas
- Scikit-learn
- SciPy
- Matplotlib
- OpenCV
- Pillow

The notebooks were developed using Google Colab. Local paths and environment configurations may require adjustment.

Software-version differences and checkpoint recovery procedures associated with repeated training are documented in the manuscript.

## 5. Web-Based Research Prototype

The web application integrates the trained EfficientNet-B0 model using:

- Node.js and Express.js
- Python and TensorFlow
- SQLite
- HTML, CSS and JavaScript

The trained EfficientNet-B0 SavedModel is provided through the repository's [Releases](https://github.com/hanabejaoui/skin-lesion-classification-ijtm/releases) section.

Installation and configuration instructions are provided in the web application's README.

## 6. Reproducibility

The notebooks provide the computational implementation underlying the reported experiments and analyses.

Some notebooks require previously generated datasets, checkpoints, prediction files or intermediate results. The revision notebook also preserves experimental verification and checkpoint recovery procedures and is not intended for unattended execution of all cells.

Notebook outputs have been removed from the public copies. Exact numerical reproduction may depend on the original data partitions, software environment, random seeds and hardware configuration.

## 7. Research-Use Disclaimer

This implementation is intended exclusively for research and educational purposes.

The models and web-based prototype have not been clinically validated and must not be used for clinical diagnosis, medical decision-making or as a substitute for professional medical assessment.

## 8. Citation

If you use this repository in your research, please cite the associated manuscript and the original dataset publications.

Citation metadata is provided in `CITATION.cff`.
