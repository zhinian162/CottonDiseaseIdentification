import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from config.config import RESULTS_DIR

STATS_DIR = RESULTS_DIR / "stats"
STATS_FILE = STATS_DIR / "statistics.json"

STATS_DIR.mkdir(exist_ok=True)


class StatisticsManager:
    def __init__(self):
        self.stats = self._load_stats()
    
    def _load_stats(self) -> Dict:
        if STATS_FILE.exists():
            try:
                with open(STATS_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            "total_predictions": 0,
            "total_images": 0,
            "disease_counts": {},
            "daily_stats": {},
            "last_updated": None
        }
    
    def _save_stats(self):
        self.stats["last_updated"] = datetime.now().isoformat()
        with open(STATS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, ensure_ascii=False, indent=2)
    
    def record_prediction(self, image_name: str, detections: List[Dict]):
        today = datetime.now().strftime("%Y-%m-%d")
        
        self.stats["total_predictions"] += 1
        self.stats["total_images"] += 1
        
        if today not in self.stats["daily_stats"]:
            self.stats["daily_stats"][today] = {
                "predictions": 0,
                "images": 0,
                "disease_counts": {}
            }
        
        self.stats["daily_stats"][today]["predictions"] += 1
        self.stats["daily_stats"][today]["images"] += 1
        
        for detection in detections:
            disease_name = detection.get("disease_name", "unknown")
            
            if disease_name not in self.stats["disease_counts"]:
                self.stats["disease_counts"][disease_name] = 0
            self.stats["disease_counts"][disease_name] += 1
            
            if disease_name not in self.stats["daily_stats"][today]["disease_counts"]:
                self.stats["daily_stats"][today]["disease_counts"][disease_name] = 0
            self.stats["daily_stats"][today]["disease_counts"][disease_name] += 1
        
        self._save_stats()
    
    def get_statistics(self) -> Dict:
        return {
            "total_predictions": self.stats["total_predictions"],
            "total_images": self.stats["total_images"],
            "disease_counts": self.stats["disease_counts"],
            "daily_stats": self.stats["daily_stats"],
            "last_updated": self.stats["last_updated"]
        }
    
    def get_daily_statistics(self, date: Optional[str] = None) -> Dict:
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        return self.stats["daily_stats"].get(date, {
            "predictions": 0,
            "images": 0,
            "disease_counts": {}
        })
    
    def get_top_diseases(self, limit: int = 10) -> List[Dict]:
        sorted_diseases = sorted(
            self.stats["disease_counts"].items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {"disease_name": name, "count": count}
            for name, count in sorted_diseases[:limit]
        ]
    
    def reset_statistics(self):
        self.stats = {
            "total_predictions": 0,
            "total_images": 0,
            "disease_counts": {},
            "daily_stats": {},
            "last_updated": None
        }
        self._save_stats()


stats_manager = StatisticsManager()
