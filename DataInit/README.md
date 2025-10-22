# DataInit - RAGAS测试数据生成器

根据种子问题和标准答案，使用LLM生成相似问题，并通过LocalRAG获取上下文，最终生成RAGAS可用的测试数据。

## 功能特性

- 🌱 基于种子问题生成多个相似问题变体
- 🔗 集成LocalRAG获取相关上下文
- 📝 自动生成RAG答案
- 💾 输出RAGAS标准格式的JSON数据
- 🔌 支持独立运行（手动提供contexts）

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
LLM_MODEL=gpt-4o-mini
LOCAL_RAG_PATH=../LocalRAG
```

## 使用方法

### 推荐方式：使用 my_custom_data.py

编辑 `my_custom_data.py` 文件，修改种子数据：

```python
seed_data = [
    {
        "question": "你的问题",
        "ground_truth": "标准答案"
    }
]
```

然后运行：

```bash
python my_custom_data.py
```

### 在代码中使用

```python
from data_generator import DataGenerator

# 集成LocalRAG
generator = DataGenerator(rag_system=rag)
ragas_data = generator.generate_test_data(seed_data=seeds)

# 或独立运行（手动提供contexts）
generator = DataGenerator()
ragas_data = generator.generate_from_manual_contexts(seed_data_with_contexts)
```

## 输出格式

生成的 `data.json` 文件格式符合RAGAS标准：

```json
[
  {
    "question": "什么是机器学习？",
    "contexts": [
      "相关上下文1",
      "相关上下文2",
      "相关上下文3"
    ],
    "answer": "基于上下文生成的答案",
    "ground_truth": "标准答案"
  }
]
```

## API接口

### DataGenerator类

#### `__init__(rag_system=None)`
- `rag_system`: LocalRAG系统实例（可选）

#### `generate_similar_questions(seed_question, num_variations=5)`
根据种子问题生成相似问题变体

#### `get_rag_response(question)`
通过RAG系统获取问题的回答和上下文

#### `generate_test_data(seed_data, num_variations_per_seed=3, output_file="data.json")`
生成RAGAS测试数据（需要RAG系统）

**参数:**
- `seed_data`: 种子数据列表，格式: `[{"question": "...", "ground_truth": "..."}]`
- `num_variations_per_seed`: 每个种子生成的变体数量
- `output_file`: 输出文件路径

#### `generate_from_manual_contexts(seed_data_with_contexts, num_variations_per_seed=3, output_file="data.json")`
从手动提供的contexts生成测试数据（独立运行）

**参数:**
- `seed_data_with_contexts`: 包含question, ground_truth, contexts的种子数据
- `num_variations_per_seed`: 每个种子生成的变体数量
- `output_file`: 输出文件路径

## 工作流程

1. **问题生成**: 使用LLM根据种子问题生成多个相似问题
2. **上下文获取**: 通过LocalRAG查询获取相关文档片段
3. **答案生成**: 使用LLM基于上下文生成答案
4. **数据保存**: 将所有数据保存为RAGAS标准格式

## 目录结构

```
DataInit/
├── data_generator.py   # 核心库文件
├── my_custom_data.py   # 用户自定义数据（修改这个）
├── requirements.txt    # 依赖包
├── .env               # 环境变量配置
├── data.json          # 生成的测试数据（运行后生成）
└── README.md          # 说明文档
```

## 注意事项

- 可以独立运行，也可以集成LocalRAG
- 独立运行时需要手动提供contexts
- 生成的数据量 = 种子数量 × (1 + 变体数量)
- 建议先在LocalRAG中构建好向量索引
