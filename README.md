<h1 align="center">🌾 CropLangchain</h1>
<p align="center"><strong>农业病害问答 · 多模块协调原型</strong></p>
<p align="center">诊断思路 → 病害知识 → 防治建议 → 统一回答</p>
<p align="center"><a href="#这个项目做什么">项目用途</a> · <a href="#目前能用到什么程度">可用范围</a> · <a href="#快速体验无需密钥">快速体验</a> · <a href="#后端接口">后端接口</a> · <a href="#验证记录">验证记录</a></p>

---

> **当前定位：可以运行的流程演示与后端原型。** 三个“专业智能体”主要由预设文本或关键词规则实现；当前没有真实病害识别模型，也没有接入农业知识库。上传图片不等于已经实现图片诊断。

## 这个项目做什么

设想的使用场景是：用户描述作物问题，系统协调三个分工不同的模块，最后给出一个综合回答。

| 模块 | 设想职责 | 当前实现 |
| :--- | :--- | :--- |
| 疾病诊断 | 结合症状或图片识别病害 | 固定文本，或针对“水稻＋斑点”“小麦＋发黄”的关键词规则 |
| 知识问答 | 解释病害及相关农业知识 | 预设文本，没有检索或知识库 |
| 防治建议 | 根据病害给出处理思路 | 预设文本，没有实时资料查询或专业审核 |
| 协调器 | 分发问题、选择工具、组织回答 | 简单异步拼接，或 LangChain ReAct Agent 调度 |
| API 服务 | 向前端提供文字与图片上传接口 | FastAPI 表单接口与内存中的对话历史 |

它适合学习多模块协作、LangChain 工具封装，以及前后端如何交换问题和回答。当前输出中的诊断、药剂文字和“置信度”是演示内容，不能作为真实病害判定或施药依据。

## 目前能用到什么程度

| 能力 | 状态 | 说明 |
| :--- | :---: | :--- |
| 无密钥命令行演示 | ✅ 已验证 | 两个纯 Python 版本可以输出回答、记录历史 |
| LangChain 工具调用流程 | ✅ 假模型验证 | 在 LangChain 0.3 环境中验证了工具调用链路 |
| HTTP 文字查询 | ✅ 假模型验证 | 表单输入、回答封装与历史接口可运行 |
| HTTP 图片上传 | ⚠️ 仅接收文件 | 接口能读取图片并转 Base64；图片内容未传入诊断工具 |
| 在线 LLM 服务 | ⏸️ 未验证 | 没有使用仓库中的密钥，也没有发出真实模型请求 |
| 病害视觉识别 | ❌ 未实现 | 没有视觉模型、图片特征提取或图像推理请求 |
| RAG / 向量检索 | ❌ 未实现 | 依赖清单虽列出向量库，但当前代码没有检索流程 |
| 多用户生产部署 | ❌ 尚未具备 | 会话隔离、鉴权、错误语义等仍需完善 |

## 调用流程

```mermaid
flowchart TD
    A["用户文字问题"] --> B{"选择入口"}
    B --> C["纯 Python 协调器"]
    B --> D["LangChain ReAct 协调器"]
    C --> E["并行调用三个模拟模块"]
    D --> F["由 LLM 选择并调用工具"]
    E --> G["整合模拟回答"]
    F --> G
    G --> H["文字回答与内存历史"]
    I["可选图片上传"] -.-> J["API 读取文件并转 Base64"]
    J -.-> K["当前仅在问题中添加图片标记"]
    K -.-> D
    style C fill:#e4f5ec,stroke:#44966c,color:#1d4931
    style D fill:#e8f0fc,stroke:#6089b5,color:#233c57
    style K fill:#fff3dd,stroke:#c99449,color:#674b20
```

纯 Python 版本会调用全部三个模拟模块；LangChain 版本由 ReAct Agent 决定调用哪些工具，并不保证每个问题都调用全部三个。

## 文件与版本导航

| 文件 | 用途 | 是否需要模型密钥 |
| :--- | :--- | :---: |
| [`simple_agent_system.py`](langchain/simple_agent_system.py) | 标准库实现的异步演示，自动运行三个示例问题 | 否 |
| [`no_llm_multi_agent.py`](langchain/no_llm_multi_agent.py) | 标准库实现的交互式演示，输入 `exit` 退出 | 否 |
| [`multi_agent_system.py`](langchain/multi_agent_system.py) | 带 Pydantic 响应模型的模拟版本；协调提示模板尚未用于真实 LLM 整合 | 否，但需要 LangChain / Pydantic 依赖 |
| [`langchain_agent_coordinator.py`](langchain/langchain_agent_coordinator.py) | 通过 LangChain Tool / ReAct Agent 调用三个模拟工具，配置目标是 SiliconFlow | 是，实际推理时需要 |
| [`langchain_multi_agent_skeleton.py`](langchain/langchain_multi_agent_skeleton.py) | 更简化的 LangChain 骨架，使用默认 ChatOpenAI 配置 | 是 |
| [`api_server.py`](langchain/api_server.py) | 封装 LangChain 协调器的 FastAPI 服务 | 跟随协调器配置 |
| [`test_api.py`](langchain/test_api.py) | 原始 SiliconFlow 连通性脚本 | 是；当前配置需先整理 |
| [`前端调用说明.md`](langchain/前端调用说明.md) | 表单、JavaScript、Python 和 cURL 调用示例 | 跟随后端配置 |

## 快速体验：无需密钥

最容易复现的是纯 Python 演示。以下两个入口只使用 Python 标准库，不需要安装 LangChain，不会调用在线模型。

```bash
git clone https://github.com/WaddleDeeee/CropLangchain.git
cd CropLangchain/langchain

# 自动运行示例问题
python simple_agent_system.py

# 或进入交互模式
python no_llm_multi_agent.py
```

交互模式中输入任意问题，输入 `exit` 结束。这里的“智能体 API”是本地模拟函数，不会访问真实诊断服务。

**一个需要留意的现象：** 在这两个版本中，即使提问内容完全不同，仍会得到相同的水稻病害演示回答。它们展示的是协调与整合过程，不是已实现的通用农业问答能力。历史列表记录了对话，但不会自动让模块理解上下文。

## LangChain 与后端环境

### 依赖兼容性

代码使用 `initialize_agent`、`AgentType`、旧版 `ChatOpenAI` 导入方式以及 `agent.run()`。原始 [`requirements.txt`](langchain/requirements.txt) 只设置最低版本，没有限制 LangChain 的主版本；直接安装可能解析到不兼容的新版本。

本次结构测试使用 **Python 3.11.4、LangChain 0.3.26、langchain-community 0.3.26、langchain-core 0.3.86**。若先阅读或复现旧接口，可在独立环境安装这一组版本：

```bash
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux 则使用：source .venv/bin/activate
python -m pip install "langchain==0.3.26" "langchain-community==0.3.26" "langchain-core==0.3.86"
python -m pip install fastapi uvicorn python-multipart httpx
```

以上是旧版结构测试环境，不是在线模型调用的完整验收。真实 ChatOpenAI 客户端还需要匹配的 `openai` SDK、有效模型权限、网络及服务商配置。长期维护时应规划迁移；参见 [LangChain v1 迁移指南](https://docs.langchain.com/oss/python/migrate/langchain-v1)。

### 在线模型配置前置事项

当前源码存在硬编码密钥，且主协调器与 `test_api.py` 的模型名、服务域名并不一致。**请先在对应服务商后台撤销或更换已经公开的凭据，并将代码改为从环境变量读取新密钥，再进行真实 API 测试。** 本次只补充文档，没有修改业务源码、迁移模型接口或清理 Git 历史。

项目当前并不会自动读取你新建的 `SILICONFLOW_API_KEY` 环境变量；只设置变量、没有修改 `create_llm()`，不会替换源码中的凭据。不要把新的有效密钥再次写入并提交到代码中。

模型名需以账号实际可用列表为准，不能假定源码中的历史模型仍然可用。接口格式见 [SiliconFlow Chat Completions 文档](https://docs.siliconflow.cn/docs/api/chat-completions-post)。

## 后端接口

下列接口来自现有 [`api_server.py`](langchain/api_server.py)。先完成上述依赖与模型配置，再在 `langchain/` 目录启动。仅做本机开发时可使用：

```bash
python -m uvicorn api_server:app --host 127.0.0.1 --port 8000
```

交互式接口文档：<http://127.0.0.1:8000/docs>。

| 方法 | 路径 | 输入 / 返回 |
| :--- | :--- | :--- |
| `GET` | `/` | 服务说明 |
| `GET` | `/api/health` | 固定健康状态，不探测在线模型 |
| `POST` | `/api/query` | 必填表单 `text`，可选文件 `image`；返回文字回答 |
| `GET` | `/api/conversation-history` | 当前进程内协调器保存的历史记录 |

文字请求示例：

```bash
curl -X POST "http://127.0.0.1:8000/api/query" -F "text=我的水稻叶子出现了褐色斑点"
```

Windows PowerShell 如遇 `curl` 别名差异，可将命令开头改为 `curl.exe`。图片请求可另加 `-F "image=@leaf.jpg"`，但当前仅能测试上传过程。

正常路径的响应字段示例：

```json
{
  "success": true,
  "query": "我的水稻叶子出现了褐色斑点",
  "has_image": false,
  "answer": "模型整合后的文字回答",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

这里的时间戳是源码中的固定值，并非请求发生时间；`has_image=true` 只表示接收了文件，不代表已经分析图片。

## 已知限制

### 1. 图片内容没有进入工具

API 将图片编码为 Data URL 后传给协调器，但协调器只在文字问题后添加 `[包含图片数据]`，随后调用 `agent.run()`。诊断工具没有收到实际图片字节或 Data URL，也没有调用视觉模型。它目前不能根据叶片照片识别病害。

### 2. 错误可能被包装成成功

协调器捕获模型异常后返回错误字符串；API 仍可能把该字符串包装为 `success: true`。因此需要检查实际回答，不能仅看成功标志。外部模型失败时，当前健康检查也仍可返回 `healthy`。

### 3. 历史记录不是完整的会话能力

历史只保存在内存列表中，进程重启后丢失；协调器没有把完整历史重新加入后续推理。API 使用全局协调器，也没有用户或会话隔离。

### 4. “置信度”不是验证过的诊断概率

纯 Python 版本将模拟模块中的固定数值取平均，得到展示用分数。它没有基于标注数据做概率校准或准确率验证。

### 5. 前端说明包含尚未实现的约定

原前端说明中的 10 MB 文件大小是建议，代码没有实现对应的上传大小限制。服务也没有实际图片解码校验、身份认证或请求限流。源码直接运行时绑定 `0.0.0.0`，CORS 允许所有来源；当前更适合隔离的本地开发环境。

## 验证记录

2026-12-06 对仓库原始代码副本进行了以下检查：

| 检查 | 结果 |
| :--- | :--- |
| 所有 Python 文件语法解析 | 通过 |
| 两个标准库演示各处理两个问题 | 通过；每个版本记录 4 条历史消息 |
| 完全不同的问题是否返回相同回答 | 是，确认其为模拟演示 |
| LangChain 0.3 工具调用 | 使用 `FakeListLLM` 验证通过 |
| 根接口、健康检查、文字查询、历史查询 | 使用 FastAPI TestClient 与假模型验证通过 |
| 缺少必填 `text` 字段 | 返回 HTTP 422 |
| 图片上传解析 | 通过；确认图片未到达诊断工具 |
| 模拟模型异常 | 确认 API 仍可能返回 `success: true` |
| 真实 SiliconFlow / OpenAI 请求 | 未执行，真实模型调用次数为 0 |

接口测试还使用了 FastAPI `0.165.2`、HTTPX `0.29.0` 和 python-multipart `0.0.34`。测试结果证明调用结构可运行，不证明农业回答正确，也不保证账号的在线模型配置可用。没有执行原始 `test_api.py`，没有使用公开凭据。

## 继续完善的顺序

1. 撤销公开凭据，改用环境变量，并整理一致的模型服务配置。
2. 给诊断、知识与建议模块接入真实、可独立验证的能力。
3. 建立图片到视觉模型的真实输入链路，并使用样例验证图片确实参与推理。
4. 统一异常、状态码和时间戳，再补充会话隔离与鉴权。
5. 根据有标注的数据集评估回答质量与病害识别表现，再讨论部署使用。

## 项目结构

```text
CropLangchain/
├── README.md
└── langchain/
    ├── simple_agent_system.py          # 无依赖自动演示
    ├── no_llm_multi_agent.py           # 无依赖交互演示
    ├── multi_agent_system.py           # Pydantic + 模拟模块
    ├── langchain_agent_coordinator.py  # ReAct 工具协调器
    ├── langchain_multi_agent_skeleton.py
    ├── api_server.py                   # FastAPI 服务
    ├── test_api.py                     # 在线模型连通性脚本
    ├── requirements.txt                # 原始依赖清单
    └── 前端调用说明.md
```

仓库另含原先提交的 IDE、系统与 Python 缓存文件，上图省略这些辅助文件。本次更新仅增加 README，保留原始实现供后续整理。
