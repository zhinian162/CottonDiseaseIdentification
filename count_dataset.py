#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计数据集各病害数量和分布
"""

import os
from pathlib import Path

# 数据集路径
DATA_DIR = Path('data')

# 类别映射
CLASS_NAMES = {
    0: 'blight',
    1: 'curl',
    2: 'grey mildew',
    3: 'healthy',
    4: 'leaf spot',
    5: 'wilt'
}

CLASS_NAMES_CN = {
    0: '枯萎病',
    1: '卷叶病',
    2: '灰霉病',
    3: '健康',
    4: '叶斑病',
    5: '青枯病'
}

def count_instances(split):
    """统计指定分割的实例数量"""
    labels_dir = DATA_DIR / split / 'labels'
    instance_counts = {i: 0 for i in range(len(CLASS_NAMES))}
    image_count = 0
    
    if not labels_dir.exists():
        return image_count, instance_counts
    
    for label_file in labels_dir.glob('*.txt'):
        image_count += 1
        with open(label_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    class_id = int(line.split()[0])
                    if class_id in instance_counts:
                        instance_counts[class_id] += 1
    
    return image_count, instance_counts

def main():
    """主函数"""
    print("数据集各病害数量和分布统计")
    print("=" * 60)
    
    splits = ['train', 'valid', 'test']
    total_image_count = 0
    total_instance_counts = {i: 0 for i in range(len(CLASS_NAMES))}
    
    for split in splits:
        print(f"\n{split}集：")
        image_count, instance_counts = count_instances(split)
        total_image_count += image_count
        
        for class_id, count in instance_counts.items():
            total_instance_counts[class_id] += count
            class_name = CLASS_NAMES[class_id]
            class_name_cn = CLASS_NAMES_CN[class_id]
            print(f"  {class_name_cn} ({class_name}): {count} 个实例")
        
        print(f"  总图像数: {image_count}")
        print(f"  总实例数: {sum(instance_counts.values())}")
    
    print("\n" + "=" * 60)
    print("整体分布：")
    total_instances = sum(total_instance_counts.values())
    print(f"总图像数: {total_image_count}")
    print(f"总实例数: {total_instances}")
    
    print("\n各类别占比：")
    for class_id, count in total_instance_counts.items():
        class_name = CLASS_NAMES[class_id]
        class_name_cn = CLASS_NAMES_CN[class_id]
        percentage = (count / total_instances) * 100 if total_instances > 0 else 0
        print(f"  {class_name_cn} ({class_name}): {count} 个实例, {percentage:.2f}%")

if __name__ == "__main__":
    main()
