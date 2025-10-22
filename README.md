# RAG系统与RAGAS评估项目

一个完整的RAG（检索增强生成）系统，包含向量数据库、测试数据生成和RAGAS评估三个解耦的模块。

> **⚠️ 重要提示**: 如果遇到安装问题（编译错误），请查看 [INSTALL.md](INSTALL.md) 获取详细的安装指南。推荐使用Python 3.11或3.12。

## 项目结构

```
RAGAS/
├── LocalRAG/           # 向量数据库和查询接口
│   ├── data/          # 文档存储目录
│   ├── lancedb/       # 向量数据库（自动生成）
│   ├── rag_system.py  # 主程序
│   ├── requirements.txt
│   ├── .env
│   └── README.md
│
├── DataInit/          # 测试数据生成器
│   ├── data_generator.py
│   ├── requirements.txt
│   ├── .env
│   ├── data.json      # 生成的测试数据
│   └── README.md
│
├── RAGASTest/         # RAG评估系统
│   ├── evaluator.py
│   ├── requirements.txt
│   ├── .env
│   ├── data.json      # 测试数据（从DataInit复制）
│   ├── evaluation_results.json
│   └── README.md
│
└── README.md          # 本文件
```

## 三大模块

### 1. LocalRAG - 本地向量数据库

**功能**: 使用LanceDB构建向量数据库，提供文档检索接口

**特性**:
- 支持多种文档格式（PDF、TXT、DOCX、MD）
- 基于向量相似度的语义检索
- 独立运行，提供query接口

**快速开始**:
```bash
cd LocalRAG
pip install -r requirements.txt
# 配置.env文件
python rag_system.py
```

### 2. DataInit - 测试数据生成器

**功能**: 根据种子问题生成测试数据，用于RAGAS评估

**特性**:
- 使用LLM生成相似问题变体
- 集成LocalRAG获取上下文
- 自动生成RAG答案
- 输出RAGAS标准格式

**快速开始**:
```bash
cd DataInit
pip install -r requirements.txt
# 配置.env文件
python data_generator.py
```

### 3. RAGASTest - RAG评估系统

**功能**: 使用RAGAS框架对RAG系统进行多维度评估

**特性**:
- 6种评估指标（忠实度、相关性、召回率等）
- 详细的评估报告
- 支持CSV和JSON输出

**快速开始**:
```bash
cd RAGASTest
pip install -r requirements.txt
# 配置.env文件
python evaluator.py
```

## 完整工作流程

### 步骤1: 构建向量数据库

```bash
cd LocalRAG

# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置.env文件（填入你的API Key）
# OPENAI_API_KEY=your_key_here

# 3. 将文档放入data文件夹
# LocalRAG/data/your_documents.pdf

# 4. 构建索引
python rag_system.py
```

### 步骤2: 生成测试数据

```bash
cd ../DataInit

# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置.env文件

# 3. 运行生成器
python data_generator.py

# 4. 查看生成的data.json
```

### 步骤3: 执行评估

```bash
cd ../RAGASTest

# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置.env文件

# 3. 复制测试数据（如果需要）
# copy ..\DataInit\data.json data.json

# 4. 执行评估
python evaluator.py

# 5. 查看评估结果
# evaluation_results.json - 总体评分
# evaluation_results_detailed.csv - 详细评分
```

## 模块解耦说明

三个模块完全解耦，可以独立运行：

### LocalRAG 独立性
- ✅ 可以单独作为向量数据库使用
- ✅ 提供query接口供其他系统调用
- ✅ 不依赖其他模块

### DataInit 独立性
- ✅ 可以集成LocalRAG（推荐）
- ✅ 也可以独立运行（手动提供contexts）
- ✅ 输出标准JSON格式，不依赖RAGASTest

### RAGASTest 独立性
- ✅ 只需要data.json文件
- ✅ 不需要LocalRAG或DataInit运行
- ✅ 可以评估任何符合格式的测试数据

## 配置说明

每个模块都有独立的`.env`文件：

```env
# LLM Provider配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
LLM_MODEL=gpt-4o-mini
```

支持的LLM Provider：
- OpenAI
- Azure OpenAI
- 其他兼容OpenAI API的服务

## 数据格式

### LocalRAG 输出格式
```python
{
    "text": "文档内容",
    "source": "文件路径",
    "filename": "文件名",
    "chunk_id": 0,
    "score": 0.85
}
```

### DataInit 输出格式（data.json）
```json
[
  {
    "question": "问题",
    "contexts": ["上下文1", "上下文2"],
    "answer": "RAG答案",
    "ground_truth": "标准答案"
  }
]
```

### RAGASTest 输出格式
```json
{
  "faithfulness": 0.85,
  "answer_relevancy": 0.90,
  "context_recall": 0.88,
  "context_precision": 0.82,
  "answer_similarity": 0.87,
  "answer_correctness": 0.86,
  "overall_score": 0.86
}
```

## 技术栈

- **向量数据库**: LanceDB
- **Embeddings**: OpenAI text-embedding-3-small
- **LLM**: OpenAI GPT-4o-mini（可配置）
- **评估框架**: RAGAS
- **语言**: Python 3.8+

## 常见问题

### Q1: 如何更换LLM Provider？
修改各模块的`.env`文件，配置相应的API Key和Base URL。

### Q2: 如何添加更多文档？
将文档放入`LocalRAG/data/`文件夹，重新运行`build_index()`。

### Q3: 如何自定义评估指标？
编辑`RAGASTest/evaluator.py`，在`self.metrics`中添加或删除指标。

### Q4: 数据生成太慢怎么办？
- 减少`num_variations_per_seed`参数
- 使用更快的LLM模型
- 减少种子数据量

### Q5: 评估结果如何解读？
- 0.8-1.0: 优秀
- 0.6-0.8: 良好
- 0.4-0.6: 一般
- 0.0-0.4: 需要改进

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请提交Issue。
