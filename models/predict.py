from ultralytics import YOLO
from config.config import RESULTS_DIR, DEVICE
import cv2
from pathlib import Path
import uuid
import time


def predict_image(model_path, image_path, conf_threshold=0.5):
    model = YOLO(model_path)
    
    run_name = f"pred_{uuid.uuid4().hex[:8]}"
    
    inference_start = time.time()
    results = model.predict(
        source=image_path,
        conf=conf_threshold,
        device=DEVICE,
        save=True,
        save_txt=False,
        project=str(RESULTS_DIR),
        name=run_name
    )
    inference_time = time.time() - inference_start
    
    annotated_image_path = None
    if results and len(results) > 0:
        save_dir = Path(results[0].save_dir)
        if save_dir.exists():
            image_files = list(save_dir.glob("*.jpg")) + list(save_dir.glob("*.png"))
            if image_files:
                annotated_image_path = str(image_files[0])
    
    return results, annotated_image_path, inference_time


def predict_video(model_path, video_path, conf_threshold=0.5):
    model = YOLO(model_path)
    
    results = model.predict(
        source=video_path,
        conf=conf_threshold,
        device=DEVICE,
        save=True,
        stream=True
    )
    
    return results


if __name__ == "__main__":
    model_weights = str(RESULTS_DIR / "ablation_study" / "exp2_sppf" / "weights" / "best.pt")
    test_image = "data/raw/test_image.jpg"
    
    if Path(model_weights).exists():
        results, annotated_path = predict_image(model_weights, test_image)
        print(f"检测到 {len(results[0].boxes)} 个目标")
        print(f"标注图片路径: {annotated_path}")
    else:
        print("模型文件不存在，请先训练模型")
