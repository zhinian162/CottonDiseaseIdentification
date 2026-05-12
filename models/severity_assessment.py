# -*- coding: utf-8 -*-
"""
病害严重程度评估模块
根据病斑面积占比评估严重程度，给出分级防治建议
"""

import numpy as np
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Tuple


class SeverityLevel(Enum):
    """严重程度等级"""
    HEALTHY = ("健康", "green", 0)
    MILD = ("轻度", "yellow", 1)
    MODERATE = ("中度", "orange", 2)
    SEVERE = ("重度", "red", 3)
    
    def __init__(self, label, color, level):
        self.label = label
        self.color = color
        self.level = level


@dataclass
class SeverityResult:
    """严重程度评估结果"""
    level: SeverityLevel
    lesion_area_ratio: float  # 病斑面积占比 (%)
    lesion_count: int  # 病斑数量
    confidence: float  # 评估置信度
    recommendation: str  # 分级防治建议
    pesticide_dosage: str  # 建议用药量


class SeverityAssessor:
    """
    病害严重程度评估器
    
    评估标准（基于农业专家经验）：
    - 健康: 无病斑或病斑面积 < 5%
    - 轻度: 病斑面积 5% - 20%
    - 中度: 病斑面积 20% - 50%
    - 重度: 病斑面积 > 50%
    """
    
    def __init__(self):
        # 严重程度阈值 (%)
        self.thresholds = {
            'healthy': 5.0,
            'mild': 20.0,
            'moderate': 50.0,
        }
        
        # 分级防治建议
        self.recommendations = {
            'blight': {
                SeverityLevel.HEALTHY: "植株健康，继续监测，预防为主",
                SeverityLevel.MILD: "早期枯萎病，建议每亩使用50%多菌灵可湿性粉剂500倍液喷雾，每7天一次，连续2次",
                SeverityLevel.MODERATE: "中度枯萎病，建议每亩使用50%多菌灵可湿性粉剂500倍液+70%甲基托布津800倍液喷雾，每5天一次，连续3次",
                SeverityLevel.SEVERE: "重度枯萎病，建议立即拔除重病株，土壤消毒，全田喷洒50%多菌灵可湿性粉剂500倍液+农用链霉素，每周一次，连续4次",
            },
            'curl': {
                SeverityLevel.HEALTHY: "植株健康，继续监测",
                SeverityLevel.MILD: "轻度卷叶，建议清除病株，防治蚜虫等传毒媒介",
                SeverityLevel.MODERATE: "中度卷叶，建议清除病株，全田喷洒杀虫剂防治蚜虫，必要时使用抗病毒剂",
                SeverityLevel.SEVERE: "重度卷叶，建议拔除重病株，全田喷洒杀虫剂+抗病毒剂，考虑更换抗病品种",
            },
            'grey mildew': {
                SeverityLevel.HEALTHY: "植株健康，注意通风降湿",
                SeverityLevel.MILD: "轻度灰霉病，建议摘除病叶，喷洒50%异菌脲可湿性粉剂1000倍液",
                SeverityLevel.MODERATE: "中度灰霉病，建议喷洒50%异菌脲可湿性粉剂1000倍液+50%腐霉利可湿性粉剂1500倍液，每5天一次",
                SeverityLevel.SEVERE: "重度灰霉病，建议立即喷洒50%异菌脲+50%腐霉利+70%甲基托布津混合液，加强通风，控制湿度",
            },
            'leaf spot': {
                SeverityLevel.HEALTHY: "植株健康，继续监测",
                SeverityLevel.MILD: "轻度叶斑病，建议摘除病叶，喷洒70%代森锰锌可湿性粉剂500倍液",
                SeverityLevel.MODERATE: "中度叶斑病，建议喷洒70%代森锰锌+50%多菌灵混合液，每7天一次，连续2-3次",
                SeverityLevel.SEVERE: "重度叶斑病，建议全田喷洒70%代森锰锌+50%多菌灵+农用链霉素，每5天一次，连续4次",
            },
            'wilt': {
                SeverityLevel.HEALTHY: "植株健康，预防为主",
                SeverityLevel.MILD: "轻度青枯，建议减少浇水，松土透气，喷洒72%农用硫酸链霉素4000倍液",
                SeverityLevel.MODERATE: "中度青枯，建议病株周围土壤消毒，喷洒72%农用硫酸链霉素+50%多菌灵，控制浇水",
                SeverityLevel.SEVERE: "重度青枯，建议立即拔除病株并销毁，病穴消毒，全田灌根处理，轮作倒茬",
            },
            'healthy': {
                SeverityLevel.HEALTHY: "植株生长良好，继续保持当前管理措施",
                SeverityLevel.MILD: "基本健康，注意监测",
                SeverityLevel.MODERATE: "基本健康，注意监测",
                SeverityLevel.SEVERE: "基本健康，注意监测",
            }
        }
        
        # 建议用药量
        self.pesticide_dosage = {
            SeverityLevel.HEALTHY: "无需用药",
            SeverityLevel.MILD: "常规剂量的70%",
            SeverityLevel.MODERATE: "常规剂量的100%",
            SeverityLevel.SEVERE: "常规剂量的120-150%",
        }
    
    def calculate_lesion_ratio(self, bbox_list: List[List[float]], image_size: Tuple[int, int]) -> float:
        """
        计算病斑面积占比
        
        Args:
            bbox_list: 检测框列表 [[x1, y1, x2, y2], ...]
            image_size: 图片尺寸 (width, height)
        
        Returns:
            lesion_area_ratio: 病斑面积占比 (%)
        """
        if not bbox_list:
            return 0.0
        
        img_width, img_height = image_size
        image_area = img_width * img_height
        
        # 计算所有检测框的总面积（使用并集避免重叠区域重复计算）
        total_lesion_area = 0
        for bbox in bbox_list:
            x1, y1, x2, y2 = bbox
            bbox_area = (x2 - x1) * (y2 - y1)
            total_lesion_area += bbox_area
        
        # 计算占比
        ratio = (total_lesion_area / image_area) * 100
        return min(ratio, 100.0)  # 最大不超过100%
    
    def assess_severity(self, disease_type: str, bbox_list: List[List[float]], 
                       image_size: Tuple[int, int], detection_confidence: float = 1.0) -> SeverityResult:
        """
        评估病害严重程度
        
        Args:
            disease_type: 病害类型
            bbox_list: 检测框列表
            image_size: 图片尺寸
            detection_confidence: 检测置信度
        
        Returns:
            SeverityResult: 严重程度评估结果
        """
        # 计算病斑面积占比
        lesion_ratio = self.calculate_lesion_ratio(bbox_list, image_size)
        
        # 确定严重程度等级
        if lesion_ratio < self.thresholds['healthy']:
            level = SeverityLevel.HEALTHY
        elif lesion_ratio < self.thresholds['mild']:
            level = SeverityLevel.MILD
        elif lesion_ratio < self.thresholds['moderate']:
            level = SeverityLevel.MODERATE
        else:
            level = SeverityLevel.SEVERE
        
        # 获取防治建议
        disease_recommendations = self.recommendations.get(disease_type, self.recommendations['healthy'])
        recommendation = disease_recommendations.get(level, "请咨询农业专家")
        
        # 计算评估置信度（基于检测置信度和病斑数量）
        confidence = detection_confidence * min(1.0, 0.5 + len(bbox_list) * 0.1)
        
        return SeverityResult(
            level=level,
            lesion_area_ratio=round(lesion_ratio, 2),
            lesion_count=len(bbox_list),
            confidence=round(confidence, 4),
            recommendation=recommendation,
            pesticide_dosage=self.pesticide_dosage[level]
        )
    
    def batch_assess(self, detections: List[Dict], image_size: Tuple[int, int]) -> List[Dict]:
        """
        批量评估多个检测结果
        
        Args:
            detections: 检测结果列表
            image_size: 图片尺寸
        
        Returns:
            添加了严重程度评估的检测结果
        """
        # 按病害类型分组
        disease_groups = {}
        for i, det in enumerate(detections):
            disease_name = det.get('disease_name', 'unknown')
            if disease_name not in disease_groups:
                disease_groups[disease_name] = []
            disease_groups[disease_name].append((i, det))
        
        # 对每个病害类型进行评估
        for disease_name, det_list in disease_groups.items():
            bbox_list = [det['bbox'] for _, det in det_list]
            avg_confidence = np.mean([det['confidence'] for _, det in det_list])
            
            severity_result = self.assess_severity(
                disease_name, 
                [[d['x1'], d['y1'], d['x2'], d['y2']] for d in bbox_list],
                image_size,
                avg_confidence
            )
            
            # 将评估结果添加到每个检测框
            for idx, det in det_list:
                detections[idx]['severity'] = {
                    'level': severity_result.level.label,
                    'level_code': severity_result.level.name,
                    'color': severity_result.level.color,
                    'lesion_area_ratio': severity_result.lesion_area_ratio,
                    'lesion_count': severity_result.lesion_count,
                    'recommendation': severity_result.recommendation,
                    'pesticide_dosage': severity_result.pesticide_dosage,
                    'assessment_confidence': severity_result.confidence
                }
        
        return detections


# 使用示例
if __name__ == "__main__":
    assessor = SeverityAssessor()
    
    # 模拟检测结果
    test_detections = [
        {
            'disease_name': 'blight',
            'confidence': 0.85,
            'bbox': {'x1': 100, 'y1': 100, 'x2': 200, 'y2': 200}
        },
        {
            'disease_name': 'blight',
            'confidence': 0.78,
            'bbox': {'x1': 250, 'y1': 150, 'x2': 350, 'y2': 250}
        }
    ]
    
    # 假设图片尺寸为 640x480
    image_size = (640, 480)
    
    # 批量评估
    results = assessor.batch_assess(test_detections, image_size)
    
    for det in results:
        print(f"\n病害: {det['disease_name']}")
        print(f"严重程度: {det['severity']['level']}")
        print(f"病斑占比: {det['severity']['lesion_area_ratio']}%")
        print(f"防治建议: {det['severity']['recommendation']}")
