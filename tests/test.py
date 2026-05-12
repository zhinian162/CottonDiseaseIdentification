import torch

print(f"PyTorch版本: {torch.__version__}")
print(f"CUDA是否可用: {torch.cuda.is_available()}")  # 应该输出 True
print(f"GPU设备名称: {torch.cuda.get_device_name(0)}")  # 应该显示你的 RTX 3060
print(f"可用显存: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")  # 应接近6.0