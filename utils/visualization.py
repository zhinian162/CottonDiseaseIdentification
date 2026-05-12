import cv2
import numpy as np
from typing import List, Dict
import matplotlib.pyplot as plt
import seaborn as sns


def draw_bounding_boxes(image: np.ndarray, boxes: List, class_names: Dict[int, str], 
                       conf_threshold: float = 0.5) -> np.ndarray:
    result_image = image.copy()
    
    for box in boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        cls_id = int(box.cls[0])
        
        if conf >= conf_threshold:
            color = (0, 255, 0)
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 2)
            
            label = f"{class_names.get(cls_id, 'Unknown')}: {conf:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(result_image, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), color, -1)
            cv2.putText(result_image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
    
    return result_image


def plot_training_curves(results_path: str):
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    results = yaml.safe_load(open(results_path, 'r'))
    
    axes[0, 0].plot(results['train']['loss'], label='Train Loss')
    axes[0, 0].plot(results['val']['loss'], label='Val Loss')
    axes[0, 0].set_title('Training and Validation Loss')
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('Loss')
    axes[0, 0].legend()
    
    axes[0, 1].plot(results['metrics']['mAP50'], label='mAP@50')
    axes[0, 1].plot(results['metrics']['mAP50-95'], label='mAP@50-95')
    axes[0, 1].set_title('Mean Average Precision')
    axes[0, 1].set_xlabel('Epoch')
    axes[0, 1].set_ylabel('mAP')
    axes[0, 1].legend()
    
    axes[1, 0].plot(results['metrics']['precision'], label='Precision')
    axes[1, 0].plot(results['metrics']['recall'], label='Recall')
    axes[1, 0].set_title('Precision and Recall')
    axes[1, 0].set_xlabel('Epoch')
    axes[1, 0].set_ylabel('Score')
    axes[1, 0].legend()
    
    axes[1, 1].plot(results['train']['lr'], label='Learning Rate')
    axes[1, 1].set_title('Learning Rate Schedule')
    axes[1, 1].set_xlabel('Epoch')
    axes[1, 1].set_ylabel('LR')
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.savefig('results/metrics/training_curves.png')
    plt.close()


def plot_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, class_names: List[str]):
    from sklearn.metrics import confusion_matrix
    
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(12, 10))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=class_names, yticklabels=class_names)
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig('results/metrics/confusion_matrix.png')
    plt.close()


def visualize_predictions(image: np.ndarray, predictions: List, class_names: Dict[int, str], 
                         save_path: str = None):
    result_image = draw_bounding_boxes(image, predictions, class_names)
    
    if save_path:
        cv2.imwrite(save_path, result_image)
    
    return result_image
