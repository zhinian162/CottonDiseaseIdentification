# -*- coding: utf-8 -*-
"""
获取每类别AP数据
用于论文中的详细性能分析
"""

from ultralytics import YOLO
from pathlib import Path
import json
import pandas as pd

# 类别名称映射
CLASS_NAMES = {
    0: "blight",
    1: "curl",
    2: "grey mildew",
    3: "healthy",
    4: "leaf spot",
    5: "wilt"
}

CLASS_NAMES_CN = {
    0: "枯萎病",
    1: "卷叶病",
    2: "灰霉病",
    3: "健康",
    4: "叶斑病",
    5: "青枯病"
}


def get_class_ap_results(model_path, data_yaml):
    """
    获取每类别的AP数据
    
    Args:
        model_path: 模型路径
        data_yaml: 数据集配置文件路径
    
    Returns:
        dict: 每类别的AP数据
    """
    print(f"正在加载模型: {model_path}")
    model = YOLO(model_path)
    
    print("正在验证模型...")
    results = model.val(data=data_yaml, split='test')
    
    # 获取每类别的AP数据
    class_ap_data = {}
    
    # 从results中提取每类别的指标
    # results.box.ap 是每个类别的AP值数组
    if hasattr(results, 'box') and hasattr(results.box, 'ap'):
        ap_values = results.box.ap
        ap50_values = results.box.ap50
        
        for class_id, class_name in CLASS_NAMES.items():
            if class_id < len(ap_values):
                class_ap_data[class_name] = {
                    "class_id": class_id,
                    "class_cn_name": CLASS_NAMES_CN[class_id],
                    "AP@0.5": round(ap50_values[class_id] * 100, 2) if class_id < len(ap50_values) else 0,
                    "AP@0.5:0.95": round(ap_values[class_id] * 100, 2) if class_id < len(ap_values) else 0
                }
    
    # 整体指标
    overall_metrics = {
        "mAP@0.5": round(results.box.map50 * 100, 2),
        "mAP@0.5:0.95": round(results.box.map * 100, 2),
        "precision": round(results.box.mp * 100, 2),
        "recall": round(results.box.mr * 100, 2)
    }
    
    return class_ap_data, overall_metrics


def print_class_ap_table(class_ap_data, overall_metrics, model_name):
    """打印每类别AP表格"""
    print("\n" + "="*80)
    print(f"模型: {model_name}")
    print("="*80)
    
    print("\n【整体指标】")
    for key, value in overall_metrics.items():
        print(f"  {key}: {value}%")
    
    print("\n【每类别AP数据】")
    print("-"*60)
    print(f"{'类别ID':<8}{'类别名称':<12}{'中文名':<10}{'AP@0.5':<12}{'AP@0.5:0.95':<12}")
    print("-"*60)
    
    for class_id in range(6):
        class_name = CLASS_NAMES[class_id]
        if class_name in class_ap_data:
            data = class_ap_data[class_name]
            print(f"{data['class_id']:<8}{class_name:<12}{data['class_cn_name']:<10}"
                  f"{data['AP@0.5']:<12.2f}{data['AP@0.5:0.95']:<12.2f}")
    
    print("-"*60)
    
    # 计算平均值
    avg_ap50 = sum([d['AP@0.5'] for d in class_ap_data.values()]) / len(class_ap_data)
    avg_ap = sum([d['AP@0.5:0.95'] for d in class_ap_data.values()]) / len(class_ap_data)
    print(f"{'平均':<8}{'':<12}{'':<10}{avg_ap50:<12.2f}{avg_ap:<12.2f}")
    print("="*80)


def export_to_excel(all_models_data, output_path):
    """导出到Excel文件"""
    rows = []
    
    for model_name, (class_ap_data, overall_metrics) in all_models_data.items():
        for class_id in range(6):
            class_name = CLASS_NAMES[class_id]
            if class_name in class_ap_data:
                data = class_ap_data[class_name]
                rows.append({
                    "模型": model_name,
                    "类别ID": data['class_id'],
                    "类别名称": class_name,
                    "中文名": data['class_cn_name'],
                    "AP@0.5 (%)": data['AP@0.5'],
                    "AP@0.5:0.95 (%)": data['AP@0.5:0.95']
                })
        
        # 添加整体指标行
        rows.append({
            "模型": model_name,
            "类别ID": "-",
            "类别名称": "整体",
            "中文名": "-",
            "AP@0.5 (%)": overall_metrics['mAP@0.5'],
            "AP@0.5:0.95 (%)": overall_metrics['mAP@0.5:0.95']
        })
    
    df = pd.DataFrame(rows)
    df.to_excel(output_path, index=False)
    print(f"\n数据已导出到: {output_path}")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from config.config import RESULTS_DIR, CONFIG_DIR
    
    # 数据集配置
    data_yaml = str(CONFIG_DIR / "dataset.yaml")
    
    # 要评估的模型
    models_to_evaluate = {
        "exp1_baseline": RESULTS_DIR / "ablation_study" / "exp1_baseline" / "weights" / "best.pt",
        "exp2_sppf": RESULTS_DIR / "ablation_study" / "exp2_sppf" / "weights" / "best.pt",
        "exp3_augmentation": RESULTS_DIR / "ablation_study" / "exp3_augmentation" / "weights" / "best.pt",
        "exp4_transfer": RESULTS_DIR / "ablation_study" / "exp4_transfer" / "weights" / "best.pt",
        "exp5_full": RESULTS_DIR / "ablation_study" / "exp5_full" / "weights" / "best.pt",
    }
    
    all_models_data = {}
    
    print("开始评估所有消融实验模型...")
    print("="*80)
    
    for model_name, model_path in models_to_evaluate.items():
        if model_path.exists():
            try:
                class_ap_data, overall_metrics = get_class_ap_results(str(model_path), data_yaml)
                all_models_data[model_name] = (class_ap_data, overall_metrics)
                print_class_ap_table(class_ap_data, overall_metrics, model_name)
            except Exception as e:
                print(f"评估 {model_name} 时出错: {e}")
        else:
            print(f"模型不存在: {model_path}")
    
    # 导出到Excel
    if all_models_data:
        output_path = RESULTS_DIR / "ablation_study" / "每类别AP数据.xlsx"
        export_to_excel(all_models_data, output_path)
        
        # 同时导出JSON
        json_path = RESULTS_DIR / "ablation_study" / "每类别AP数据.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({k: {
                "per_class": v[0],
                "overall": v[1]
            } for k, v in all_models_data.items()}, f, ensure_ascii=False, indent=2)
        print(f"JSON数据已导出到: {json_path}")
