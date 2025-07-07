"""
LangChain多智能体农业问答系统骨架
三个智能体：疾病诊断、问答、治疗意见
后续可直接替换为真实API
"""

from langchain.tools import Tool
from langchain.agents import initialize_agent, AgentType
from langchain.chat_models import ChatOpenAI

# 1. 这里是三个智能体的API调用函数（目前用模拟，后续替换为真实API）
def call_disease_api(query: str) -> str:
    # TODO: 替换为真实疾病诊断API调用
    return "【疾病诊断智能体模拟回答】根据症状分析，这可能是水稻纹枯病。"

def call_qa_api(query: str) -> str:
    # TODO: 替换为真实问答API调用
    return "【问答智能体模拟回答】水稻纹枯病是由真菌引起的常见病害。"

def call_treatment_api(query: str) -> str:
    # TODO: 替换为真实治疗意见API调用
    return "【治疗意见智能体模拟回答】建议使用井冈霉素进行防治。"

# 2. 封装成LangChain工具

disease_tool = Tool(
    name="疾病诊断智能体",
    func=call_disease_api,
    description="负责识别和诊断农业病害"
)
qa_tool = Tool(
    name="问答智能体",
    func=call_qa_api,
    description="负责提供病害相关知识"
)
treatment_tool = Tool(
    name="治疗意见智能体",
    func=call_treatment_api,
    description="负责提供治疗方案"
)

# 3. 初始化LangChain Agent
llm = ChatOpenAI(temperature=0)
agent = initialize_agent(
    tools=[disease_tool, qa_tool, treatment_tool],
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)

def main():
    print("🌾 LangChain多智能体农业问答系统骨架启动")
    print("=" * 50)
    while True:
        user_query = input("\n👤 请输入您的农业问题（输入exit退出）：\n> ")
        if user_query.strip().lower() == "exit":
            print("👋 再见！")
            break
        print("\n🤖 智能体正在思考...")
        result = agent.run(user_query)
        print(f"\n🤖 系统回答：\n{result}")
        print("\n" + "="*50)

if __name__ == "__main__":
    main() 