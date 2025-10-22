# RAGASTest - RAG系统评估器

使用RAGAS框架对RAG系统进行全面评估，支持多种评估指标。

## 功能特性

- 📊 多维度评估指标
  - Faithfulness（忠实度）
  - Answer Relevancy（答案相关性）
  - Context Recall（上下文召回率）
  - Context Precision（上下文精确度）
  - Answer Similarity（答案相似度）
  - Answer Correctness（答案正确性）
- 📈 详细的评估报告
- 💾 支持CSV和JSON格式输出
- 🔍 单条数据详细分析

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
EMBEDDING_MODEL=text-embedding-3-small
```

## 使用方法

### 1. 准备测试数据

从DataInit复制测试数据：

```bash
copy ..\DataInit\data.json data.json
```

或使用项目根目录的 `copy_data.bat` 脚本。

### 2. 运行评估

```bash
python evaluator.py
```

### 3. 在代码中使用

```python
from evaluator import RAGEvaluator

# 创建评估器
evaluator = RAGEvaluator()

# 执行评估
scores = evaluator.evaluate(
    data_file="data.json",
    output_file="evaluation_results.json"
)

# 查看结果
print(scores)
```

### 详细评估（可选）

```python
# 执行详细评估（包含每条数据的评分）
df = evaluator.evaluate_with_details(
    data_file="data.json",
    output_file="evaluation_results_detailed.csv"
)
```

## 评估指标说明

### 1. Faithfulness（忠实度）
- **含义**: 答案是否基于提供的上下文
- **范围**: 0-1，越高越好
- **说明**: 评估答案中的陈述是否能从上下文中推断出来

### 2. Answer Relevancy（答案相关性）
- **含义**: 答案是否直接回答了问题
- **范围**: 0-1，越高越好
- **说明**: 评估答案与问题的相关程度

### 3. Context Recall（上下文召回率）
- **含义**: 上下文是否包含ground truth中的信息
- **范围**: 0-1，越高越好
- **说明**: 评估检索到的上下文的完整性

### 4. Context Precision（上下文精确度）
- **含义**: 检索到的上下文的相关性
- **范围**: 0-1，越高越好
- **说明**: 评估上下文中相关信息的比例

### 5. Answer Similarity（答案相似度）
- **含义**: 答案与ground truth的语义相似度
- **范围**: 0-1，越高越好
- **说明**: 使用embedding计算相似度

### 6. Answer Correctness（答案正确性）
- **含义**: 答案的综合正确性评分
- **范围**: 0-1，越高越好
- **说明**: 结合语义相似度和事实正确性

## 输出文件

### evaluation_results.json
基本评估结果，包含各指标的平均分：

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

### evaluation_results_detailed.csv
详细评估结果，包含每条测试数据的评分，可用于：
- 分析具体问题的表现
- 识别系统的弱点
- 进行针对性优化

## API接口

### RAGEvaluator类

#### `__init__()`
初始化评估器，配置LLM和Embeddings

#### `load_test_data(data_file)`
加载测试数据

#### `evaluate(data_file, output_file)`
执行基本评估，返回各指标的平均分

#### `evaluate_with_details(data_file, output_file)`
执行详细评估，返回包含每条数据评分的DataFrame

#### `compare_results(result_files, output_file)`
比较多个评估结果

## 使用建议

1. **数据准备**: 确保测试数据质量，ground_truth应该准确
2. **样本数量**: 建议至少50条测试数据以获得可靠的评估结果
3. **指标解读**: 综合考虑所有指标，不要只关注单一指标
4. **迭代优化**: 根据评估结果针对性地优化RAG系统

## 目录结构

```
RAGASTest/
├── evaluator.py              # 主程序
├── requirements.txt          # 依赖包
├── .env                     # 环境变量配置
├── data.json                # 测试数据（从DataInit复制）
├── evaluation_results.json  # 评估结果（运行后生成）
├── evaluation_results_detailed.csv  # 详细结果（运行后生成）
└── README.md                # 说明文档
```

## 注意事项

- 评估需要调用LLM API，会产生一定费用
- 评估时间取决于测试数据量和API响应速度
- 确保.env中的API配置正确
- 可以独立运行，只需要data.json文件
