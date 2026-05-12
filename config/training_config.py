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

MODEL_CONFIGS = {
    'yolo11s': {
        'model_name': 'weights/yolo11s.pt',
        'params': '9.4M',
        'description': '小型模型，精度和速度平衡，推荐使用',
        'batch_size': 16,
        'img_size': 640
    }
}

TRAINING_CONFIGS = {
    'fast': {
        'epochs': 50,
        'batch_size': 16,
        'img_size': 640,
        'optimizer': 'AdamW',
        'lr0': 0.001,
        'description': '快速训练，适合初步测试'
    },
    'balanced': {
        'epochs': 100,
        'batch_size': 16,
        'img_size': 640,
        'optimizer': 'AdamW',
        'lr0': 0.001,
        'description': '平衡训练，精度和速度兼顾'
    },
    'high_accuracy': {
        'epochs': 150,
        'batch_size': 8,
        'img_size': 640,
        'optimizer': 'AdamW',
        'lr0': 0.0005,
        'description': '高精度训练，时间较长'
    },
    'ultra_accuracy': {
        'epochs': 200,
        'batch_size': 4,
        'img_size': 640,
        'optimizer': 'AdamW',
        'lr0': 0.0005,
        'description': '超高精度训练，需要更多时间'
    }
}

DATA_AUGMENTATION = {
    'mosaic': 1.0,
    'mixup': 0.0,
    'copy_paste': 0.0,
    'auto_augment': 'randaugment',
    'erasing': 0.4,
    'crop_fraction': 1.0
}