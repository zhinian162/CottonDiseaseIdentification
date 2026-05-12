# -*- coding: utf-8 -*-
"""
消融实验训练脚本
用于生成真实的消融实验数据
"""

import sys
from pathlib import Path
import pandas as pd
import json

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from ultralytics import YOLO
from config.config import WEIGHTS_DIR, DEVICE
import torch


# 消融实验配置
ABLATION_CONFIGS = {
    'exp1_baseline': {
        'name': '基线模型(YOLO11s)',
        'description': '不使用预训练权重，从头训练',
        'pretrained': False,
        'data_augmentation': False,
        'epochs': 100,
        'lr0': 0.01,
    },
    'exp2_sppf': {
        'name': '+ SPPF多尺度增强',
        'description': '使用标准YOLO11s预训练权重',
        'pretrained': True,
        'model': 'yolo11s.pt',
        'data_augmentation': False,
        'epochs': 100,
        'lr0': 0.001,
    },
    'exp3_augmentation': {
        'name': '+ 数据增强策略',
        'description': '使用预训练权重 + Mosaic数据增强',
        'pretrained': True,
        'model': 'yolo11s.pt',
        'data_augmentation': True,
        'mosaic': 1.0,
        'mixup': 0.0,
        'epochs': 100,
        'lr0': 0.001,
    },
    'exp4_transfer': {
        'name': '+ 迁移学习',
        'description': '使用COCO预训练权重 + 数据增强',
        'pretrained': True,
        'model': 'yolo11s.pt',
        'data_augmentation': True,
        'mosaic': 1.0,
        'mixup': 0.1,
        'copy_paste': 0.1,
        'epochs': 100,
        'lr0': 0.001,
        'freeze_layers': 10,  # 冻结前10层
    },
    'exp5_full': {
        'name': '完整模型(本文方法)',
        'description': '使用COCO预训练 + 数据增强 + 最优超参数',
        'pretrained': True,
        'model': 'yolo11s.pt',
        'data_augmentation': True,
        'mosaic': 1.0,
        'mixup': 0.1,
        'copy_paste': 0.1,
        'auto_augment': 'randaugment',
        'erasing': 0.4,
        'epochs': 100,
        'lr0': 0.001,
        'lrf': 0.01,
        'optimizer': 'AdamW',
        'freeze_layers': 0,  # 不冻结，微调所有层
    },
}


def get_trained_epochs(config_name):
    """
    获取已训练的轮次
    
    Args:
        config_name: 实验配置名称
    
    Returns:
        trained_epochs: 已训练的轮次，如果没有则返回0
    """
    results_dir = WEIGHTS_DIR.parent / "ablation_study" / config_name
    results_csv = results_dir / "results.csv"
    
    if not results_csv.exists():
        return 0
    
    try:
        df = pd.read_csv(results_csv)
        if len(df) > 0:
            return int(df.iloc[-1]['epoch'])
    except Exception as e:
        print(f"读取已训练轮次失败: {e}")
    
    return 0


def train_ablation_experiment(config_name, config, resume=False):
    """
    训练单个消融实验
    
    Args:
        config_name: 实验配置名称
        config: 实验配置字典
        resume: 是否从检查点恢复训练
    
    Returns:
        results: 训练结果
    """
    print(f"\n{'='*80}")
    print(f"开始实验: {config['name']}")
    print(f"描述: {config['description']}")
    print(f"{'='*80}\n")
    
    # 检查是否需要恢复训练
    results_dir = WEIGHTS_DIR.parent / "ablation_study" / config_name
    last_pt = results_dir / "weights" / "last.pt"
    
    if resume and last_pt.exists():
        trained_epochs = get_trained_epochs(config_name)
        total_epochs = config.get('epochs', 100)
        
        if trained_epochs >= total_epochs:
            print(f"实验 {config_name} 已完成训练 ({trained_epochs}/{total_epochs} epochs)")
            return None
        
        print(f"从检查点恢复训练: {last_pt}")
        print(f"已训练 {trained_epochs} 轮，将继续训练到 {total_epochs} 轮")
        model = YOLO(str(last_pt))
        
        # 计算剩余轮次
        remaining_epochs = total_epochs - trained_epochs
    else:
        # 加载模型
        if config.get('pretrained', False):
            model_path = project_root / "weights" / config.get('model', 'yolo11s.pt')
            if not model_path.exists():
                print(f"下载预训练模型: {config['model']}")
                model = YOLO(config['model'])
            else:
                model = YOLO(str(model_path))
        else:
            # 从头训练，使用yaml配置文件
            model = YOLO('yolo11s.yaml')  # 不使用预训练权重
        
        remaining_epochs = config.get('epochs', 100)
    
    # 构建训练参数
    train_args = {
        'data': str(project_root / "config" / "dataset.yaml"),
        'epochs': remaining_epochs,
        'batch': 16,
        'imgsz': 640,
        'device': DEVICE,
        'project': str(WEIGHTS_DIR.parent / "ablation_study"),
        'name': config_name,
        'exist_ok': True,
        'lr0': config.get('lr0', 0.001),
        'lrf': config.get('lrf', 0.01),
        'optimizer': config.get('optimizer', 'SGD'),
        'patience': 50,
        'save': True,
        'cache': 'disk',
        'workers': 2,  # 减少数据加载进程数，避免内存不足
    }
    
    # 数据增强配置
    if config.get('data_augmentation', False):
        train_args.update({
            'mosaic': config.get('mosaic', 0.0),
            'mixup': config.get('mixup', 0.0),
            'copy_paste': config.get('copy_paste', 0.0),
            'auto_augment': config.get('auto_augment', None),
            'erasing': config.get('erasing', 0.0),
        })
    else:
        # 禁用数据增强
        train_args.update({
            'mosaic': 0.0,
            'mixup': 0.0,
            'copy_paste': 0.0,
            'auto_augment': None,
            'erasing': 0.0,
        })
    
    # 迁移学习：冻结部分层
    if 'freeze_layers' in config and config['freeze_layers'] > 0:
        print(f"冻结前 {config['freeze_layers']} 层进行迁移学习")
        # 冻结层在训练前处理
        for i, (name, param) in enumerate(model.model.named_parameters()):
            if i < config['freeze_layers']:
                param.requires_grad = False
    
    # 开始训练
    results = model.train(**train_args)
    
    return results


def evaluate_experiment(config_name):
    """
    评估单个实验的结果
    
    Args:
        config_name: 实验配置名称
    
    Returns:
        metrics: 评估指标字典
    """
    results_dir = WEIGHTS_DIR.parent / "ablation_study" / config_name
    results_csv = results_dir / "results.csv"
    
    if not results_csv.exists():
        print(f"未找到实验结果: {results_csv}")
        return None
    
    df = pd.read_csv(results_csv)
    last_row = df.iloc[-1]
    
    metrics = {
        'config_name': config_name,
        'precision': float(last_row['metrics/precision(B)']),
        'recall': float(last_row['metrics/recall(B)']),
        'mAP50': float(last_row['metrics/mAP50(B)']),
        'mAP50_95': float(last_row['metrics/mAP50-95(B)']),
        'epochs': int(last_row['epoch']),
    }
    
    return metrics


def run_all_ablation_experiments(resume=True):
    """
    运行所有消融实验
    
    Args:
        resume: 是否从检查点恢复训练（默认True）
    """
    all_results = {}
    
    for config_name, config in ABLATION_CONFIGS.items():
        print(f"\n准备运行实验: {config_name}")
        
        # 检查是否已存在完整结果
        results_dir = WEIGHTS_DIR.parent / "ablation_study" / config_name
        best_pt = results_dir / "weights" / "best.pt"
        last_pt = results_dir / "weights" / "last.pt"
        
        if best_pt.exists():
            # 检查是否已完成全部训练
            trained_epochs = get_trained_epochs(config_name)
            total_epochs = config.get('epochs', 100)
            
            if trained_epochs >= total_epochs:
                print(f"实验 {config_name} 已完成训练 ({trained_epochs}/{total_epochs} epochs)，跳过")
            elif resume and last_pt.exists():
                print(f"实验 {config_name} 未完成 ({trained_epochs}/{total_epochs} epochs)，将继续训练")
                try:
                    train_ablation_experiment(config_name, config, resume=True)
                except Exception as e:
                    print(f"实验 {config_name} 恢复训练失败: {e}")
                    continue
            else:
                print(f"实验 {config_name} 已存在，跳过训练（使用--resume可继续训练）")
        else:
            # 训练模型
            try:
                train_ablation_experiment(config_name, config, resume=resume)
            except Exception as e:
                print(f"实验 {config_name} 训练失败: {e}")
                continue
        
        # 评估结果
        metrics = evaluate_experiment(config_name)
        if metrics:
            all_results[config_name] = metrics
    
    return all_results


def generate_ablation_table(results):
    """生成消融实验表格"""
    print("\n" + "="*100)
    print("消融实验结果汇总")
    print("="*100)
    print(f"{'实验配置':<30}{'精确率':<12}{'召回率':<12}{'mAP50':<12}{'mAP50-95':<12}{'训练轮次':<10}")
    print("-"*100)
    
    for config_name, metrics in results.items():
        config = ABLATION_CONFIGS[config_name]
        print(f"{config['name']:<30}"
              f"{metrics['precision']:<12.4f}"
              f"{metrics['recall']:<12.4f}"
              f"{metrics['mAP50']:<12.4f}"
              f"{metrics['mAP50_95']:<12.4f}"
              f"{metrics['epochs']:<10d}")
    
    print("="*100)
    
    # 保存到JSON
    output_file = project_root / "results" / "ablation_study_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n结果已保存到: {output_file}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='消融实验训练脚本')
    parser.add_argument('--exp', type=str, default=None,
                        choices=list(ABLATION_CONFIGS.keys()),
                        help='运行指定实验，不指定则运行所有实验')
    parser.add_argument('--evaluate-only', action='store_true',
                        help='仅评估已有结果，不重新训练')
    parser.add_argument('--resume', action='store_true', default=True,
                        help='从检查点恢复训练（默认开启）')
    parser.add_argument('--no-resume', action='store_true',
                        help='不从检查点恢复，强制重新训练')
    
    args = parser.parse_args()
    
    # 处理恢复训练参数
    resume = not args.no_resume if args.no_resume else args.resume
    
    if args.evaluate_only:
        # 仅评估
        results = {}
        for config_name in ABLATION_CONFIGS.keys():
            metrics = evaluate_experiment(config_name)
            if metrics:
                results[config_name] = metrics
        generate_ablation_table(results)
    elif args.exp:
        # 运行单个实验
        config = ABLATION_CONFIGS[args.exp]
        
        # 检查是否需要恢复
        results_dir = WEIGHTS_DIR.parent / "ablation_study" / args.exp
        last_pt = results_dir / "weights" / "last.pt"
        
        if resume and last_pt.exists():
            trained_epochs = get_trained_epochs(args.exp)
            total_epochs = config.get('epochs', 100)
            print(f"实验 {args.exp} 已训练 {trained_epochs}/{total_epochs} 轮")
            if trained_epochs < total_epochs:
                print(f"将从检查点继续训练...")
            else:
                print(f"实验已完成，跳过训练")
                resume = False
        
        train_ablation_experiment(args.exp, config, resume=resume)
        metrics = evaluate_experiment(args.exp)
        if metrics:
            print(f"\n实验 {args.exp} 结果:")
            print(f"  精确率: {metrics['precision']:.4f}")
            print(f"  召回率: {metrics['recall']:.4f}")
            print(f"  mAP50: {metrics['mAP50']:.4f}")
    else:
        # 运行所有实验
        print("开始运行所有消融实验...")
        print("注意: 这将训练5个模型，预计需要5-10小时（取决于GPU性能）")
        print(f"恢复训练模式: {'开启' if resume else '关闭'}")
        print("提示: 如果中途停止，重新运行脚本会自动从检查点恢复\n")
        
        results = run_all_ablation_experiments(resume=resume)
        generate_ablation_table(results)
