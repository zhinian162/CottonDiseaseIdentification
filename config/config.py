import os
import torch
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
UTILS_DIR = PROJECT_ROOT / "utils"
CONFIG_DIR = PROJECT_ROOT / "config"
API_DIR = PROJECT_ROOT / "api"
RESULTS_DIR = PROJECT_ROOT / "results"
TESTS_DIR = PROJECT_ROOT / "tests"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
ANNOTATIONS_DIR = DATA_DIR / "annotations"
WEIGHTS_DIR = RESULTS_DIR / "weights"
METRICS_DIR = RESULTS_DIR / "metrics"

DATASET_CONFIG = CONFIG_DIR / "dataset.yaml"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

BATCH_SIZE = 16
EPOCHS = 100
IMG_SIZE = 640
LEARNING_RATE = 0.001
