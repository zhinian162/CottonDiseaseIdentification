# -*- coding: utf-8 -*-
"""
生成消融实验exp2_sppf的训练过程四合一曲线图
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 路径设置
RESULTS_DIR = Path(r"F:\Develop\Code\Python\GraduationProject\CottonDiseaseIdentification\results\ablation_study\exp2_sppf")
OUTPUT_DIR = Path(r"F:\Develop\Code\Python\GraduationProject\CottonDiseaseIdentification\PaperData\Chart")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 读取训练结果
results_csv = RESULTS_DIR / "results.csv"
df = pd.read_csv(results_csv)

# 创建四合一图表
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('YOLO11s模型训练过程曲线 (exp2_sppf)', fontsize=16, fontweight='bold')

# 1. 损失变化曲线
ax1 = axes[0, 0]
train_loss = df['train/box_loss'] + df['train/cls_loss'] + df['train/dfl_loss']
val_loss = df['val/box_loss'] + df['val/cls_loss'] + df['val/dfl_loss']
ax1.plot(df['epoch'], train_loss, 'b-', label='训练损失', linewidth=2)
ax1.plot(df['epoch'], val_loss, 'r-', label='验证损失', linewidth=2)
ax1.set_xlabel('训练轮次(Epoch)', fontsize=11)
ax1.set_ylabel('损失值(Loss)', fontsize=11)
ax1.set_title('损失变化曲线', fontsize=12, fontweight='bold')
ax1.legend(loc='upper right')
ax1.grid(True, alpha=0.3)

# 2. 精确率和召回率曲线
ax2 = axes[0, 1]
ax2.plot(df['epoch'], df['metrics/precision(B)'], 'g-', label='精确率(Precision)', linewidth=2)
ax2.plot(df['epoch'], df['metrics/recall(B)'], 'm-', label='召回率(Recall)', linewidth=2)
ax2.set_xlabel('训练轮次(Epoch)', fontsize=11)
ax2.set_ylabel('指标值', fontsize=11)
ax2.set_title('精确率与召回率曲线', fontsize=12, fontweight='bold')
ax2.legend(loc='lower right')
ax2.grid(True, alpha=0.3)

# 3. mAP曲线
ax3 = axes[1, 0]
ax3.plot(df['epoch'], df['metrics/mAP50(B)'], 'c-', label='mAP@0.5', linewidth=2)
ax3.plot(df['epoch'], df['metrics/mAP50-95(B)'], 'orange', label='mAP@0.5:0.95', linewidth=2)
ax3.set_xlabel('训练轮次(Epoch)', fontsize=11)
ax3.set_ylabel('mAP值', fontsize=11)
ax3.set_title('mAP变化曲线', fontsize=12, fontweight='bold')
ax3.legend(loc='lower right')
ax3.grid(True, alpha=0.3)

# 4. 学习率曲线
ax4 = axes[1, 1]
ax4.plot(df['epoch'], df['lr/pg0'], 'purple', label='学习率', linewidth=2)
ax4.set_xlabel('训练轮次(Epoch)', fontsize=11)
ax4.set_ylabel('学习率', fontsize=11)
ax4.set_title('学习率变化曲线', fontsize=12, fontweight='bold')
ax4.legend(loc='upper right')
ax4.grid(True, alpha=0.3)
ax4.set_yscale('log')

plt.tight_layout()
chart_path = OUTPUT_DIR / 'exp2_sppf_训练过程曲线图.png'
plt.savefig(chart_path, dpi=300, bbox_inches='tight')
print(f"[OK] 四合一训练曲线图已保存至: {chart_path}")
plt.close()

print("\n数据统计:")
print(f"总训练轮次: {int(df['epoch'].iloc[-1])}")
print(f"最终精确率: {df['metrics/precision(B)'].iloc[-1]:.4f}")
print(f"最终召回率: {df['metrics/recall(B)'].iloc[-1]:.4f}")
print(f"最终mAP50: {df['metrics/mAP50(B)'].iloc[-1]:.4f}")
print(f"最终mAP50-95: {df['metrics/mAP50-95(B)'].iloc[-1]:.4f}")
