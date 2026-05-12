import ssl
import urllib.request
from pathlib import Path

def download_model(model_name="yolo11s"):
    weights_dir = Path(__file__).parent.parent / "weights"
    weights_dir.mkdir(exist_ok=True)
    
    model_path = weights_dir / f"{model_name}.pt"
    
    if model_path.exists():
        print(f"模型文件已存在: {model_path}")
        return model_path
    
    print(f"开始下载 {model_name} 模型...")
    
    urls = [
        f"https://github.com/ultralytics/assets/releases/download/v8.3.0/{model_name}.pt",
        f"https://cdn.jsdelivr.net/gh/ultralytics/assets@main/yolov11/{model_name}.pt"
    ]
    
    for url in urls:
        try:
            print(f"尝试从 {url} 下载...")
            ssl_context = ssl._create_unverified_context()
            opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl_context))
            urllib.request.install_opener(opener)
            urllib.request.urlretrieve(url, model_path)
            print(f"模型下载成功: {model_path}")
            return model_path
        except Exception as e:
            print(f"下载失败: {e}")
            continue
    
    raise Exception(f"所有下载源均失败，请手动下载 {model_name}.pt 文件到 weights 目录")

if __name__ == "__main__":
    import sys
    model_name = sys.argv[1] if len(sys.argv) > 1 else "yolo11s"
    download_model(model_name)