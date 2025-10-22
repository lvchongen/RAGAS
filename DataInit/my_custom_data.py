"""
自定义测试数据生成脚本
在这里修改您的种子数据
"""
import sys
sys.path.insert(0, "../LocalRAG")

from rag_system import LocalRAG
from data_generator import DataGenerator

# 初始化RAG系统
rag = LocalRAG(
    db_path="../LocalRAG/lancedb",
    data_path="../LocalRAG/data"
)

# 初始化数据生成器
generator = DataGenerator(rag_system=rag)

# ========================================
# 🔧 在这里修改您的种子数据
# ========================================
seed_data = [
    {
        "question": "什么是机器学习？",
        "ground_truth": "机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习和改进。机器学习算法通过分析数据来识别模式，并使用这些模式来做出预测或决策。"
    },
    {
        "question": "深度学习和机器学习有什么区别？",
        "ground_truth": "深度学习是机器学习的一个子集，它使用多层人工神经网络来模拟人脑的学习过程。深度学习可以自动学习数据的层次化特征表示，而传统机器学习通常需要人工特征工程。"
    },
    {
        "question": "自然语言处理的主要应用有哪些？",
        "ground_truth": "自然语言处理的主要应用包括机器翻译、情感分析、文本摘要、问答系统、聊天机器人、语音识别、文本分类等。这些技术被广泛应用于搜索引擎、智能助手、客户服务等领域。"
    },
    {
        "question": "什么是神经网络？",
        "ground_truth": "神经网络是一种受生物神经系统启发的计算模型，由相互连接的节点（神经元）组成。它通过调整节点之间的连接权重来学习数据中的模式，是深度学习的基础。"
    },
    {
        "question": "监督学习和无监督学习的区别是什么？",
        "ground_truth": "监督学习使用带标签的训练数据，算法学习输入和输出之间的映射关系。无监督学习使用无标签数据，算法自行发现数据中的模式和结构，如聚类和降维。"
    }
]

# ========================================
# 🔧 调整生成参数
# ========================================
num_variations = 3      # 每个种子生成几个变体
output_filename = "data.json"  # 输出文件名

# 生成测试数据
print("=" * 60)
print("开始生成测试数据")
print("=" * 60)
print(f"种子数量: {len(seed_data)}")
print(f"每个种子变体数: {num_variations}")
print(f"预计生成: {len(seed_data) * (1 + num_variations)} 条数据")
print("=" * 60)

ragas_data = generator.generate_test_data(
    seed_data=seed_data,
    num_variations_per_seed=num_variations,
    output_file=output_filename
)

print(f"\n✓ 完成！实际生成了 {len(ragas_data)} 条测试数据")
print(f"✓ 保存至: {output_filename}")
