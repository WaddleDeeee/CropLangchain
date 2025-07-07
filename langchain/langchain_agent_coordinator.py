"""
使用LangChain协调调度三个智能体的农业问答系统
用LangChain的Tool和Agent框架来调度，现在用模拟智能体
"""

from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
from langchain_community.llms import FakeListLLM
import asyncio
import json
from typing import Dict, List


# 1. 三个智能体的API调用函数（目前模拟，后续替换为真实API）
def call_disease_diagnosis_api(query: str, image_data: str = None) -> str:
    """疾病诊断智能体API调用 - 支持文字+图片"""
    # TODO: 替换为真实疾病诊断API
    # 示例：response = requests.post("http://disease-api.com", json={"query": query, "image": image_data})
    # return response.json()["answer"]
    
    # 模拟API调用
    diagnosis_result = ""
    
    # 如果有图片，优先处理图片诊断
    if image_data:
        diagnosis_result += "【图片诊断】已接收到农作物图片，正在分析病害症状...\n"
    
    # 处理文字描述
    if "水稻" in query and "斑点" in query:
        diagnosis_result += "【疾病诊断】根据症状分析，这可能是水稻纹枯病。主要特征：叶片出现褐色病斑，湿度大时病斑扩展迅速。"
    elif "小麦" in query and "发黄" in query:
        diagnosis_result += "【疾病诊断】根据症状分析，这可能是小麦条锈病。主要特征：叶片出现黄色条状病斑。"
    else:
        diagnosis_result += "【疾病诊断】需要更多症状信息来进行准确诊断。"
    
    return diagnosis_result


def call_qa_knowledge_api(query: str) -> str:
    """问答知识智能体API调用"""
    # TODO: 替换为真实问答API
    # 示例：response = requests.post("http://qa-api.com", json={"query": query})
    # return response.json()["answer"]
    
    # 模拟API调用
    if "水稻纹枯病" in query:
        return "【相关知识】水稻纹枯病是由立枯丝核菌引起的真菌性病害，主要危害水稻叶片和叶鞘。"
    elif "小麦条锈病" in query:
        return "【相关知识】小麦条锈病是由条锈菌引起的真菌性病害，主要危害小麦叶片。"
    else:
        return "【相关知识】这是常见的农业病害，需要根据具体症状进行识别。"


def call_treatment_advice_api(query: str) -> str:
    """治疗建议智能体API调用"""
    # TODO: 替换为真实治疗建议API
    # 示例：response = requests.post("http://treatment-api.com", json={"query": query})
    # return response.json()["answer"]
    
    # 模拟API调用
    if "水稻" in query:
        return "【治疗建议】建议使用井冈霉素或三唑酮进行化学防治，同时加强田间管理，控制湿度。"
    elif "小麦" in query:
        return "【治疗建议】建议使用三唑酮或戊唑醇进行化学防治，注意轮作和清洁田园。"
    else:
        return "【治疗建议】建议根据具体病害类型选择合适的防治方法，同时加强农业防治措施。"


# 2. 封装成LangChain工具
disease_tool = Tool(
    name="疾病诊断智能体",
    func=call_disease_diagnosis_api,
    description="负责识别和诊断农业病害，支持文字描述和图片输入，输出疾病诊断结果"
)

qa_tool = Tool(
    name="问答知识智能体", 
    func=call_qa_knowledge_api,
    description="负责提供农业病害相关知识，输入农业问题，输出相关知识解答"
)

treatment_tool = Tool(
    name="治疗建议智能体",
    func=call_treatment_advice_api, 
    description="负责提供农业病害治疗方案，输入农业问题，输出治疗建议"
)


# 3. 使用SiliconFlow模型
from langchain_community.chat_models import ChatOpenAI
def create_llm():
    """创建SiliconFlow LLM，用于LangChain Agent"""
    return ChatOpenAI(
        openai_api_key="sk-vzkpfojufhwkorzikyahgcwpefttlgepilkmdtzwbezmzsmq",  # 您的SiliconFlow API Key
        openai_api_base="https://api.siliconflow.cn/v1",  # SiliconFlow API基础URL (修正)
        model="deepseek-ai/DeepSeek-V3",  # SiliconFlow支持的模型 (修正)
        temperature=0.1
    )


# 4. 初始化LangChain Agent
llm = create_llm()
agent = initialize_agent(
    tools=[disease_tool, qa_tool, treatment_tool],
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True,
    handle_parsing_errors=True
)


class LangChainCoordinator:
    """LangChain智能体协调器"""
    
    def __init__(self):
        self.agent = agent
        self.conversation_history = []
    
    def coordinate_and_answer(self, user_query: str, image_data: str = None) -> str:
        """使用LangChain Agent协调三个智能体并输出统一回答 - 支持文字+图片"""
        print(f"🔄 LangChain Agent正在协调智能体处理问题：{user_query}")
        if image_data:
            print("📷 检测到图片输入，将传递给疾病诊断智能体")
        
        try:
            # 如果有图片，需要特殊处理
            if image_data:
                # 构建包含图片信息的查询
                enhanced_query = f"{user_query} [包含图片数据]"
                # 这里可以进一步优化，让LangChain知道有图片可用
                result = self.agent.run(enhanced_query)
            else:
                # 纯文字查询
                result = self.agent.run(user_query)
            
            # 记录对话历史
            self.conversation_history.append({"role": "user", "content": user_query, "has_image": bool(image_data)})
            self.conversation_history.append({"role": "assistant", "content": result})
            
            return result
            
        except Exception as e:
            error_msg = f"❌ LangChain Agent协调出错：{e}"
            print(error_msg)
            return error_msg
    
    def get_conversation_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.conversation_history


def main():
    """主函数"""
    print("🌾 LangChain多智能体协调系统")
    print("=" * 50)
    print("💡 特点：")
    print("   - 使用LangChain Tool和Agent框架")
    print("   - 智能调度三个专业智能体")
    print("   - 统一整合输出答案")
    print("   - 支持文字+图片输入")
    print("   - 使用DeepSeek大模型API")
    print("=" * 50)
    
    coordinator = LangChainCoordinator()
    
    while True:
        print("\n👤 请选择输入方式：")
        print("1. 纯文字输入")
        print("2. 文字+图片输入（模拟）")
        print("3. 退出")
        
        choice = input("请选择 (1/2/3): ").strip()
        
        if choice == "3":
            print("👋 再见！")
            break
        elif choice == "1":
            user_query = input("请输入您的农业问题：\n> ")
            print("\n🤖 LangChain Agent正在协调智能体...")
            result = coordinator.coordinate_and_answer(user_query)
            print(f"\n🤖 统一回答：\n{result}")
        elif choice == "2":
            user_query = input("请输入您的农业问题：\n> ")
            image_path = input("请输入图片路径（模拟，直接回车跳过）：\n> ")
            image_data = f"模拟图片数据: {image_path}" if image_path else None
            print("\n🤖 LangChain Agent正在协调智能体...")
            result = coordinator.coordinate_and_answer(user_query, image_data)
            print(f"\n🤖 统一回答：\n{result}")
        else:
            print("❌ 无效选择，请重新输入")
        
        print("\n" + "="*50)


if __name__ == "__main__":
    main() 