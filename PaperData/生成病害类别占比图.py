# -*- coding: utf-8 -*-
"""
生成各病害类别占比分布图
"""

import matplotlib.pyplot as plt
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 输出路径
OUTPUT_DIR = r"F:\Develop\Code\Python\GraduationProject\CottonDiseaseIdentification\PaperData\Chart"

# 数据
diseases = ['枯萎病', '卷叶病', '灰霉病', '健康', '叶斑病', '青枯病']
counts = [952, 418, 80, 257, 228, 488]
percentages = [39.3, 17.3, 3.3, 10.6, 9.4, 20.1]

# 创建图表
fig, ax = plt.subplots(figsize=(12, 7))

# 颜色设置
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']

# 绘制柱状图
bars = ax.bar(range(len(diseases)), counts, color=colors, width=0.6)

# 设置标题和标签
ax.set_title('各病害类别占比分布', fontsize=22, fontweight='bold', pad=20)
ax.set_xlabel('病害类别', fontsize=18, fontweight='bold')
ax.set_ylabel('图片数量', fontsize=18, fontweight='bold')

# 设置x轴刻度
ax.set_xticks(range(len(diseases)))
ax.set_xticklabels(diseases, fontsize=16, fontweight='bold')

# 设置y轴刻度
ax.tick_params(axis='y', labelsize=16)

# 在每个柱子上方添加数量标签和百分比标签
for i, (bar, count, pct) in enumerate(zip(bars, counts, percentages)):
    height = bar.get_height()
    # 数量标签（柱子上方）
    ax.text(bar.get_x() + bar.get_width() / 2,
            height + 15,
            f'{count}张',
            ha='center',
            va='bottom',
            fontsize=16,
            fontweight='bold',
            color='black')
    # 百分比标签（柱子内部底部）
    ax.text(bar.get_x() + bar.get_width() / 2,
            height * 0.05,
            f'{pct}%',
            ha='center',
            va='bottom',
            fontsize=16,
            fontweight='bold',
            color='white')

# 添加右上角备注
ax.text(0.98, 0.98,
        '总图片数：2319张\n包含多种病害的图片：104张',
        transform=ax.transAxes,
        ha='right',
        va='top',
        fontsize=14,
        fontweight='bold',
        color='black',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# 添加网格线
ax.yaxis.grid(True, linestyle='--', alpha=0.7)
ax.set_axisbelow(True)

# 设置y轴范围，给标签留出空间
ax.set_ylim(0, max(counts) * 1.15)

plt.tight_layout()
chart_path = f'{OUTPUT_DIR}/图A-3_各病害类别占比分布.png'
plt.savefig(chart_path, dpi=300, bbox_inches='tight')
print(f"[OK] 各病害类别占比分布图已保存至: {chart_path}")
plt.close()
