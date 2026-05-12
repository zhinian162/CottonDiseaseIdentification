from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
from pathlib import Path
import tempfile
import shutil
import pandas as pd
import yaml
import json
import time
from models.predict import predict_image
from models.adaptive_confidence import AdaptiveConfidenceThreshold
from models.severity_assessment import SeverityAssessor
from config.config import RESULTS_DIR, DATA_DIR
from api.statistics import stats_manager
from api.knowledge_graph import KNOWLEDGE_GRAPH_DATA
from api.llm_chat import chat_with_llm, chat_with_llm_stream
from fastapi.responses import StreamingResponse
import cv2

# 初始化自适应置信度阈值和严重程度评估器
adaptive_conf = AdaptiveConfidenceThreshold()
severity_assessor = SeverityAssessor()

app = FastAPI(title="棉花病害识别系统", version="1.0.0")

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DISEASE_TREATMENTS = {
    "blight": {
        "name": "枯萎病",
        "description": "叶片出现枯萎症状，影响植株生长",
        "treatment": "使用抗病品种，实行轮作，发病初期使用恶霉灵灌根，加强田间管理",
        "image_path": "test/images/blight-19-_jpg.rf.2ea72ac61a13b59cf5d550dd01c970c4.jpg"
    },
    "curl": {
        "name": "卷叶病",
        "description": "叶片卷曲变形，影响光合作用",
        "treatment": "防治传毒媒介（如蚜虫），清除病株，使用抗病品种，合理施肥",
        "image_path": "test/images/Cotton-Leaf-Curl-20-_jpg.rf.1a86295294b7b85613bbd02b9714b27a.jpg"
    },
    "grey mildew": {
        "name": "灰霉病",
        "description": "叶片表面出现灰色霉层",
        "treatment": "使用嘧霉胺、异菌脲等杀菌剂喷洒，加强田间通风，避免湿度过大",
        "image_path": "test/images/grey-mildew-26-_jpg.rf.7a6d3960b565c9f890972896e4976043.jpg"
    },
    "healthy": {
        "name": "健康",
        "description": "棉花生长状态良好，无需特殊处理",
        "treatment": "继续保持良好的田间管理，定期监测",
        "image_path": "test/images/healthy-1-_jpg.rf.f4c1fd8c10ceffaab53219eef5b3437d.jpg"
    },
    "leaf spot": {
        "name": "叶斑病",
        "description": "叶片出现斑点，影响光合作用",
        "treatment": "使用多菌灵、代森锰锌等杀菌剂喷洒，加强田间通风，及时清理病叶",
        "image_path": "test/images/Alternaria-leafspot-20-_jpg.rf.f39ff9723d46ff1ed2b7f1cb28fb7343.jpg"
    },
    "wilt": {
        "name": "青枯病",
        "description": "维管束病害，导致植株青枯死亡",
        "treatment": "选用抗病品种，轮作倒茬，使用农用链霉素灌根，避免田间积水",
        "image_path": "test/images/fusarium-wilt-2-_jpg.rf.669921b5e2925576ab09aee22f34c6e0.jpg"
    }
}

CLASS_NAMES = {
    0: "blight",
    1: "curl",
    2: "grey mildew",
    3: "healthy",
    4: "leaf spot",
    5: "wilt"
}


@app.get("/")
async def root():
    return {"message": "棉花病害识别系统 API", "version": "1.0.0"}


@app.get("/api/health")
async def health_check():
    model_path = RESULTS_DIR / "ablation_study" / "exp2_sppf" / "weights" / "best.pt"
    return {
        "status": "healthy",
        "model_exists": model_path.exists(),
        "model_source": "exp2_sppf (最佳消融实验模型)"
    }


MODEL_CONFIGS = {
    "exp1_baseline": {
        "name": "基线模型 (exp1_baseline)",
        "description": "不使用预训练权重的基础配置"
    },
    "exp2_sppf": {
        "name": "SPPF增强模型 (exp2_sppf)",
        "description": "SPPF多尺度增强配置，消融实验中表现最佳"
    },
    "exp3_augmentation": {
        "name": "数据增强模型 (exp3_augmentation)",
        "description": "使用Mosaic等数据增强策略"
    },
    "exp4_transfer": {
        "name": "迁移学习模型 (exp4_transfer)",
        "description": "使用预训练权重进行迁移学习"
    },
    "exp5_full": {
        "name": "完整模型 (exp5_full)",
        "description": "融合所有优化策略的完整配置"
    }
}


@app.get("/api/model/list")
async def get_model_list():
    try:
        ablation_dir = RESULTS_DIR / "ablation_study"
        models = []
        for model_name, config in MODEL_CONFIGS.items():
            model_dir = ablation_dir / model_name
            model_path = model_dir / "weights" / "best.pt"
            models.append({
                "key": model_name,
                "name": config["name"],
                "description": config["description"],
                "exists": model_path.exists()
            })
        
        process_time = time.time() - time.time()
        
        return JSONResponse(content={
            "success": True,
            "data": models,
            "response_time": 0
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {str(e)}")


@app.get("/api/model/info")
async def get_model_info(model_name: str = "exp2_sppf"):
    start_time = time.time()
    
    if model_name not in MODEL_CONFIGS:
        raise HTTPException(status_code=404, detail=f"模型 {model_name} 不存在")
    
    model_config = MODEL_CONFIGS[model_name]
    model_dir = RESULTS_DIR / "ablation_study" / model_name
    model_path = model_dir / "weights" / "best.pt"
    results_csv = model_dir / "results.csv"
    args_yaml = model_dir / "args.yaml"
    ablation_results_json = RESULTS_DIR / "ablation_study_results.json"
    
    if not model_path.exists():
        raise HTTPException(status_code=404, detail=f"模型文件不存在: {model_name}")
    
    try:
        model_info = {
            "model_name": model_config["name"],
            "model_key": model_name,
            "model_path": str(model_path),
            "model_exists": True,
            "model_source": f"ablation_study/{model_name}",
            "model_description": model_config["description"],
            "training_config": {},
            "training_metrics": {},
            "final_metrics": {}
        }
        
        if args_yaml.exists():
            with open(args_yaml, 'r', encoding='utf-8') as f:
                args = yaml.safe_load(f)
                model_info["training_config"] = {
                    "epochs": args.get("epochs", 0),
                    "batch_size": args.get("batch", 0),
                    "image_size": args.get("imgsz", 0),
                    "optimizer": args.get("optimizer", ""),
                    "device": args.get("device", ""),
                    "cache": args.get("cache", ""),
                    "workers": args.get("workers", 0),
                    "learning_rate": args.get("lr0", 0)
                }
        
        if results_csv.exists():
            df = pd.read_csv(results_csv)
            last_row = df.iloc[-1]
            
            model_info["training_metrics"] = {
                "total_epochs": int(last_row["epoch"]),
                "total_time": round(float(last_row["time"]), 2),
                "train_loss": {
                    "box_loss": round(float(last_row["train/box_loss"]), 4),
                    "cls_loss": round(float(last_row["train/cls_loss"]), 4),
                    "dfl_loss": round(float(last_row["train/dfl_loss"]), 4)
                },
                "val_loss": {
                    "box_loss": round(float(last_row["val/box_loss"]), 4),
                    "cls_loss": round(float(last_row["val/cls_loss"]), 4),
                    "dfl_loss": round(float(last_row["val/dfl_loss"]), 4)
                }
            }
        
        # 从 ablation_study_results.json 读取最终性能指标
        if ablation_results_json.exists():
            with open(ablation_results_json, 'r', encoding='utf-8') as f:
                ablation_results = json.load(f)
                model_data = ablation_results.get(model_name, {})
                if model_data:
                    model_info["final_metrics"] = {
                        "precision": model_data.get("precision", 0),
                        "recall": model_data.get("recall", 0),
                        "mAP50": model_data.get("mAP50", 0),
                        "mAP50-95": model_data.get("mAP50_95", 0)
                    }
                    # 更新训练轮次为实际训练轮次
                    if "training_metrics" in model_info:
                        model_info["training_metrics"]["total_epochs"] = model_data.get("epochs", 0)
        
        process_time = time.time() - start_time
        
        return JSONResponse(content={
            "success": True,
            "data": model_info,
            "response_time": round(process_time, 3)
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型信息失败: {str(e)}")


@app.post("/api/predict")
async def predict_disease(file: UploadFile = File(...)):
    start_time = time.time()
    
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")
    
    temp_dir = tempfile.mkdtemp()
    temp_path = Path(temp_dir) / file.filename
    
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        model_path = RESULTS_DIR / "ablation_study" / "exp2_sppf" / "weights" / "best.pt"
        
        if not model_path.exists():
            raise HTTPException(status_code=404, detail="模型文件不存在，请检查 exp2_sppf 模型路径")
        
        results, annotated_image_path, inference_time = predict_image(str(model_path), str(temp_path))
        
        detections = []
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                disease_name = CLASS_NAMES.get(cls_id, "unknown")
                treatment = DISEASE_TREATMENTS.get(disease_name, {})
                
                detection = {
                    "disease_id": cls_id,
                    "disease_name": disease_name,
                    "disease_cn_name": treatment.get("name", "未知病害"),
                    "confidence": round(conf, 4),
                    "description": treatment.get("description", ""),
                    "treatment": treatment.get("treatment", ""),
                    "bbox": {
                        "x1": float(box.xyxy[0][0]),
                        "y1": float(box.xyxy[0][1]),
                        "x2": float(box.xyxy[0][2]),
                        "y2": float(box.xyxy[0][3])
                    }
                }
                detections.append(detection)
        
        annotated_image_relative_path = None
        if annotated_image_path:
            annotated_image_relative_path = str(Path(annotated_image_path).relative_to(RESULTS_DIR))
        
        # 应用自适应置信度阈值过滤
        filtered_detections = adaptive_conf.filter_detections(detections)
        
        # 获取图片尺寸并进行严重程度评估
        img = cv2.imread(str(temp_path))
        if img is not None:
            image_size = (img.shape[1], img.shape[0])  # (width, height)
            filtered_detections = severity_assessor.batch_assess(filtered_detections, image_size)
        
        stats_manager.record_prediction(file.filename, filtered_detections)
        
        process_time = time.time() - start_time
        
        return JSONResponse(content={
            "success": True,
            "image": file.filename,
            "detections": filtered_detections,
            "total_detections": len(filtered_detections),
            "raw_detections": len(detections),
            "adaptive_threshold_applied": True,
            "severity_assessment_applied": True,
            "annotated_image": annotated_image_relative_path,
            "response_time": round(process_time, 3),
            "inference_time": round(inference_time, 3)
        })
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")
    
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


@app.get("/api/annotated-image/{image_path:path}")
async def get_annotated_image(image_path: str):
    try:
        full_path = RESULTS_DIR / image_path
        if not full_path.exists():
            raise HTTPException(status_code=404, detail="标注图片不存在")
        
        return FileResponse(
            path=str(full_path),
            media_type="image/jpeg",
            filename=full_path.name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取标注图片失败: {str(e)}")


@app.get("/api/diseases")
async def get_disease_list():
    return {
        "diseases": [
            {
                "id": idx,
                "name": name,
                "cn_name": DISEASE_TREATMENTS.get(name, {}).get("name", ""),
                "description": DISEASE_TREATMENTS.get(name, {}).get("description", ""),
                "treatment": DISEASE_TREATMENTS.get(name, {}).get("treatment", ""),
                "image_path": DISEASE_TREATMENTS.get(name, {}).get("image_path", "")
            }
            for idx, name in CLASS_NAMES.items()
        ]
    }


@app.get("/api/disease-image/{image_path:path}")
async def get_disease_image(image_path: str):
    try:
        full_path = DATA_DIR / image_path
        if not full_path.exists():
            raise HTTPException(status_code=404, detail="病害图片不存在")
        
        return FileResponse(
            path=str(full_path),
            media_type="image/jpeg",
            filename=full_path.name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取病害图片失败: {str(e)}")


@app.get("/api/model/{model_name}/training-chart")
async def get_model_training_chart(model_name: str):
    try:
        if model_name not in MODEL_CONFIGS:
            raise HTTPException(status_code=404, detail=f"模型 {model_name} 不存在")
        
        model_dir = RESULTS_DIR / "ablation_study" / model_name
        results_png = model_dir / "results.png"
        
        if not results_png.exists():
            raise HTTPException(status_code=404, detail=f"训练结果图不存在: {model_name}")
        
        return FileResponse(
            path=str(results_png),
            media_type="image/png",
            filename=f"{model_name}_results.png"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取训练结果图失败: {str(e)}")


@app.get("/api/model/{model_name}/confusion-matrix")
async def get_model_confusion_matrix(model_name: str):
    try:
        if model_name not in MODEL_CONFIGS:
            raise HTTPException(status_code=404, detail=f"模型 {model_name} 不存在")
        
        model_dir = RESULTS_DIR / "ablation_study" / model_name
        confusion_png = model_dir / "confusion_matrix_normalized.png"
        
        if not confusion_png.exists():
            raise HTTPException(status_code=404, detail=f"混淆矩阵图不存在: {model_name}")
        
        return FileResponse(
            path=str(confusion_png),
            media_type="image/png",
            filename=f"{model_name}_confusion_matrix.png"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取混淆矩阵图失败: {str(e)}")


@app.get("/api/model/{model_name}/training-data")
async def get_model_training_data(model_name: str):
    try:
        if model_name not in MODEL_CONFIGS:
            raise HTTPException(status_code=404, detail=f"模型 {model_name} 不存在")
        
        model_dir = RESULTS_DIR / "ablation_study" / model_name
        results_csv = model_dir / "results.csv"
        
        if not results_csv.exists():
            raise HTTPException(status_code=404, detail=f"训练数据不存在: {model_name}")
        
        df = pd.read_csv(results_csv)
        
        training_data = {
            "epochs": df["epoch"].tolist(),
            "train_loss": {
                "box_loss": df["train/box_loss"].tolist(),
                "cls_loss": df["train/cls_loss"].tolist(),
                "dfl_loss": df["train/dfl_loss"].tolist()
            },
            "val_loss": {
                "box_loss": df["val/box_loss"].tolist(),
                "cls_loss": df["val/cls_loss"].tolist(),
                "dfl_loss": df["val/dfl_loss"].tolist()
            },
            "metrics": {
                "precision": df["metrics/precision(B)"].tolist(),
                "recall": df["metrics/recall(B)"].tolist(),
                "mAP50": df["metrics/mAP50(B)"].tolist(),
                "mAP50_95": df["metrics/mAP50-95(B)"].tolist()
            }
        }
        
        return JSONResponse(content={
            "success": True,
            "data": training_data
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取训练数据失败: {str(e)}")


@app.get("/api/statistics")
async def get_statistics():
    start_time = time.time()
    try:
        stats = stats_manager.get_statistics()
        process_time = time.time() - start_time
        return JSONResponse(content={
            "success": True,
            "data": stats,
            "response_time": round(process_time, 3)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@app.get("/api/statistics/daily")
async def get_daily_statistics(date: str = None):
    try:
        stats = stats_manager.get_daily_statistics(date)
        return JSONResponse(content={
            "success": True,
            "data": stats
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取每日统计信息失败: {str(e)}")


@app.get("/api/statistics/top-diseases")
async def get_top_diseases(limit: int = 10):
    try:
        top_diseases = stats_manager.get_top_diseases(limit)
        return JSONResponse(content={
            "success": True,
            "data": top_diseases
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取热门病害统计失败: {str(e)}")


@app.post("/api/statistics/reset")
async def reset_statistics():
    try:
        stats_manager.reset_statistics()
        return JSONResponse(content={
            "success": True,
            "message": "统计数据已重置"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重置统计数据失败: {str(e)}")


@app.get("/api/knowledge-graph")
async def get_knowledge_graph():
    start_time = time.time()
    try:
        process_time = time.time() - start_time
        return JSONResponse(content={
            "success": True,
            "data": KNOWLEDGE_GRAPH_DATA,
            "response_time": round(process_time, 3)
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取知识图谱失败: {str(e)}")


@app.post("/api/chat")
async def chat(request: dict):
    try:
        message = request.get("message", "")
        history = request.get("history", [])
        
        if not message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        response = await chat_with_llm(message, history)
        
        return JSONResponse(content={
            "success": True,
            "data": {
                "reply": response
            }
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天失败: {str(e)}")


@app.post("/api/chat/stream")
async def chat_stream(request: dict):
    """流式聊天接口"""
    try:
        message = request.get("message", "")
        history = request.get("history", [])
        
        if not message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        async def event_generator():
            async for chunk in chat_with_llm_stream(message, history):
                yield chunk
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
