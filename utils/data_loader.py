import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple
import yaml


def load_images_from_directory(directory: Path, extensions: List[str] = None) -> List[Path]:
    if extensions is None:
        extensions = ['.jpg', '.jpeg', '.png', '.bmp']
    
    images = []
    for ext in extensions:
        images.extend(directory.glob(f"*{ext}"))
        images.extend(directory.glob(f"*{ext.upper()}"))
    
    return sorted(images)


def resize_image(image: np.ndarray, target_size: Tuple[int, int] = (640, 640)) -> np.ndarray:
    return cv2.resize(image, target_size)


def normalize_image(image: np.ndarray) -> np.ndarray:
    return image.astype(np.float32) / 255.0


def augment_image(image: np.ndarray) -> np.ndarray:
    if np.random.rand() > 0.5:
        image = cv2.flip(image, 1)
    
    if np.random.rand() > 0.5:
        angle = np.random.randint(-15, 15)
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        image = cv2.warpAffine(image, M, (w, h))
    
    return image


def split_dataset(images: List[Path], train_ratio: float = 0.8, val_ratio: float = 0.1) -> Tuple[List[Path], List[Path], List[Path]]:
    np.random.shuffle(images)
    
    total = len(images)
    train_end = int(total * train_ratio)
    val_end = train_end + int(total * val_ratio)
    
    train_images = images[:train_end]
    val_images = images[train_end:val_end]
    test_images = images[val_end:]
    
    return train_images, val_images, test_images
