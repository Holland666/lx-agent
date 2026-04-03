# api.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from agent_core import run_agent_with_history
from config import MAX_HISTORY_LENGTH

app = FastAPI()

# 内存会话存储 {session_id: [messages]}
sessions = {}

class ChatRequest(BaseModel):
    prompt: str
    session_id: str = "default"   # 不提供则使用默认会话

@app.post("/chat", response_class=PlainTextResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id
    # 初始化新会话（带系统提示词）
    if session_id not in sessions:
        sessions[session_id] = [
            {"role": "system", "content": "你是一个友好、乐于助人的助手。请用中文回答，保持简洁清晰，不要输出无关的思考过程。"}
        ]
    # 添加用户消息
    sessions[session_id].append({"role": "user", "content": request.prompt})

    try:
        # 调用 Agent 获取回答
        answer = run_agent_with_history(sessions[session_id])
        # 将助手回答加入历史
        sessions[session_id].append({"role": "assistant", "content": answer})
        # 限制历史长度（保留系统提示 + 最近 N 条）
        if len(sessions[session_id]) > MAX_HISTORY_LENGTH + 1:  # +1 因为系统提示占一条
            sessions[session_id] = [sessions[session_id][0]] + sessions[session_id][-MAX_HISTORY_LENGTH:]
        return answer
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)