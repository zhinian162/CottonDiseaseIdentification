import os
from pathlib import Path

# 智谱 AI (Zhipu AI) 配置
LLM_CONFIG = {
    "api_base": os.getenv("LLM_API_BASE", "https://open.bigmodel.cn/api/paas/v4"),
    "api_key": os.getenv("LLM_API_KEY", "d23418af727642648e8e0b5a3d307702.f6SHbAxpHlv8lS0b"),
    "model": os.getenv("LLM_MODEL", "glm-4-flash"),  # 智谱免费模型
    "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "1000")),
    "temperature": float(os.getenv("LLM_TEMPERATURE", "0.7")),
    "timeout": int(os.getenv("LLM_TIMEOUT", "30"))
}

SYSTEM_PROMPT = """你是一个专业的棉花病害识别助手。你的任务是回答用户关于棉花病害的问题。

你主要关注以下五种棉花病害：
1. 枯萎病 (blight) - 由镰刀菌引起的土传病害
2. 卷叶病 (curl) - 由病毒引起，通过蚜虫传播
3. 灰霉病 (grey mildew) - 由灰葡萄孢菌引起的真菌性病害
4. 叶斑病 (leaf spot) - 由链格孢菌引起的病害
5. 青枯病 (wilt) - 由青枯病菌引起的维管束病害

回答要求：
- 使用中文回答
- 回答要专业、准确、简洁
- 如果问题超出棉花病害范围，可以简要回答并引导回主题
- 提供实用的防治建议
"""
