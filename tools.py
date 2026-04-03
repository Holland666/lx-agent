# tools.py
from datetime import datetime

def get_current_time() -> str:
    """获取当前日期时间"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculate(expression: str) -> str:
    """安全计算数学表达式（仅允许基本运算）"""
    try:
        # 移除中文“计算”字样
        expr = expression.replace("计算", "").strip()
        # 只允许数字、运算符、括号、小数点
        if not all(c in "0123456789+-*/(). " for c in expr):
            return "错误：表达式包含非法字符"
        result = eval(expr, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算错误: {e}"

# 可在此添加更多工具，例如：
# def read_file(path: str) -> str: ...