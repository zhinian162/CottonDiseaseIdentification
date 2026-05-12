<<<<<<< HEAD
# 内蒙古棉田棉花病害智能识别系统

基于 YOLOv11 深度学习算法的棉花病害检测与识别系统，支持6种常见棉花病害的快速准确识别。

## 项目简介

本项目是一个面向内蒙古棉田的棉花病害智能识别系统，采用 YOLOv11s 模型进行目标检测，结合自适应置信度阈值和病害严重程度评估算法，为农户提供便捷的病害识别与防治建议。

### 核心功能

- **智能识别**：支持6种棉花病害（枯萎病、卷叶病、灰霉病、健康、叶斑病、青枯病）的检测
- **知识图谱**：可视化展示病害、症状、防治方法之间的关联关系
- **智能问答**：基于大语言模型的病害知识问答助手
- **统计信息**：记录系统使用数据，包括预测次数、各病害检测次数、每日统计等
- **模型信息**：动态展示当前部署模型的性能指标

### 技术特点

- 采用 YOLOv11s 模型，mAP@0.5 达到 85.04%
- 自适应置信度阈值：根据不同病害的检测难度动态调整阈值
- 病害严重程度评估：基于检测框面积占比划分四级（健康/轻度/中度/重度）
- 前后端分离架构：Vue 3 + FastAPI
- 数据持久化：JSON 文件存储统计数据，支持跨会话保留

## 技术栈

### 后端
- Python 3.10+
- FastAPI
- Uvicorn
- Ultralytics YOLOv11
- OpenCV
- PyTorch

### 前端
- Vue 3
- Vite
- Element Plus
- ECharts
- Axios

## 项目结构

```
CottonDiseaseIdentification/
── api/                    # 后端API服务
│   ├── main.py            # FastAPI主应用
│   ├── statistics.py      # 统计数据管理
│   ├── knowledge_graph.py # 知识图谱数据
│   └── llm_chat.py        # LLM对话接口
├── config/                 # 配置文件
│   ├── config.py          # 全局配置
│   ├── training_config.py # 训练参数配置
│   └── dataset.yaml       # 数据集配置
├── data/                   # 数据集
│   ├── train/             # 训练集
│   ├── valid/             # 验证集
│   └── test/              # 测试集
── frontend/               # 前端项目
│   ├── src/
│   │   ├── api/           # API请求封装
│   │   ├── views/         # 页面组件
│   │   ├── components/    # 通用组件
│   │   └── router/        # 路由配置
│   └── package.json
├── models/                 # 模型相关
│   ├── predict.py         # 推理模块
│   ├── adaptive_confidence.py  # 自适应置信度阈值
│   └── severity_assessment.py  # 严重程度评估
├── results/                # 训练结果
│   ├── ablation_study/    # 消融实验结果
│   │   ├── exp1_baseline/
│   │   ├── exp2_sppf/     # 最佳模型（SPPF增强）
│   │   ├── exp3_augmentation/
│   │   ├── exp4_transfer/
│   │   └── exp5_full/
│   └── stats/             # 统计数据
├── utils/                  # 工具函数
├── requirements.txt        # Python依赖
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- CUDA 11.8+（可选，用于GPU加速）

### 后端安装

```bash
# 进入项目根目录
cd CottonDiseaseIdentification

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 前端安装

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

### 启动服务

```bash
# 启动后端（在项目根目录）
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# 启动前端（在frontend目录）
npm run dev
```

访问 http://localhost:5173 即可使用系统。

## API接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/predict` | POST | 图片预测，返回检测结果和标注图 |
| `/api/diseases` | GET | 获取所有病害信息 |
| `/api/model/info` | GET | 获取当前模型性能指标 |
| `/api/annotated-image/{path}` | GET | 获取标注后的图片 |
| `/api/statistics` | GET | 获取系统统计数据 |
| `/api/knowledge-graph` | GET | 获取知识图谱数据 |
| `/api/health` | GET | 健康检查 |

## 模型性能

### 消融实验结果

| 实验 | 描述 | mAP@0.5 | mAP@0.5:0.95 |
|------|------|---------|-------------|
| exp1_baseline | 基线模型 | - | - |
| exp2_sppf | SPPF增强（最佳） | 85.04% | - |
| exp3_augmentation | 数据增强优化 | - | - |
| exp4_transfer | 迁移学习 | - | - |
| exp5_full | 完整配置 | - | - |

### 各类别AP@0.5

| 病害类别 | AP@0.5 | 自适应阈值 |
|----------|--------|-----------|
| 健康 (Healthy) | 99.24% | 0.70 |
| 灰霉病 (Grey Mildew) | 99.50% | 0.45 |
| 枯萎病 (Blight) | 93.26% | 0.65 |
| 叶斑病 (Leaf Spot) | 78.03% | 0.50 |
| 青枯病 (Wilt) | 75.44% | 0.55 |
| 卷叶病 (Curl) | - | - |

## 训练配置

系统预置了四种训练强度配置：

| 配置 | Epochs | Batch Size | 学习率 | 描述 |
|------|--------|-----------|--------|------|
| fast | 50 | 16 | 0.001 | 快速训练，适合初步测试 |
| balanced | 100 | 16 | 0.001 | 平衡训练，精度和速度兼顾 |
| high_accuracy | 150 | 8 | 0.0005 | 高精度训练，时间较长 |
| ultra_accuracy | 200 | 4 | 0.0005 | 超高精度训练 |

### 数据增强配置

- Mosaic: 1.0（开启）
- Mixup: 0.0（关闭）
- Copy-Paste: 0.0（关闭）
- Auto Augment: randaugment
- Erasing: 0.4

## 数据集

系统支持6种棉花病害类别：

| ID | 类别 | 英文名 | 中文名 |
|----|------|--------|--------|
| 0 | blight | Blight | 枯萎病 |
| 1 | curl | Curl | 卷叶病 |
| 2 | grey_mildew | Grey Mildew | 灰霉病 |
| 3 | healthy | Healthy | 健康 |
| 4 | leaf_spot | Leaf Spot | 叶斑病 |
| 5 | wilt | Wilt | 青枯病 |

## 许可证

本项目仅供学术研究和毕业设计使用。

## 联系方式

如有问题或建议，欢迎联系。
=======
# CottonDiseaseIdentification
内蒙古棉田棉花病害识别与智能防治建议系统
>>>>>>> 3ccbac19e7f02f000172f73c77bf94381f62b92c
