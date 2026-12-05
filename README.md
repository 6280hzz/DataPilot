# DataPilot

**DataPilot — 基于大语言模型的智能数据分析 Agent**

DataPilot 是一个基于 Python、Pandas 和大语言模型构建的智能数据分析 Agent。用户可以通过自然语言提出数据分析需求，Agent 根据任务自动选择并调用相应的数据分析工具，完成 CSV 数据读取、数据结构分析、缺失值统计、数值计算和条件筛选等任务，并生成自然语言分析结果。

## 核心功能

- **CSV 数据读取**：支持读取不同 CSV 文件。
- **数据结构分析**：自动获取数据行数、列数和字段类型。
- **缺失值分析**：统计各列缺失值数量。
- **数值统计**：分析数值列的基本统计指标。
- **通用条件筛选**：支持等于（`==`）、大于（`>`）、小于（`<`）、大于等于（`>=`）和小于等于（`<=`）五种比较运算符，兼容数值比较和字符串精确匹配。
- **工具参数校验**：根据用户原始需求校验模型生成的筛选运算符，拦截不符合要求的参数。
- **错误反馈与自动重试**：将参数校验错误反馈给模型，允许模型重新生成工具参数，最多重试两次。
- **多工具协作**：支持 Agent 根据复杂分析任务连续调用多个工具，并正确管理工具调用与响应消息。
- **指定列计算**：根据自然语言要求计算指定数值列的平均值。
- **智能工具调用**：通过大语言模型 Function Calling 选择并执行 Python 工具。
- **通用工具参数组装**：根据工具参数配置自动组装执行参数，减少重复的工具调用代码。
- **Agent Loop**：支持模型与工具之间的多轮交互，完成分析任务。
- **连续对话记忆**：保存当前会话的对话历史，使 Agent 能够理解用户的后续追问。
- **数据状态保存**：在当前 Python 进程中保存已加载的 DataFrame，避免连续对话时重复读取 CSV。
- **会话重置**：支持清空当前对话历史和已加载的数据，开启新的分析会话。
- **工具参数校验**：根据用户需求校验模型生成的工具参数，拦截不符合任务要求的参数。
- **错误反馈机制**：将工具执行或参数校验错误反馈给大语言模型，支持重新生成工具调用参数。
- **自动重试机制**：支持工具参数校验失败后的自动重试，并设置最大重试次数，避免无限循环。

## 技术栈

- Python
- Pandas
- NumPy
- OpenAI Python SDK
- DeepSeek API
- Function Calling
- Agent Loop
- Conversation Memory
- Git / GitHub

## 项目结构

```text
DataPilot/
├── data/                   # CSV 测试数据
├── reports/                # 分析报告存放目录
├── src/
│   ├── __init__.py
│   ├── agent.py             # Agent 核心逻辑、工具调用与会话记忆
│   ├── llm.py               # DeepSeek 大模型接口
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

复制 `.env.example`，创建 `.env` 文件，并配置 DeepSeek API Key：

```env
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
```

请勿将 `.env` 文件或真实 API Key 上传到 GitHub。

### 5. 运行 Agent

在项目根目录执行：

```bash
python -c "from src.agent import run_agent; print(run_agent('请读取 data/students.csv，分析学生数据表结构，并统计所有数值列的基本情况。'))"
```

## 连续对话示例

DataPilot 支持在同一个 Python 进程中进行连续对话。

例如：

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
- Function Calling 工具注册与调用
- DeepSeek API 接入
- Agent Loop 多轮工具调用
- 通用 CSV 数据分析能力
- 通用工具参数组装与执行
- 五种比较运算符的数据筛选
- Conversation Memory 基础实现
- 会话重置功能
- 工具参数校验与错误拦截
- 工具执行错误反馈机制
- Agent 自动重试与最大重试次数控制

后续将继续完善数据可视化、自动分析报告、持久化 Memory、RAG、MCP、Evaluation 和 Streamlit Web 应用等功能。

## 项目说明

本项目是一个持续迭代开发中的 AI Agent 实践项目，主要用于学习和实践大语言模型 Function Calling、Agent Loop、数据分析工具集成及上下文管理等技术。