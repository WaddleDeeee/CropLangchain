"""
不用大模型的多智能体农业问答系统
只负责分发问题和整合答案，不需要OpenAI等大模型
"""

import asyncio
import json
from typing import Dict, List
import time


class AgentResponse:
    """智能体响应模型"""
    def __init__(self, content: str, confidence: float = 0.8):
        self.content = content
        self.confidence = confidence


class MultiAgentCoordinator:
    """多智能体协调器（不用大模型）"""
    
    def __init__(self):
        # 初始化三个智能体API调用函数
        self.disease_agent = self._create_disease_agent()
        self.qa_agent = self._create_qa_agent()
        self.treatment_agent = self._create_treatment_agent()
    
    def _create_disease_agent(self):
        """创建疾病诊断智能体（模拟API）"""
        def call_api(query: str) -> AgentResponse:
            # TODO: 替换为真实疾病诊断API调用
            # 示例：return requests.post("http://disease-api.com", json={"query": query})
            return AgentResponse(
                content="【疾病诊断】根据症状分析，这可能是水稻纹枯病。主要特征：叶片出现褐色病斑，湿度大时病斑扩展迅速。",
                confidence=0.85
            )
        return call_api
    
    def _create_qa_agent(self):
        """创建问答智能体（模拟API）"""
        def call_api(query: str) -> AgentResponse:
            # TODO: 替换为真实问答API调用
            return AgentResponse(
                content="【相关知识】水稻纹枯病是由立枯丝核菌引起的真菌性病害，主要危害水稻叶片和叶鞘。",
                confidence=0.90
            )
        return call_api
    
    def _create_treatment_agent(self):
        """创建治疗意见智能体（模拟API）"""
        def call_api(query: str) -> AgentResponse:
            # TODO: 替换为真实治疗意见API调用
            return AgentResponse(
                content="【治疗建议】建议使用井冈霉素或三唑酮进行化学防治，同时加强田间管理，控制湿度。",
                confidence=0.80
            )
        return call_api
    
    async def coordinate_agents(self, user_query: str) -> str:
        """协调三个智能体，整合输出"""
        print(f"🔄 正在协调智能体处理问题：{user_query}")
        
        # 并行调用三个智能体API
        tasks = [
            asyncio.to_thread(self.disease_agent, user_query),
            asyncio.to_thread(self.qa_agent, user_query),
            asyncio.to_thread(self.treatment_agent, user_query)
        ]
        
        # 等待所有智能体返回结果
        disease_response, qa_response, treatment_response = await asyncio.gather(*tasks)
        
        print(f"✅ 疾病诊断智能体：{disease_response.content[:30]}...")
        print(f"✅ 问答智能体：{qa_response.content[:30]}...")
        print(f"✅ 治疗意见智能体：{treatment_response.content[:30]}...")
        
        # 整合三个智能体的回答（不用大模型，直接拼接）
        final_answer = f"""
{disease_response.content}

{qa_response.content}

{treatment_response.content}

---
📊 整体置信度：{(disease_response.confidence + qa_response.confidence + treatment_response.confidence) / 3:.2f}
        """.strip()
        
        return final_answer


class ChatSystem:
    """聊天系统主类"""
    
    def __init__(self):
        self.coordinator = MultiAgentCoordinator()
        self.conversation_history = []
    
    async def chat(self, user_input: str) -> str:
        """处理用户输入并返回回答"""
        print(f"\n👤 用户：{user_input}")
        
        # 记录对话历史
        self.conversation_history.append({"role": "user", "content": user_input})
        
        # 协调智能体
        response = await self.coordinator.coordinate_agents(user_input)
        
        # 记录回答
        self.conversation_history.append({"role": "assistant", "content": response})
        
        print(f"\n🤖 系统回答：\n{response}")
        
        return response
    
    def get_conversation_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.conversation_history


async def main():
    """主函数"""
    print("🌾 多智能体农业问答系统（无大模型版本）")
    print("=" * 50)
    print("💡 特点：")
    print("   - 不使用大模型，无需API Key")
    print("   - 直接调用三个智能体API")
    print("   - 简单整合输出结果")
    print("=" * 50)
    
    chat_system = ChatSystem()
    
    while True:
        user_query = input("\n👤 请输入您的农业问题（输入exit退出）：\n> ")
        if user_query.strip().lower() == "exit":
            print("👋 再见！")
            break
        
        try:
            await chat_system.chat(user_query)
        except Exception as e:
            print(f"❌ 处理问题时出错：{e}")
        
        print("\n" + "="*50)


if __name__ == "__main__":
    # 运行测试
    asyncio.run(main()) 