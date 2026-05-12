# -*- coding: utf-8 -*-
"""
生成病害示例图片合集（2行3列布局）
"""

import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from pathlib import Path
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 路径设置
TEST_IMAGES_DIR = Path(r"F:\Develop\Code\Python\GraduationProject\CottonDiseaseIdentification\data\test\images")
OUTPUT_DIR = Path(r"F:\Develop\Code\Python\GraduationProject\CottonDiseaseIdentification\PaperData\Chart")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 病害类别映射（英文->中文）
DISEASE_CLASSES = {
    'blight': '枯萎病',
    'curl': '卷叶病',
    'grey mildew': '灰霉病',
    'healthy': '健康',
    'leaf spot': '叶斑病',
    'wilt': '青枯病'
}

# 为每种病害挑选一张代表性图片
SELECTED_IMAGES = {
    'blight': 'blight-1-_jpg.rf.df690fd7a2c8561e2934a3a05de99699.jpg',
    'curl': 'curl-15-_jpg.rf.f184f9228329e71db5d0a8869a55c2c5.jpg',
    'grey mildew': 'grey-1-_jpg.rf.xxx.jpg',  # 需要确认实际文件名
    'healthy': 'healthy-1-_jpg.rf.xxx.jpg',    # 需要确认实际文件名
    'leaf spot': 'leaf_spot-1-_jpg.rf.xxx.jpg', # 需要确认实际文件名
    'wilt': 'wilt-46-_jpg.rf.ed02e12b2a52a286967cceb53f348651.jpg'
}

def find_image_by_prefix(prefix):
    """根据前缀查找图片文件"""
    for f in TEST_IMAGES_DIR.glob(f"{prefix}*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            return str(f)
    return None

# 重新查找实际存在的图片
def get_sample_images():
    """获取每种病害的示例图片"""
    samples = {}
    
    # blight
    for f in TEST_IMAGES_DIR.glob("blight-*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            samples['blight'] = str(f)
            break
    
    # curl
    for f in TEST_IMAGES_DIR.glob("curl-*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            samples['curl'] = str(f)
            break
    
    # grey mildew (文件名可能是grey开头)
    for f in TEST_IMAGES_DIR.glob("grey-*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            samples['grey mildew'] = str(f)
            break
    
    # healthy
    for f in TEST_IMAGES_DIR.glob("healthy-*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            samples['healthy'] = str(f)
            break
    
    # leaf spot (可能是Alternaria-leafspot或其他)
    for pattern in ["Alternaria-leafspot-*", "leaf_spot-*", "leafspot-*", "*leaf*spot*"]:
        for f in TEST_IMAGES_DIR.glob(pattern):
            if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                samples['leaf spot'] = str(f)
                break
        if 'leaf spot' in samples:
            break
    
    # wilt
    for f in TEST_IMAGES_DIR.glob("wilt-*"):
        if f.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            samples['wilt'] = str(f)
            break
    
    return samples

# 获取示例图片
sample_images = get_sample_images()

print("找到的示例图片:")
for disease, img_path in sample_images.items():
    print(f"  {disease}: {Path(img_path).name}")

# 创建2x3布局
fig, axes = plt.subplots(2, 3, figsize=(15, 10))

# 病害顺序（按类别ID）
disease_order = ['blight', 'curl', 'grey mildew', 'healthy', 'leaf spot', 'wilt']

for idx, disease in enumerate(disease_order):
    row = idx // 3
    col = idx % 3
    ax = axes[row, col]
    
    if disease in sample_images:
        img_path = sample_images[disease]
        img = mpimg.imread(img_path)
        ax.imshow(img)
        ax.set_title(DISEASE_CLASSES[disease], fontsize=24, fontweight='bold', pad=20, color='black')
    else:
        ax.text(0.5, 0.5, f'未找到\n{DISEASE_CLASSES[disease]}', 
                ha='center', va='center', fontsize=18, color='red')
        ax.set_title(DISEASE_CLASSES[disease], fontsize=24, fontweight='bold', pad=20, color='black')
    
    ax.axis('off')
    # 调整子图位置，使图片缩小
    ax.set_position([ax.get_position().x0 + 0.05, ax.get_position().y0 + 0.05, 
                     ax.get_position().width * 0.9, ax.get_position().height * 0.85])

plt.subplots_adjust(hspace=0.3)
chart_path = OUTPUT_DIR / '病害示例图片合集.png'
plt.savefig(chart_path, dpi=300, bbox_inches='tight')
print(f"\n[OK] 病害示例图片合集已保存至: {chart_path}")
plt.close()
