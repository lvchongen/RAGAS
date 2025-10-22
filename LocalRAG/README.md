# LocalRAG - 本地向量数据库RAG系统

使用LanceDB实现的本地向量数据库，提供文档索引和查询接口。

## 功能特性

- 📚 支持多种文档格式（PDF、TXT、DOCX、MD）
- 🔍 基于向量相似度的语义检索
- 💾 使用LanceDB作为向量数据库
- 🔌 提供简单的查询接口

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置

1. 复制 `.env.example` 为 `.env`
2. 配置您的LLM Provider信息：

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4o-mini
```

## 使用方法

### 1. 准备文档

将您的文档放入 `data` 文件夹中：

```
LocalRAG/
├── data/
│   ├── document1.pdf
│   ├── document2.txt
│   └── document3.md
```

### 2. 构建索引并查询

```python
from rag_system import LocalRAG

# 创建RAG实例
rag = LocalRAG(db_path="./lancedb", data_path="./data")

# 构建向量索引
rag.build_index()

# 查询
results = rag.query("你的问题", top_k=3)

# 获取上下文文本
context = rag.get_context("你的问题", top_k=3)
```

## API接口

### LocalRAG类

#### `__init__(db_path, data_path)`
- `db_path`: LanceDB数据库路径
- `data_path`: 文档数据路径

#### `build_index()`
构建向量索引，将data文件夹中的所有文档转换为向量并存储

#### `query(question, top_k=3)`
查询接口，返回最相关的top_k个文档片段

**返回格式:**
```python
[
    {
        "text": "文档内容",
        "source": "文件路径",
        "filename": "文件名",
        "chunk_id": 0,
        "score": 0.85
    }
]
```

#### `get_context(question, top_k=3)`
获取拼接后的上下文文本，用于RAG生成

## 目录结构

```
LocalRAG/
├── data/              # 存储文档的文件夹
├── lancedb/           # LanceDB数据库文件（自动生成）
├── rag_system.py      # 主程序
├── requirements.txt   # 依赖包
├── .env              # 环境变量配置
└── README.md         # 说明文档
```

## 注意事项

- 首次使用需要先运行 `build_index()` 构建索引
- 支持的文档格式：PDF、TXT、DOCX、MD
- 文档会被自动分割成chunks（默认1000字符，重叠200字符）
- 可以独立运行，不依赖其他模块
