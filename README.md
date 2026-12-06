# DataPilot

**DataPilot — 基于大语言模型的智能数据分析 Agent**

DataPilot 是一个基于 Python、Pandas 和大语言模型构建的智能数据分析 Agent。用户可以通过自然语言提出数据分析需求，Agent 自动理解任务、规划执行步骤，并调用相应的数据分析工具，完成 CSV 数据读取、数据结构分析、缺失值统计、数值计算和条件筛选等任务，最终返回分析结果。

项目围绕大语言模型 Function Calling、Agent Loop、Planning、工具执行、上下文管理等核心技术展开，旨在探索如何构建具备任务理解、任务规划和工具调用能力的智能数据分析 Agent。

## 核心功能

### 1. 数据分析能力

- **CSV 数据读取**：支持读取不同 CSV 文件。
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

### 5. 数据可视化

- **柱状图（Bar Chart）**：根据指定列生成柱状图，直观展示不同类别的数据差异。
- **折线图（Line Chart）**：根据指定列生成折线图，展示数据变化趋势。
- **散点图（Scatter Chart）**：根据指定列生成散点图，观察两个数值变量之间的分布关系。
- **图片自动保存**：支持将生成的图表保存为 PNG 文件，默认存放在 `reports/` 目录。
- **Planning 集成**：支持 Agent 根据任务计划自动调用绘图工具，实现数据读取与图表生成的连续执行。


### 6. 对话记忆与数据状态管理

- **连续对话记忆**：保存当前会话的对话历史，使 Agent 能够理解用户的后续追问。
- **数据状态保存**：在当前 Python 进程中保存已加载的 DataFrame，避免连续对话时重复读取 CSV。
- **会话重置**：支持清空当前对话历史和已加载的数据，开启新的分析会话。

## 技术栈

| 技术 | 用途 |
|---|---|
| Python | 核心开发语言 |
| Pandas | CSV 数据处理与分析 |
| Matplotlib | 数据可视化与图表生成 |
| NumPy | 数值计算支持 |
| OpenAI Python SDK | 大语言模型接口调用 |
| DeepSeek API | 提供大语言模型能力 |
| Function Calling | 模型与 Python 工具交互 |
| Agent Loop | 多轮模型与工具交互 |
| Planning | 自然语言任务规划 |
| JSON | 任务计划结构化表示 |
| Conversation Memory | 对话历史管理 |
| Git / GitHub | 版本控制与项目管理 |

## 项目结构

```text
DataPilot/
├── data/                   # CSV 测试数据
├── reports/                # 分析报告存放目录
├── src/
│   ├── __init__.py
│   ├── agent.py            # Agent 核心逻辑、任务规划与执行
│   ├── llm.py              # DeepSeek 大模型接口
│   └── tools.py             # Pandas 数据分析工具
├── tests/                   # 测试代码
├── .env.example             # 环境变量配置示例
├── .gitignore               # Git 忽略配置
├── requirements.txt         # 项目依赖
└── README.md                # 项目说明文档
```

## 安装与运行

### 1. 克隆项目

```bash
git clone https://github.com/6280hzz/DataPilot.git
cd DataPilot
```

### 2. 创建 Python 虚拟环境

```bash
python -m venv .venv
```

Windows PowerShell 激活环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. 安装项目依赖

```bash
pip install -r requirements.txt
```

### 4. 配置 API Key

复制 `.env.example`，在项目根目录创建 `.env` 文件，并配置 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
```

请勿将 `.env` 文件或真实 API Key 上传到 GitHub。

### 5. 运行传统 Agent 模式

在项目根目录执行：

```powershell
python -c "from src.agent import run_agent; print(run_agent('请读取 data/students.csv，分析学生数据表结构，并统计所有数值列的基本情况。'))"
```

### 6. 运行 Planning + Execution 模式

通过 `run_planned_agent()` 启动任务规划与执行模式：

```powershell
python -c "from src.agent import run_planned_agent; print(run_planned_agent('请读取 data/students.csv，计算 score 列的平均值，然后筛选出 score 高于平均分的学生。'))"
```


## 自动化测试

项目使用 pytest 编写自动化测试，覆盖任务计划校验、计划执行和 Agent 工作流程。

### 安装开发依赖

```bash
pip install -r requirements-dev.txt
```

### 运行全部测试

在项目根目录执行：

```bash
python -m pytest -v
```

### 测试覆盖范围

- **Plan Validation**：测试任务计划结构、步骤编号、工具名称、依赖关系和参数引用是否合法。
- **Description Validation**：测试步骤描述缺失、类型错误和空白等异常情况。
- **Plan Execution**：测试工具执行顺序、步骤结果引用、参数校验和执行失败处理。
- **Agent Integration**：通过模拟任务规划和工具执行，测试 Planning + Execution 完整流程。
- **Data Visualization**：测试柱状图、折线图和散点图的生成，以及指定列不存在时的异常处理。

当前自动化测试共包含 30 项测试，使用 pytest 和 monkeypatch 模拟部分模型规划及工具执行行为，并通过临时目录验证图表文件生成，不依赖真实 DeepSeek API 调用。


## Planning + Execution 工作流程

DataPilot 支持将复杂的数据分析需求拆分为多个步骤，先生成任务计划，再按照计划执行。

整体流程：

```text
用户自然语言需求
        |
        v
    Planning
    生成 JSON 任务计划
        |
        v
  Plan Validation
    校验计划合法性
        |
        v
   Plan Execution
    按顺序执行工具
        |
        v
    保存步骤结果
        |
        v
    返回最终结果
```

### 实际任务示例

用户提出需求：

> 请读取 data/students.csv，计算 score 列的平均值，然后筛选出 score 高于平均分的学生。

Agent 自动生成类似以下的执行计划：

| 步骤 | 工具 | 执行内容 |
|---|---|---|
| Step 1 | `load_csv` | 读取学生 CSV 数据 |
| Step 2 | `get_average` | 计算 score 列平均值 |
| Step 3 | `filter_data` | 筛选 score 高于平均值的学生 |

其中，后续步骤可以通过 `from_step` 引用前面步骤的执行结果，实现多个工具之间的数据传递。

### 调用示例

```python
from src.agent import run_planned_agent

result = run_planned_agent(
    "请读取 data/students.csv，计算 score 列的平均值，"
    "然后筛选出 score 高于平均分的学生。"
)

print(result)
```

`run_planned_agent()` 与原有的 `run_agent()` 并存，可以根据任务需求选择不同的 Agent 执行模式。

## 连续对话示例

DataPilot 支持在同一个 Python 进程中进行连续对话。

```python
from src.agent import run_agent

# 第一轮：读取数据并计算平均分
print(run_agent("请读取 data/students.csv，计算 score 列的平均值。"))

# 第二轮：基于之前的数据继续提问
print(run_agent("那么最高分是多少？"))
```

Agent 可以利用之前保存的对话历史和 DataFrame 状态理解第二轮问题，不需要重新读取 CSV。

### 重置会话

```python
from src.agent import reset_conversation

reset_conversation()
```

调用后会清空当前会话的对话历史和已加载的数据。

**注意：** 当前 Conversation Memory 基于 Python 全局变量实现，仅在当前 Python 进程运行期间有效。程序重启后，对话历史和数据状态不会保留。目前的实现适用于单会话原型，尚未实现多用户会话隔离和持久化存储。

## 项目开发进度

项目采用分阶段迭代开发，目前已实现：

- CSV 数据读取与基础分析工具
- Pandas 数据分析工具集成
- DeepSeek API 接入
- Function Calling 工具注册与调用
- Agent Loop 多轮工具调用
- 通用工具参数组装与执行
- 五种比较运算符的数据筛选
- Conversation Memory 基础实现
- DataFrame 状态保存与会话重置
- 工具参数校验与错误拦截
- 工具执行错误反馈机制
- Agent 自动重试与最大重试次数控制
- Planning 任务规划与 JSON 计划生成
- Plan Validation 任务计划合法性校验
- Plan Execution 按步骤执行工具
- `from_step` 步骤结果引用与多工具数据传递
- 执行顺序、步骤依赖和工具名称校验
- Matplotlib 数据可视化工具集成
- 柱状图、折线图和散点图生成
- 图表 PNG 文件自动保存
- Planning + Execution 绘图工具调用
- 可视化工具 pytest 自动化测试
- 全部 30 项自动化测试通过

## 后续开发计划

后续将继续探索和完善以下功能：

- **自动分析报告**：根据分析结果生成结构化报告。
- **持久化 Memory**：支持跨进程保存对话历史和任务状态。
- **RAG**：引入检索增强生成，扩展数据知识检索能力。
- **MCP**：探索通过 Model Context Protocol 接入外部工具。
- **Evaluation**：建立 Agent 任务执行效果评估机制。
- **Streamlit Web 应用**：构建可交互的数据分析 Web 界面。

## 项目说明

本项目是一个持续迭代开发中的 AI Agent 实践项目，主要用于学习和实践大语言模型 Function Calling、Agent Loop、Planning、工具集成、任务执行及上下文管理等技术。

项目目前处于原型开发阶段，重点关注 Agent 的任务规划、工具调用和执行流程，后续将持续完善系统的稳定性、可扩展性与实际应用能力。