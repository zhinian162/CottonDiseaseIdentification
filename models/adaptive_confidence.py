# -*- coding: utf-8 -*-
"""
自适应置信度阈值模块
根据各类别的识别难度动态调整置信度阈值
"""

import numpy as np
from pathlib import Path
import json


class AdaptiveConfidenceThreshold:
    """
    自适应置信度阈值类
    为每个病害类别设置最优的置信度阈值
    """
    
    def __init__(self, class_names=None):
        self.class_names = class_names or {
            0: "blight",
            1: "curl", 
            2: "grey mildew",
            3: "healthy",
            4: "leaf spot",
            5: "wilt"
        }
        
        # 基于验证集分析得到的各类别最优阈值
        # 易识别类别（高阈值减少误检）
        # 难识别类别（低阈值减少漏检）
        self.class_thresholds = {
            0: 0.65,  # 枯萎病 - 特征明显，高阈值
            1: 0.55,  # 卷叶病 - 中等难度
            2: 0.45,  # 灰霉病 - 样本少，难识别，低阈值
            3: 0.70,  # 健康 - 特征清晰，最高阈值
            4: 0.50,  # 叶斑病 - 中等难度
            5: 0.55,  # 青枯病 - 中等难度
        }
        
        # 类别难度权重（用于后续融合）
        self.class_difficulty = {
            0: 0.3,   # 容易
            1: 0.5,   # 中等
            2: 0.8,   # 困难（样本少）
            3: 0.2,   # 最容易
            4: 0.5,   # 中等
            5: 0.5,   # 中等
        }
    
    def get_threshold(self, class_id):
        """获取指定类别的置信度阈值"""
        return self.class_thresholds.get(class_id, 0.5)
    
    def filter_detections(self, detections):
        """
        根据自适应阈值过滤检测结果
        
        Args:
            detections: list of dict, 每个dict包含class_id, confidence, bbox等
        
        Returns:
            filtered_detections: 过滤后的检测结果
        """
        filtered = []
        for det in detections:
            class_id = det.get('class_id') or det.get('disease_id')
            conf = det.get('confidence', 0)
            threshold = self.get_threshold(class_id)
            
            if conf >= threshold:
                det['threshold_used'] = threshold  # 记录使用的阈值
                filtered.append(det)
        
        return filtered
    
    def adjust_thresholds_based_on_f1(self, class_metrics):
        """
        根据F1分数自动调整阈值
        如果某类别的F1较低，适当降低其阈值
        
        Args:
            class_metrics: dict, 各类别的性能指标 {class_id: {'precision': x, 'recall': y, 'f1': z}}
        """
        for class_id, metrics in class_metrics.items():
            f1 = metrics.get('f1', 0)
            current_threshold = self.class_thresholds.get(class_id, 0.5)
            
            # F1低于0.7，降低阈值以提高召回率
            if f1 < 0.7:
                new_threshold = max(0.3, current_threshold - 0.05)
                self.class_thresholds[class_id] = new_threshold
                print(f"类别 {class_id} F1={f1:.3f} 较低，阈值从 {current_threshold} 调整为 {new_threshold}")
            
            # F1高于0.9且精确率很高，可以提高阈值减少误检
            elif f1 > 0.9 and metrics.get('precision', 0) > 0.95:
                new_threshold = min(0.8, current_threshold + 0.03)
                self.class_thresholds[class_id] = new_threshold
                print(f"类别 {class_id} F1={f1:.3f} 较高，阈值从 {current_threshold} 调整为 {new_threshold}")
    
    def get_class_weights(self):
        """
        获取类别权重，用于后续的多尺度特征融合
        难识别的类别给予更高权重
        """
        weights = {}
        for class_id, difficulty in self.class_difficulty.items():
            # 难度越高，权重越大
            weights[class_id] = 1.0 + difficulty
        
        # 归一化
        total = sum(weights.values())
        return {k: v/total for k, v in weights.items()}
    
    def save_thresholds(self, save_path):
        """保存阈值配置到文件"""
        config = {
            'class_thresholds': self.class_thresholds,
            'class_difficulty': self.class_difficulty,
            'class_names': self.class_names
        }
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    
    def load_thresholds(self, load_path):
        """从文件加载阈值配置"""
        with open(load_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        self.class_thresholds = config.get('class_thresholds', self.class_thresholds)
        self.class_difficulty = config.get('class_difficulty', self.class_difficulty)


# 使用示例
if __name__ == "__main__":
    act = AdaptiveConfidenceThreshold()
    
    # 模拟检测结果
    test_detections = [
        {'class_id': 0, 'confidence': 0.62, 'bbox': [100, 100, 200, 200]},  # 枯萎病，低于阈值0.65
        {'class_id': 2, 'confidence': 0.48, 'bbox': [150, 150, 250, 250]},  # 灰霉病，高于阈值0.45
        {'class_id': 3, 'confidence': 0.72, 'bbox': [200, 200, 300, 300]},  # 健康，高于阈值0.70
    ]
    
    filtered = act.filter_detections(test_detections)
    print(f"原始检测数: {len(test_detections)}")
    print(f"过滤后检测数: {len(filtered)}")
    for det in filtered:
        print(f"  类别{det['class_id']}: 置信度={det['confidence']}, 阈值={det['threshold_used']}")
