"""
FastAPI服务器 - 为前端提供多智能体协调API接口
支持文字+图片输入，返回统一文字回答
"""

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import base64
import io
from typing import Optional
import uvicorn

# 导入您的LangChain协调器
from langchain_agent_coordinator import LangChainCoordinator

app = FastAPI(title="多智能体协调系统API", version="1.0.0")

# 允许跨域请求（前端调用需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境要设置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化协调器
coordinator = LangChainCoordinator()

@app.get("/")
def read_root():
    """API根路径"""
    return {"message": "多智能体协调系统API服务运行中"}

@app.post("/api/query")
async def process_query(
    text: str = Form(...),  # 文字问题
    image: Optional[UploadFile] = File(None)  # 可选的图片文件
):
    """
    处理用户查询（文字+图片）
    
    参数:
    - text: 用户文字问题
    - image: 可选的图片文件
    
    返回:
    - 统一的文字回答
    """
    try:
        image_data = None
        
        # 处理图片文件
        if image:
            # 读取图片内容并转为base64
            image_content = await image.read()
            image_base64 = base64.b64encode(image_content).decode('utf-8')
            image_data = f"data:{image.content_type};base64,{image_base64}"
            print(f"📷 接收到图片: {image.filename}, 大小: {len(image_content)} bytes")
        
        # 调用协调器处理
        print(f"🔄 处理查询: {text}")
        result = coordinator.coordinate_and_answer(text, image_data)
        
        return {
            "success": True,
            "query": text,
            "has_image": bool(image_data),
            "answer": result,
            "timestamp": "2024-01-01T00:00:00Z"  # 实际使用时用真实时间戳
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "query": text,
            "has_image": bool(image_data) if 'image_data' in locals() else False
        }

@app.get("/api/health")
def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "多智能体协调系统"}

@app.get("/api/conversation-history")
def get_conversation_history():
    """获取对话历史"""
    history = coordinator.get_conversation_history()
    return {"history": history}

if __name__ == "__main__":
    print("🚀 启动多智能体协调系统API服务器...")
    print("📝 API文档地址: http://localhost:8000/docs")
    print("🔗 前端调用地址: http://localhost:8000/api/query")
    uvicorn.run(app, host="0.0.0.0", port=8000) 