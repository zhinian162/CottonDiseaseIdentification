import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from ultralytics import YOLO
from config.config import WEIGHTS_DIR, DEVICE
from config.training_config import MODEL_CONFIGS, TRAINING_CONFIGS, DATA_AUGMENTATION
import torch
from utils.download_model import download_model


def download_model_if_needed(model_name):
    weights_dir = project_root / "weights"
    weights_dir.mkdir(exist_ok=True)
    
    model_path = weights_dir / model_name
    
    if not model_path.exists():
        print(f"模型文件 {model_name} 不存在，尝试下载...")
        try:
            clean_name = model_name.replace('weights/', '').replace('.pt', '')
            downloaded_path = download_model(clean_name)
            if downloaded_path:
                print(f"模型 {model_name} 下载成功!")
                return str(downloaded_path)
            else:
                return None
        except Exception as e:
            print(f"下载失败: {e}")
            print(f"请手动下载 {model_name} 到 weights 目录")
            return None
    else:
        print(f"使用已有模型: {model_path}")
        return str(model_path)


def train_model(
    model_type='yolo11s',
    training_config='balanced',
    custom_epochs=None,
    custom_batch_size=None,
    custom_img_size=None
):
    model_config = MODEL_CONFIGS[model_type]
    train_config = TRAINING_CONFIGS[training_config]
    
    model_name = model_config['model_name']
    model_path = download_model_if_needed(model_name)
    
    if not model_path:
        return None
    
    print(f"\n{'='*60}")
    print(f"训练配置:")
    print(f"{'='*60}")
    print(f"模型类型: {model_type} ({model_config['description']})")
    print(f"参数量: {model_config['params']}")
    print(f"训练策略: {training_config} ({train_config['description']})")
    print(f"Epochs: {custom_epochs or train_config['epochs']}")
    print(f"Batch Size: {custom_batch_size or train_config['batch_size']}")
    print(f"Image Size: {custom_img_size or train_config['img_size']}")
    print(f"Optimizer: {train_config['optimizer']}")
    print(f"Learning Rate: {train_config['lr0']}")
    print(f"设备: {DEVICE}")
    print(f"{'='*60}\n")
    
    model = YOLO(model_path)
    
    epochs = custom_epochs or train_config['epochs']
    batch_size = custom_batch_size or train_config['batch_size']
    img_size = custom_img_size or train_config['img_size']
    
    results = model.train(
        data=str(project_root / "config" / "dataset.yaml"),
        epochs=epochs,
        batch=batch_size,
        imgsz=img_size,
        device=DEVICE,
        project=str(WEIGHTS_DIR.parent),
        name=f"cotton_disease_{model_type}_{training_config}",
        exist_ok=True,
        optimizer=train_config['optimizer'],
        lr0=train_config['lr0'],
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=3,
        warmup_momentum=0.8,
        warmup_bias_lr=0.1,
        box=7.5,
        cls=0.5,
        dfl=1.5,
        mosaic=DATA_AUGMENTATION['mosaic'],
        mixup=DATA_AUGMENTATION['mixup'],
        copy_paste=DATA_AUGMENTATION['copy_paste'],
        auto_augment=DATA_AUGMENTATION['auto_augment'],
        erasing=DATA_AUGMENTATION['erasing'],
        crop_fraction=DATA_AUGMENTATION['crop_fraction'],
        patience=50,
        save=True,
        save_period=10,
        cache='disk',
        workers=4,
        amp=True
    )
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='训练棉花病害检测模型')
    parser.add_argument('--model', type=str, default='yolo11s',
                        choices=['yolo11s'],
                        help='选择模型类型 (默认: yolo11s)')
    parser.add_argument('--config', type=str, default='balanced',
                        choices=['fast', 'balanced', 'high_accuracy', 'ultra_accuracy'],
                        help='选择训练配置 (默认: balanced)')
    parser.add_argument('--epochs', type=int, default=None,
                        help='自定义训练轮数')
    parser.add_argument('--batch', type=int, default=None,
                        help='自定义批次大小')
    parser.add_argument('--imgsz', type=int, default=None,
                        help='自定义图片大小')
    
    args = parser.parse_args()
    
    print(f"使用设备: {DEVICE}")
    
    results = train_model(
        model_type=args.model,
        training_config=args.config,
        custom_epochs=args.epochs,
        custom_batch_size=args.batch,
        custom_img_size=args.imgsz
    )
    
    if results:
        print("\n训练完成!")
        print(f"最佳模型保存在: {WEIGHTS_DIR.parent}/cotton_disease_{args.model}_{args.config}/weights/best.pt")
    else:
        print("\n训练失败!")