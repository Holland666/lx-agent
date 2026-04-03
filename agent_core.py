# agent_core.py
import subprocess
from config import MODEL_NAME, OLLAMA_TIMEOUT
from tools import get_current_time, calculate

def _clean_ollama_output(raw_output: str) -> str:
    """去除模型输出中的思考过程）"""
    marker = "...done thinking.\n"
    if marker in raw_output:
        raw_output = raw_output.split(marker, 1)[1]
    if raw_output.startswith("Thinking...\n"):
        raw_output = raw_output.split("\n", 1)[1]
    return raw_output.rstrip("\n")

def _call_ollama(prompt: str) -> str:
    """通过子进程调用 Ollama 模型"""
    cmd = ["ollama", "run", MODEL_NAME, prompt]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=OLLAMA_TIMEOUT,
            encoding='utf-8'
        )
        if result.returncode != 0:
            return f"调用失败: {result.stderr.strip()}"
        return _clean_ollama_output(result.stdout)
    except subprocess.TimeoutExpired:
        return "请求超时，请稍后再试。"
    except Exception as e:
        return f"发生错误: {e}"

def build_prompt_from_history(messages: list) -> str:
    """将消息列表转换为 Ollama 可接受的纯文本 prompt"""
    lines = []
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        if role == "system":
            lines.append(f"System: {content}")
        elif role == "user":
            lines.append(f"User: {content}")
        elif role == "assistant":
            lines.append(f"Assistant: {content}")
    lines.append("Assistant:")
    return "\n".join(lines)

def run_agent_with_history(messages: list) -> str:
    """
    接收完整的对话历史（包含 system, user, assistant），
    先检查是否需要调用内置工具，否则调用模型生成回答。
    """
    last_user_msg = messages[-1]["content"] if messages else ""

    # 1. 时间工具
    if any(kw in last_user_msg for kw in ["时间", "几点", "现在"]):
        return f"当前时间是 {get_current_time()}。"

    # 2. 计算工具
    if any(kw in last_user_msg for kw in ["计算", "加", "减", "乘", "除", "等于"]):
        calc_result = calculate(last_user_msg)
        return calc_result if "错误" not in calc_result else _call_ollama(last_user_msg)

    # 3. 普通对话
    prompt = build_prompt_from_history(messages)
    return _call_ollama(prompt)