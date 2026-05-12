from ultralytics import YOLO
from config.config import WEIGHTS_DIR
import torch


def export_model(model_path, export_format="onnx"):
    model = YOLO(model_path)
    
    export_path = model.export(
        format=export_format,
        simplify=True,
        opset=12
    )
    
    print(f"模型已导出到: {export_path}")
    return export_path


if __name__ == "__main__":
    model_weights = str(WEIGHTS_DIR / "cotton_disease_detection" / "weights" / "best.pt")
    
    if Path(model_weights).exists():
        export_model(model_weights, "onnx")
    else:
        print("模型文件不存在，请先训练模型")
