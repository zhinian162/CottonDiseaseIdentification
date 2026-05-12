# -*- coding: utf-8 -*-
import httpx
import json
from config.llm_config import LLM_CONFIG, SYSTEM_PROMPT


async def chat_with_llm(message: str, history: list = None) -> str:
    """非流式聊天"""
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        if history:
            for msg in history[-10:]:
                messages.append({
                    "role": "user" if msg.get("role") == "user" else "assistant",
                    "content": msg.get("content", "")
                })
        
        messages.append({"role": "user", "content": message})
        
        async with httpx.AsyncClient(timeout=LLM_CONFIG["timeout"]) as client:
            response = await client.post(
                f"{LLM_CONFIG['api_base']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {LLM_CONFIG['api_key']}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": LLM_CONFIG["model"],
                    "messages": messages,
                    "max_tokens": LLM_CONFIG["max_tokens"],
                    "temperature": LLM_CONFIG["temperature"]
                }
            )
            
            if response.status_code != 200:
                error_detail = response.text
                return f"大模型服务调用失败（状态码：{response.status_code}）。\n\n请检查：\n1. API Key 是否正确\n2. API 地址是否正确\n3. 模型名称是否正确\n\n错误详情：{error_detail}"
            
            data = response.json()
            return data["choices"][0]["message"]["content"]
            
    except httpx.TimeoutException:
        return "请求超时，请稍后重试。"
    except Exception as e:
        return f"大模型服务暂时不可用，请检查配置。\n\n错误信息：{str(e)}"


async def chat_with_llm_stream(message: str, history: list = None):
    """流式聊天"""
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        if history:
            for msg in history[-10:]:
                messages.append({
                    "role": "user" if msg.get("role") == "user" else "assistant",
                    "content": msg.get("content", "")
                })
        
        messages.append({"role": "user", "content": message})
        
        async with httpx.AsyncClient(timeout=LLM_CONFIG["timeout"]) as client:
            async with client.stream(
                "POST",
                f"{LLM_CONFIG['api_base']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {LLM_CONFIG['api_key']}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": LLM_CONFIG["model"],
                    "messages": messages,
                    "max_tokens": LLM_CONFIG["max_tokens"],
                    "temperature": LLM_CONFIG["temperature"],
                    "stream": True  # 启用流式输出
                }
            ) as response:
                if response.status_code != 200:
                    error_detail = await response.aread()
                    yield f"data: {json.dumps({'error': f'大模型服务调用失败：{error_detail}'})}\n\n"
                    return
                
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:]  # 去掉 "data: " 前缀
                        if data_str == "[DONE]":
                            yield f"data: {json.dumps({'done': True})}\n\n"
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    content = delta["content"]
                                    yield f"data: {json.dumps({'content': content})}\n\n"
                        except json.JSONDecodeError:
                            continue
                            
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"
