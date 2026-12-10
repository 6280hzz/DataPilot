# DataPilot

**DataPilot — 基于大语言模型的智能数据分析 Agent**

DataPilot 是一个基于 Python、Pandas 和大语言模型构建的智能数据分析 Agent。用户可以通过自然语言提出数据分析需求，Agent 自动理解任务、规划执行步骤，并调用相应的数据分析工具，完成 CSV 数据读取、数据结构分析、缺失值统计、数值计算、条件筛选和数据可视化等任务，最终返回分析结果。

项目围绕大语言模型 Function Calling、Agent Loop、Planning、工具执行、上下文管理、RAG、MCP 和 Agent 工程化等核心技术展开，探索如何构建具备任务理解、任务规划、工具调用和异常处理能力的智能数据分析 Agent。

## 核心功能

### 1. 数据分析能力

- **CSV 数据读取**：支持读取 CSV 文件。
- **数据结构分析**：自动获取数据行数、列数和字段类型。
- **缺失值分析**：统计各列缺失值数量。
- **数值统计**：分析数值列的基本统计指标。
- **指定列计算**：根据自然语言要求计算指定数值列的平均值。
- **通用条件筛选**：支持等于（`==`）、大于（`>`）、小于（`<`）、大于等于（`>=`）和小于等于（`<=`）五种比较运算符，兼容数值比较和字符串精确匹配。

### 2. Agent 智能工具调用

- **Function Calling**：通过大语言模型自动选择合适的 Python 数据分析工具。
- **多工具协作**：支持根据复杂分析任务连续调用多个工具。
- **通用工具参数组装**：根据工具参数配置自动组装执行参数，减少重复代码。
- **Agent Loop**：支持模型与工具之间的多轮交互，逐步完成分析任务。
- **工具注册机制**：集中管理工具函数、工具描述、参数配置和 Function Calling Schema。

### 3. Planning 任务规划与执行

- **任务规划（Planning）**：根据用户自然语言需求生成 JSON 任务计划，明确执行步骤、工具名称、参数和依赖关系。
- **计划校验（Plan Validation）**：检查计划结构、工具名称、步骤编号、依赖关系和参数引用，拦截不合法的执行计划。
- **计划执行（Plan Execution）**：按照计划顺序调用 Python 数据分析工具，通过步骤结果引用实现多工具协作。
- **执行状态管理**：保存每一步的执行结果，供后续步骤引用。
- **执行错误处理**：遇到工具执行失败或参数异常时停止后续步骤，避免继续执行无效任务。

### 4. 参数校验与错误处理

- **工具参数校验**：根据用户原始需求校验模型生成的工具参数，拦截不符合任务要求的参数。
- **错误反馈机制**：将参数校验错误反馈给大语言模型，支持重新生成工具调用参数。
- **自动重试机制**：支持工具参数校验失败后的自动重试，并设置最大重试次数，避免无限循环。
- **工具异常捕获**：在工具执行边界捕获运行时异常，避免普通工具执行错误直接导致 Agent 意外中断。

### 5. 数据可视化

- **柱状图（Bar Chart）**：根据指定列生成柱状图，展示不同类别的数据差异。
- **折线图（Line Chart）**：根据指定列生成折线图，展示数据变化趋势。
- **散点图（Scatter Chart）**：根据指定列生成散点图，观察两个数值变量之间的分布关系。
- **图片自动保存**：支持将生成的图表保存为 PNG 文件，默认存放在 `reports/` 目录。
- **Planning 集成**：支持 Agent 根据任务计划自动调用绘图工具，实现数据读取与图表生成的连续执行。

### 6. 对话记忆与数据状态管理

- **连续对话记忆**：保存当前会话的对话历史，使 Agent 能够理解用户的后续追问。
- **数据状态保存**：在当前 Python 进程中保存已加载的 DataFrame，避免连续对话时重复读取 CSV。
- **会话重置**：支持清空当前对话历史和已加载的数据，开启新的分析会话。
- **独立会话模块**：通过 `session.py` 集中管理当前会话的对话历史和数据状态。

### 7. RAG 知识库问答

- **文档加载（Document Loading）**：支持读取本地 TXT 知识库文件。
- **文本切分（Chunking）**：按照章节和段落优先切分文档，将长文本拆分为适合语义检索的文本块。
- **文本向量化（Embedding）**：使用 Sentence Transformers 和 `BAAI/bge-small-zh-v1.5` 中文向量模型，将文本转换为 512 维向量。
- **语义检索（Semantic Retrieval）**：使用余弦相似度计算用户问题与知识块之间的语义相似度，返回 Top-K 相关知识。
- **RAG 上下文增强**：将检索到的知识注入当前用户消息，为大语言模型提供相关背景信息。
- **RAG 与 Agent 协作**：RAG 检索流程已接入主 Agent，与原有 Function Calling 和 Agent Loop 协同工作。

### 8. MCP（Model Context Protocol）工具服务

- **MCP Server**：基于 MCP Python SDK 创建 DataPilot MCP Server，对外提供标准化的数据分析工具接口。
- **工具注册（Tool Registration）**：通过 `@mcp.tool()` 注册 CSV 读取、平均值计算和缺失值统计工具。
- **工具发现（Tool Discovery）**：MCP Client 连接 Server 后，自动发现服务端提供的工具及其描述。
- **工具调用（Tool Calling）**：通过 MCP Client 调用远程工具，实现 CSV 文件读取、指定列平均值计算和缺失值统计。
- **标准输入输出通信（stdio Transport）**：通过 stdio 实现 MCP Client 与 MCP Server 之间的进程通信。
- **MCP Adapter**：将 MCP 工具描述转换为 Agent 可使用的 Function Calling Schema。
- **双通道路由**：Agent 同时支持本地工具和 MCP 工具，并根据工具名称将调用请求路由到对应执行入口。
- **异常处理与资源清理**：覆盖连接失败降级、工具调用异常和 Client 断开连接后的状态清理。
- **客户端与服务端分离**：将 MCP Server、MCP Client 和 Adapter 独立实现，使数据分析能力能够通过标准协议对外提供。

### 9. Agent Evaluation 与 Observability

- **评估数据集（Evaluation Dataset）**：通过 `data/evaluation_cases.json` 管理标准化评估用例，定义用户输入、预期工具、预期参数和预期执行状态。
- **工具选择准确率（Tool Selection Accuracy）**：比较 Agent 实际调用的工具与预期工具，评估工具选择是否正确。
- **参数准确率（Parameter Accuracy）**：比较实际工具参数与标准参数，检查工具调用参数的正确性。
- **任务成功率（Task Success Rate）**：根据预期执行状态和实际工具执行状态，统计任务执行状态符合预期的比例。
- **工具执行成功率（Execution Success Rate）**：统计被记录的工具调用中成功执行的比例。
- **工具调用监控（Tool Call Observability）**：通过统一监控机制记录工具名称、执行参数、执行耗时、成功状态和异常信息。
- **Trace ID**：为工具调用生成唯一标识，便于定位和追踪执行过程。
- **Latency Tracking**：使用 `time.perf_counter()` 记录工具执行耗时。
- **Token Usage Tracking**：记录大语言模型调用的输入 Token、输出 Token 和总 Token 数量。
- **结构化日志（Structured Logging）**：使用 JSON 格式记录工具调用和模型 Token 使用情况，日志保存在 `reports/agent.log`。
- **评估报告（Evaluation Report）**：将评估结果和指标汇总保存为 `reports/evaluation_report.json`，支持模拟评估和真实 Agent 评估两种运行模式。

### 10. 配置管理与环境变量

- **集中式配置管理（Configuration Management）**：通过 `config.py` 统一管理模型 API Key、模型名称和 API Base URL。
- **环境变量加载**：使用 `python-dotenv` 从项目根目录的 `.env` 文件加载配置。
- **API Key 安全管理**：将真实 API Key 保存在本地 `.env` 文件中，并通过 `.gitignore` 防止密钥文件被提交到 GitHub。
- **示例配置文件**：提供 `.env.example`，方便开发者了解项目所需的环境变量。
- **配置校验（Configuration Validation）**：在模型客户端初始化前检查 API Key、模型名称和 API 地址。
- **模型配置解耦**：通过环境变量配置模型名称和 API Base URL，避免在 `llm.py` 中硬编码模型参数。
- **配置单元测试**：通过 pytest 测试正常配置、缺失配置、占位符和空白字符串等异常场景。

### 11. Docker 容器化部署

- **Docker 镜像**：基于 `python:3.11-slim` 构建项目运行环境。
- **CPU-only PyTorch**：通过 `constraints.txt` 将 PyTorch 约束为 CPU 版本，避免安装不必要的 CUDA 依赖。
- **依赖检查**：镜像构建过程中执行依赖安装与检查。
- **环境变量注入**：通过 `--env-file .env` 向容器注入模型 API 配置。
- **模型缓存持久化**：使用 Docker Volume 保存 Sentence Transformers 模型缓存，避免容器重建后重复下载。
- **报告目录持久化**：使用 Docker Volume 保存运行日志和评估报告。
- **构建上下文管理**：通过 `.dockerignore` 排除虚拟环境、敏感配置和不必要的本地文件。

## 技术栈

| 技术 | 用途 |
|---|---|
| Python | 核心开发语言 |
| Pandas | CSV 数据处理与分析 |
| Matplotlib | 数据可视化与图表生成 |
| OpenAI Python SDK | 大语言模型接口调用 |
| DeepSeek API | 提供大语言模型能力 |
| Function Calling | 模型与 Python 工具交互 |
| Agent Loop | 多轮模型与工具交互 |
| Planning | 自然语言任务规划 |
| JSON | 任务计划结构化表示 |
| Conversation Memory | 对话历史管理 |
| pytest | 自动化测试 |
| Git / GitHub | 版本控制与项目管理 |
| Sentence Transformers | 中文文本向量化与语义 Embedding |
| BAAI/bge-small-zh-v1.5 | 中文文本 Embedding 模型 |
| scikit-learn | 余弦相似度计算 |
| LangChain | 独立实践模块：Prompt Template、Output Parser、LCEL |
| LangChain Core | 独立实践模块：Prompt Template、Output Parser 和 LCEL 链式调用 |
| LangChain OpenAI | 独立实践模块：通过 OpenAI 兼容接口连接 DeepSeek |
| LangGraph | 独立实践模块：StateGraph、节点调度、条件路由和状态管理 |
| MCP Python SDK | MCP Server、MCP Client、工具注册、工具发现和 stdio 通信 |
| MCP（Model Context Protocol） | 标准化 Agent 与外部工具之间的交互协议 |
| Docker | 项目容器化构建与部署 |
| Python Logging | Agent 运行日志与异常追踪 |
| JSON Logging | 结构化工具调用日志记录 |
| UUID | 工具调用 Trace ID 生成 |
| time.perf_counter | 工具执行耗时统计 |
| Agent Evaluation | Agent 工具选择、参数和执行状态评估 |
| Observability | 工具调用监控、异常记录和 Token Usage 统计 |
| python-dotenv | 从 `.env` 文件加载环境变量 |

说明：LangChain 和 LangGraph 在本项目中作为独立实践模块，不属于主 Agent 默认运行流程的必需依赖。

## 项目结构

```text
DataPilot/
├── data/
│   ├── sample.csv
│   ├── students.csv
│   ├── knowledge_base.txt
│   └── evaluation_cases.json
├── reports/                     # 运行时生成的日志、报告和图表
│   ├── agent.log
│   ├── evaluation_report.json
│   └── *.png
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── agent.py
│   ├── llm.py
│   ├── planner.py
│   ├── registry.py
│   ├── session.py
│   ├── tools.py
│   ├── embedding.py
│   ├── document_loader.py
│   ├── rag.py
│   ├── evaluation.py
│   ├── observability.py
│   ├── langchain_practice.py
│   ├── langgraph_practice.py
│   ├── mcp_server.py
│   ├── mcp_client.py
│   ├── mcp_adapter.py
│   └── mcp_error_test.py
├── tests/
│   ├── test_config.py
│   ├── test_agent_retry.py
│   ├── test_document_loader.py
│   ├── test_evaluation.py
│   ├── test_observability.py
│   ├── test_rag.py
│   ├── test_validate_plan.py
│   ├── test_visualization.py
│   ├── test_mcp_adapter.py
│   └── test_mcp_integration.py
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── LICENSE
├── constraints.txt
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

`reports/` 中的日志、评估报告和图表由程序运行时生成，不要求这些文件全部预先存在于仓库中。

## 模块职责

| 模块 | 主要职责 |
|---|---|
| `config.py` | 集中管理环境变量和模型配置，加载 `.env` 文件，并校验 API Key、模型名称和 API Base URL |
| `agent.py` | Agent 主流程、工具调用处理、任务执行与对话编排，并通过统一工具执行入口接入可观测性监控 |
| `llm.py` | 封装 DeepSeek 大模型调用接口，支持普通对话、Function Calling 和 Token 使用量记录 |
| `planner.py` | 生成任务计划、校验计划结构和执行条件 |
| `registry.py` | 注册本地工具函数、管理工具描述、参数配置和 Function Calling Schema |
| `session.py` | 管理当前会话的对话历史和 DataFrame 状态 |
| `tools.py` | 实现 CSV 读取、数据分析、条件筛选和数据可视化工具 |
| `embedding.py` | 使用 SentenceTransformer 将文本转换为向量，并通过余弦相似度实现语义检索 |
| `document_loader.py` | 加载本地知识库文档，并按照章节、段落和文本长度进行切分 |
| `rag.py` | 组织知识库加载、文本切分和 Top-K 语义检索流程 |
| `evaluation.py` | 加载评估数据集，评估工具选择、参数匹配和执行状态，计算评估指标并生成 JSON 报告 |
| `observability.py` | 记录工具调用日志、Trace ID、执行耗时、异常信息和模型 Token 使用量 |
| `langchain_practice.py` | 独立练习 LangChain Prompt Template、Output Parser、LCEL，并通过 ChatOpenAI 接入 DeepSeek |
| `langgraph_practice.py` | 独立练习 LangGraph StateGraph、状态管理、节点调度、条件路由、Reducer、异常处理和 RetryPolicy，并集成 DataPilot Planner 与 Executor |
| `mcp_server.py` | 创建 MCP Server，注册 CSV 读取、平均值计算和缺失值统计工具，并通过 stdio 提供服务 |
| `mcp_client.py` | 创建 MCP Client，连接 MCP Server、发现工具并调用数据分析工具 |
| `mcp_adapter.py` | 将 MCP 工具转换为 Agent 可使用的 Function Calling Schema，并负责 MCP 工具调用路由和连接生命周期管理 |
| `mcp_error_test.py` | 独立验证 MCP 工具在未加载数据、文件不存在和列名不存在时的异常处理能力 |

## 安装与运行

### 1. 克隆项目

```bash
git clone https://github.com/6280hzz/DataPilot.git
cd DataPilot
```

### 2. 创建 Python 虚拟环境

Windows PowerShell：

```powershell
python -m venv .venv
```

激活虚拟环境：

```powershell
.venv\Scripts\Activate.ps1
```

### 3. 安装项目依赖

安装运行依赖：

```powershell
python -m pip install -r requirements.txt
```

安装开发和测试依赖：

```powershell
python -m pip install -r requirements-dev.txt
```

### 4. 配置环境变量

在项目根目录下，复制 `.env.example` 并创建 `.env` 文件。

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

打开 `.env`，填写自己的 DeepSeek API 配置：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_MODEL=deepseek-flash
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

配置说明：

| 环境变量 | 说明 |
|---|---|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥 |
| `DEEPSEEK_MODEL` | 使用的模型名称 |
| `DEEPSEEK_BASE_URL` | 模型 API 接口地址 |

项目通过 `src/config.py` 统一加载和校验配置，`src/llm.py` 使用这些配置初始化模型客户端。

注意事项：

- 请将 `your_deepseek_api_key` 替换为自己的真实 API Key。
- `.env` 仅保存在本地，不要上传到 GitHub。
- `.env.example` 仅用于展示配置格式，不要填写真实 API Key。
- 如果缺少必要配置或配置不合法，程序会在初始化模型客户端时抛出配置错误。

### 5. 准备数据

将需要分析的 CSV 文件放入 `data/` 目录。

项目提供的测试数据可用于验证数据读取、筛选、统计和可视化功能。

### 6. 启动 Agent

在项目根目录下运行：

```powershell
python -m src.agent
```

根据终端提示输入自然语言数据分析需求。

## Docker 部署

项目提供 Dockerfile，使用 Python 3.11-slim 构建容器运行环境，并通过 CPU-only PyTorch 降低不必要的 GPU 依赖。

### 1. 构建 Docker 镜像

确保 Docker Desktop 已启动，在项目根目录执行：

```powershell
docker build -t datapilot:latest .
```

### 2. 配置环境变量

Docker 运行时通过 `--env-file .env` 注入模型 API 配置。

请确保项目根目录存在有效的 `.env` 文件，不要将真实 API Key 写入 Dockerfile 或提交到 GitHub。

### 3. 运行容器

项目使用 Docker Volume 保存模型缓存和运行报告，避免容器重建后丢失相关数据。

```powershell
docker volume create datapilot-model-cache
docker volume create datapilot-reports
```

运行容器：

```powershell
docker run -it --rm `
  --env-file .env `
  -v datapilot-model-cache:/app/.cache `
  -v datapilot-reports:/app/reports `
  -v "${PWD}/data:/app/data" `
  datapilot:latest
```

### 4. Docker 部署说明

- **CPU-only 环境**：通过 `constraints.txt` 约束 PyTorch 使用 CPU 版本，不依赖 CUDA。
- **模型缓存**：模型文件保存在 `datapilot-model-cache` Volume 中，避免重复下载。
- **运行报告**：日志和评估报告保存在 `datapilot-reports` Volume 中。
- **数据目录**：通过目录挂载向容器提供 CSV 数据文件。
- **环境变量**：通过 `--env-file .env` 注入 API Key 和模型配置。
- **构建上下文**：`.dockerignore` 排除 `.env`、虚拟环境、缓存等不必要文件，避免敏感配置进入构建上下文。

查看 Docker Volume：

```powershell
docker volume ls
```

停止容器后，使用 `--rm` 启动的容器会自动删除，但 Docker Volume 中的数据仍然保留。

如需删除持久化数据，可在确认不再需要后执行：

```powershell
docker volume rm datapilot-model-cache datapilot-reports
```

**安全注意事项：**

- 不要将 `.env` 复制到 Docker 镜像中。
- 不要将真实 API Key 提交到 GitHub。
- `.dockerignore` 已排除 `.env` 等敏感配置文件。
- 删除 Docker Volume 会同时删除其中保存的模型缓存和运行报告。

## 自动化测试

项目使用 pytest 构建自动化测试体系，对任务规划、计划执行、工具调用、参数校验、重试机制、数据可视化、配置管理、RAG、MCP、评估和可观测性等功能进行测试。

### 1. 运行全部测试

```powershell
python -m pytest -v
```

最近一次全量测试结果：

```text
78 passed
```

该结果对应当前项目的 78 条自动化测试用例。

### 2. 查看测试收集情况

```powershell
python -m pytest --collect-only -q
```

### 3. 运行指定测试文件

例如：

```powershell
python -m pytest tests/test_agent_retry.py -v
```

MCP Adapter 和集成测试：

```powershell
python -m pytest tests/test_mcp_adapter.py tests/test_mcp_integration.py -v
```

### 4. 测试覆盖范围

| 测试文件 | 测试内容 |
|---|---|
| `test_config.py` | 配置读取与校验、缺失 API Key、占位符、空白 API Key、模型名称和 API 地址异常 |
| `test_validate_plan.py` | 任务计划结构校验、依赖关系校验、步骤结果引用、计划执行和异常情况 |
| `test_visualization.py` | 柱状图、折线图、散点图生成，以及缺失列处理 |
| `test_agent_retry.py` | Agent 参数校验、错误参数拦截和自动重试机制 |
| `test_document_loader.py` | 文档加载、章节识别、段落切分和长文本切分 |
| `test_rag.py` | 知识库加载、语义检索和 RAG Agent 集成测试 |
| `test_evaluation.py` | 评估数据集加载、工具选择准确率、参数准确率、任务成功状态和评估指标计算 |
| `test_observability.py` | Trace ID 生成、工具调用日志、执行耗时、异常记录、工具调用历史和 Token Usage |
| `test_mcp_adapter.py` | MCP 工具路由、连接失败降级、Client 生命周期与异常清理 |
| `test_mcp_integration.py` | MCP 与 Agent 双通道路由集成测试 |

## MCP 集成验证

DataPilot 将本地工具和 MCP 工具整合到 Agent 的统一工具调用流程中。

- 本地工具：通过本地工具注册机制提供 Function Calling Schema。
- MCP 工具：由 MCP Client 连接 MCP Server，发现远程工具，再由 MCP Adapter 转换为 Function Calling Schema。
- 工具路由：Agent 根据工具名称区分本地工具和 MCP 工具，并交给对应执行入口处理。
- 连接降级：MCP 连接失败时，保留本地工具调用能力。
- 生命周期管理：在调用结束后释放 MCP Client 相关资源，避免连接状态残留。

当前 Agent 合并本地工具与 MCP 工具 Schema，共提供 **12 个可调用的 Function Calling Schema**，其中包含 9 个本地工具和 3 个 MCP 工具。

MCP 集成验证覆盖工具发现、工具调用、路由、连接失败降级和断开连接后的状态清理。

## Agent 工作流程

DataPilot 主要包含 Function Calling 和 Planning + Execution 两种工作模式，同时支持将 MCP 工具接入 Agent 的工具调用流程。

### 1. Function Calling 模式

```text
用户输入自然语言需求
        ↓
Agent 接收用户消息
        ↓
RAG 检索相关知识并增强上下文（如适用）
        ↓
LLM 理解需求并选择工具
        ↓
Agent 解析工具名称和参数
        ↓
参数校验与工具参数组装
        ↓
根据工具名称选择本地或 MCP 执行入口
        ↓
执行 Python 数据分析工具
        ↓
将工具执行结果返回给 LLM
        ↓
LLM 生成最终分析结果
```

### 2. Planning + Execution 模式

```text
用户输入复杂分析需求
        ↓
Planner 生成 JSON 任务计划
        ↓
validate_plan() 校验计划
        ↓
Executor 按步骤执行任务
        ↓
工具返回执行结果
        ↓
保存步骤结果并处理依赖引用
        ↓
完成整个任务计划
```

## 工程化设计

项目在基础 Agent 功能之外，逐步引入工程化设计：

- **模块化架构**：将 Agent 主流程、任务规划、工具注册、会话状态、模型调用、配置管理和业务工具拆分为独立模块。
- **模块职责划分**：减少不同业务职责之间的耦合，提高代码可维护性。
- **工具注册机制**：集中管理本地工具函数及其调用 Schema，方便后续扩展新工具。
- **MCP 工具适配**：通过 MCP Adapter 将外部工具转换为统一的 Function Calling Schema。
- **配置集中管理**：使用环境变量管理模型配置，将 API Key 与业务代码分离。
- **密钥安全管理**：通过 `.env`、`.gitignore` 和 `.dockerignore` 避免将真实 API Key 提交到代码仓库或打包进镜像。
- **配置校验**：在模型客户端初始化前检查必要配置，尽早发现环境配置问题。
- **异常处理**：在工具执行环节捕获运行时异常，并向 Agent 返回失败状态。
- **参数验证**：在执行工具之前校验模型生成的参数，降低错误调用风险。
- **可观测性**：通过 Trace ID、结构化日志、执行耗时和 Token Usage 记录 Agent 运行情况。
- **自动化测试**：使用 pytest 验证核心功能、工具路由和集成流程，减少代码调整带来的回归问题。
- **容器化部署**：通过 Dockerfile、依赖约束和 Docker Volume 管理运行环境及持久化数据。
- **Git 版本管理**：通过 Git 和 GitHub 管理项目代码及开发过程。

## 当前项目限制

- 当前会话状态使用 Python 全局变量管理，仅在当前 Python 进程中有效。
- 尚未实现多用户会话隔离。
- 尚未实现对话历史和 DataFrame 状态的持久化存储。
- 当前工具集合主要面向 CSV 数据分析，后续可以继续扩展数据库、文件处理和更多数据分析能力。
- MCP Server 采用独立子进程通信，当前数据状态不跨请求持久化；需要在新的 MCP 请求中重新读取 CSV 文件。
- LangChain 和 LangGraph 目前作为独立实践模块，不属于主 Agent 默认运行流程。

## 后续迭代方向

- 引入多用户会话管理和持久化存储。
- 扩展更多数据分析工具。
- 增强 Agent 的异常恢复和任务执行可靠性。
- 增加更全面的工具测试和集成测试。
- 探索 FastAPI 接口和 Web 前端，实现可交互的数据分析 Agent 应用。
- 进一步完善 Agent 的任务规划、执行监控和结果反馈机制。

## 项目地址

GitHub：

https://github.com/6280hzz/DataPilot
