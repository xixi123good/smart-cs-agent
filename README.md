# SmartCS-Agent

企业级智能客服 Agent 系统 —— 基于 LangGraph + DeepSeek + FastAPI

## 快速启动

```bash
# 1. 克隆项目
git clone <repo-url> && cd smart-cs-agent

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 DeepSeek API Key 等配置

# 5. 启动基础设施 (PostgreSQL + Redis + Langfuse)
docker-compose up -d

# 6. 执行数据库迁移
alembic upgrade head

# 7. 启动应用
uvicorn app.main:app --reload --port 8000
```

## 项目结构

```
app/
├── main.py              # FastAPI 入口
├── core/                # 配置、安全、日志、异常
├── models/              # SQLAlchemy 数据模型
├── schemas/             # Pydantic 请求/响应模型
├── api/                 # API 路由
├── agent/               # Agent 核心 (LangGraph)
│   ├── tools/           # 业务工具
│   ├── context/         # 上下文管理
│   └── memory/          # 长期记忆
├── rag/                 # RAG 检索管线
├── observability/       # 可观测性 (Langfuse)
└── services/            # 业务逻辑层
```

## 技术栈

FastAPI | LangGraph | DeepSeek | PostgreSQL + pgvector | Redis | Langfuse | Docker
