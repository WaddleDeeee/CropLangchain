"""
多智能体农业问答系统
包含三个智能体：疾病诊断、问答、治疗意见
使用LangChain进行协调和整合
"""

import asyncio
import json
from typing import Dict, List, Any
from langchain.schema import HumanMessage, SystemMessage
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import time


class AgentResponse(BaseModel):
    """智能体响应模型"""
    content: str = Field(description="智能体的回答内容")
    confidence: float = Field(description="回答的置信度", ge=0.0, le=1.0)
    reasoning: str = Field(description="推理过程")


class CoordinatedResponse(BaseModel):
    """协调后的统一响应"""
    final_answer: str = Field(description="最终整合的回答")
    agent_contributions: Dict[str, str] = Field(description="各智能体的贡献")
    confidence_score: float = Field(description="整体置信度")
    reasoning: str = Field(description="协调推理过程")


class MockAgentAPI:
    """模拟智能体API"""
    
    def __init__(self, agent_type: str):
        self.agent_type = agent_type
        
    async def call_api(self, query: str) -> AgentResponse:
        """模拟API调用"""
        # 模拟网络延迟
        await asyncio.sleep(0.5)
        
        # 根据智能体类型返回不同的模拟响应
        if self.agent_type == "disease_diagnosis":
            return AgentResponse(
                content="根据症状分析，这可能是水稻纹枯病。主要特征：叶片出现褐色病斑，湿度大时病斑扩展迅速。",
                confidence=0.85,
                reasoning="基于叶片症状和湿度条件进行诊断"
            )
        elif self.agent_type == "qa":
            return AgentResponse(
                content="水稻纹枯病是由立枯丝核菌引起的真菌性病害，主要危害水稻叶片和叶鞘。",
                confidence=0.90,
                reasoning="从病害定义和病原体角度回答"
            )
        elif self.agent_type == "treatment":
            return AgentResponse(
                content="建议使用井冈霉素或三唑酮进行化学防治，同时加强田间管理，控制湿度。",
                confidence=0.80,
                reasoning="综合考虑化学防治和农业防治措施"
            )
        else:
            return AgentResponse(
                content="无法识别的问题类型",
                confidence=0.0,
                reasoning="未知智能体类型"
            )


class MultiAgentCoordinator:
    """多智能体协调器"""
    
    def __init__(self):
        # 初始化三个模拟智能体
        self.disease_agent = MockAgentAPI("disease_diagnosis")
        self.qa_agent = MockAgentAPI("qa")
        self.treatment_agent = MockAgentAPI("treatment")
        
        # 协调提示模板
        self.coordination_prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个农业专家协调器，需要整合三个智能体的回答：
            1. 疾病诊断智能体：负责识别和诊断农业病害
            2. 问答智能体：负责提供病害相关知识
            3. 治疗意见智能体：负责提供治疗方案
            
            请整合它们的回答，提供一个完整、准确、有用的最终答案。"""),
            ("human", """用户问题：{user_query}
            
            疾病诊断智能体回答：{disease_response}
            问答智能体回答：{qa_response}
            治疗意见智能体回答：{treatment_response}
            
            请整合这些回答，提供最终答案。""")
        ])
        
        # 输出解析器
        self.output_parser = PydanticOutputParser(pydantic_object=CoordinatedResponse)
    
    async def coordinate_agents(self, user_query: str) -> CoordinatedResponse:
        """协调三个智能体"""
        print(f"🔄 正在协调智能体处理问题：{user_query}")
        
        # 并行调用三个智能体
        tasks = [
            self.disease_agent.call_api(user_query),
            self.qa_agent.call_api(user_query),
            self.treatment_agent.call_api(user_query)
        ]
        
        disease_response, qa_response, treatment_response = await asyncio.gather(*tasks)
        
        print(f"✅ 疾病诊断智能体：{disease_response.content[:50]}...")
        print(f"✅ 问答智能体：{qa_response.content[:50]}...")
        print(f"✅ 治疗意见智能体：{treatment_response.content[:50]}...")
        
        # 整合回答（这里简化处理，实际可以使用LLM进行更智能的整合）
        final_answer = f"""
{disease_response.content}

{qa_response.content}

{treatment_response.content}
        """.strip()
        
        agent_contributions = {
            "disease_diagnosis": disease_response.content,
            "qa": qa_response.content,
            "treatment": treatment_response.content
        }
        
        # 计算平均置信度
        avg_confidence = (disease_response.confidence + qa_response.confidence + treatment_response.confidence) / 3
        
        return CoordinatedResponse(
            final_answer=final_answer,
            agent_contributions=agent_contributions,
            confidence_score=avg_confidence,
            reasoning="通过整合三个专业智能体的回答，提供全面的农业问题解决方案"
        )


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
        self.conversation_history.append({"role": "assistant", "content": response.final_answer})
        
        print(f"\n🤖 系统回答：\n{response.final_answer}")
        print(f"\n📊 置信度：{response.confidence_score:.2f}")
        
        return response.final_answer
    
    def get_conversation_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.conversation_history


async def main():
    """主函数"""
    print("🌾 农业多智能体问答系统启动")
    print("=" * 50)
    
    chat_system = ChatSystem()
    
    # 示例对话
    test_questions = [
        "我的水稻叶子出现了褐色斑点，这是什么病？",
        "如何预防水稻纹枯病？",
        "小麦叶子发黄是什么原因？"
    ]
    
    for question in test_questions:
        await chat_system.chat(question)
        print("\n" + "="*50 + "\n")
        await asyncio.sleep(1)  # 稍微停顿一下
    
    print("✅ 测试完成！")


if __name__ == "__main__":
    # 运行测试
    asyncio.run(main()) 