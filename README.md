# DataPilot

**DataPilot — 基于大语言模型的智能数据分析 Agent**

DataPilot 是一个基于 Python、Pandas 和大语言模型构建的智能数据分析 Agent。用户可以通过自然语言提出数据分析需求，Agent 根据任务自动选择并调用相应的数据分析工具，完成 CSV 数据读取、数据结构分析、缺失值统计、数值计算等任务，并生成自然语言分析结果。

## 核心功能

- **CSV 数据读取**：支持读取不同 CSV 文件。
- **数据结构分析**：自动获取数据行数、列数和字段类型。
- **缺失值分析**：统计各列缺失值数量。
- **数值统计**：分析数值列的基本统计指标。
- **数据筛选**：根据指定字段和值筛选数据。
- **指定列计算**：根据自然语言要求计算指定数值列的平均值。
- **智能工具调用**：通过大语言模型 Function Calling 选择并执行 Python 工具。
- **Agent Loop**：支持模型与工具之间的多轮交互，完成分析任务。

## 技术栈

- Python
- Pandas
- NumPy
- OpenAI Python SDK
- DeepSeek API
- Function Calling
- Git / GitHub

## 项目结构

```text
DataPilot/
├── data/               # CSV 测试数据
├── reports/            # 分析报告存放目录
├── src/
│   ├── __init__.py
│   ├── agent.py        # Agent 核心逻辑与工具调用循环
│   ├── llm.py          # DeepSeek 大模型接口
│   └── tools.py        # Pandas 数据分析工具
├── tests/              # 测试代码
├── .env.example        # 环境变量配置示例
├── .gitignore          # Git 忽略配置
├── requirements.txt    # 项目依赖
└── README.md           # 项目说明文档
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

复制 `.env.example`，创建 `.env` 文件：

```env
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
```

请勿将 `.env` 文件或真实 API Key 上传到 GitHub。

### 5. 运行 Agent

在项目根目录执行：

```bash
python -c "from src.agent import run_agent; print(run_agent('请读取 data/students.csv，分析学生数据表结构，并统计所有数值列的基本情况。'))"
```