"""
测试SiliconFlow API连接
"""

from langchain_community.chat_models import ChatOpenAI

def test_siliconflow_api():
    """测试SiliconFlow API连接"""
    try:
        print("🔍 测试SiliconFlow API连接...")
        
        # 创建LLM实例
        llm = ChatOpenAI(
            openai_api_key="sk-vzkpfojufhwkorzikyahgcwpefttlgepilkmdtzwbezmzsmq",
            openai_api_base="https://api.siliconflow.com/v1",
            model="qwen2.5-72b-instruct",
            temperature=0.1
        )
        
        print("✅ LLM实例创建成功")
        
        # 测试简单对话
        print("🤖 测试简单对话...")
        response = llm.invoke("你好，请简单回复一下")
        print(f"✅ API响应成功: {response.content}")
        
        return True
        
    except Exception as e:
        print(f"❌ API测试失败: {e}")
        return False

if __name__ == "__main__":
    test_siliconflow_api() 