"""
RAGASTest - RAG系统评估器
使用RAGAS框架对RAG系统进行全面评估
"""
import os
import json
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd
from datasets import Dataset

# 设置环境变量，忽略git警告
os.environ['GIT_PYTHON_REFRESH'] = 'quiet'

from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_recall,
    context_precision,
    answer_similarity,
    answer_correctness
)
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class RAGEvaluator:
    """RAG系统评估器"""
    
    def __init__(self):
        """初始化评估器"""
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_api_base=os.getenv("OPENAI_API_BASE"),
            temperature=0
        )
        
        # 初始化Embeddings
        self.embeddings = OpenAIEmbeddings(
            model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_api_base=os.getenv("OPENAI_API_BASE")
        )
        
        # 定义评估指标
        self.metrics = [
            faithfulness,           # 忠实度：答案是否基于上下文
            answer_relevancy,       # 答案相关性：答案是否回答了问题
            context_recall,         # 上下文召回率：上下文是否包含ground truth
            context_precision,      # 上下文精确度：上下文的相关性
            answer_similarity,      # 答案相似度：答案与ground truth的相似度
            answer_correctness      # 答案正确性：综合评分
        ]
    
    def load_test_data(self, data_file: str) -> Dataset:
        """
        加载测试数据
        
        Args:
            data_file: 测试数据文件路径（JSON格式）
            
        Returns:
            HuggingFace Dataset对象
        """
        # 读取JSON文件
        with open(data_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # 转换为DataFrame
        df = pd.DataFrame(data)
        
        # 确保所有必需的列都存在
        required_columns = ["question", "contexts", "answer", "ground_truth"]
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"缺少必需的列: {col}")
        
        # 转换为Dataset
        dataset = Dataset.from_pandas(df)
        
        print(f"✓ 加载了 {len(dataset)} 条测试数据")
        return dataset
    
    def evaluate(
        self, 
        data_file: str = "data.json",
        output_file: str = "evaluation_results.json"
    ) -> Dict[str, Any]:
        """
        执行评估
        
        Args:
            data_file: 测试数据文件路径
            output_file: 评估结果输出文件路径
            
        Returns:
            评估结果字典
        """
        print("=" * 60)
        print("开始RAGAS评估")
        print("=" * 60)
        
        # 加载测试数据
        dataset = self.load_test_data(data_file)
        
        # 执行评估
        print("\n正在评估...")
        print("评估指标:")
        for metric in self.metrics:
            print(f"  - {metric.name}")
        
        try:
            result = evaluate(
                dataset=dataset,
                metrics=self.metrics,
                llm=self.llm,
                embeddings=self.embeddings
            )
            
            # 提取评估结果
            scores = {}
            for metric in self.metrics:
                value = result[metric.name]
                # 处理可能的列表或其他类型
                if isinstance(value, (list, tuple)):
                    # 如果是列表，取平均值
                    scores[metric.name] = float(sum(value) / len(value)) if value else 0.0
                else:
                    scores[metric.name] = float(value)
            
            # 添加总体评分
            scores["overall_score"] = sum(scores.values()) / len(scores)
            
            # 保存结果
            output_path = Path(output_file)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(scores, f, ensure_ascii=False, indent=2)
            
            # 打印结果
            print("\n" + "=" * 60)
            print("评估结果")
            print("=" * 60)
            
            for metric_name, score in scores.items():
                print(f"{metric_name:25s}: {score:.4f}")
            
            print(f"\n✓ 评估完成！结果已保存至: {output_path.absolute()}")
            
            return scores
            
        except Exception as e:
            print(f"\n✗ 评估失败: {e}")
            raise
    
    def evaluate_with_details(
        self,
        data_file: str = "data.json",
        output_file: str = "evaluation_results_detailed.csv"
    ) -> pd.DataFrame:
        """
        执行详细评估（包含每条数据的评分）
        
        Args:
            data_file: 测试数据文件路径
            output_file: 详细评估结果输出文件路径
            
        Returns:
            包含详细评分的DataFrame
        """
        print("=" * 60)
        print("开始详细评估")
        print("=" * 60)
        
        # 加载测试数据
        dataset = self.load_test_data(data_file)
        
        # 执行评估
        print("\n正在评估...")
        
        try:
            result = evaluate(
                dataset=dataset,
                metrics=self.metrics,
                llm=self.llm,
                embeddings=self.embeddings
            )
            
            # 转换为DataFrame
            df = result.to_pandas()
            
            # 保存详细结果
            output_path = Path(output_file)
            df.to_csv(output_path, index=False, encoding="utf-8-sig")
            
            print(f"\n✓ 详细评估完成！结果已保存至: {output_path.absolute()}")
            
            # 打印统计信息
            print("\n" + "=" * 60)
            print("评估统计")
            print("=" * 60)
            
            metric_columns = [metric.name for metric in self.metrics]
            for col in metric_columns:
                if col in df.columns:
                    print(f"\n{col}:")
                    print(f"  平均值: {df[col].mean():.4f}")
                    print(f"  最小值: {df[col].min():.4f}")
                    print(f"  最大值: {df[col].max():.4f}")
                    print(f"  标准差: {df[col].std():.4f}")
            
            return df
            
        except Exception as e:
            print(f"\n✗ 评估失败: {e}")
            raise
    
    def compare_results(
        self,
        result_files: List[str],
        output_file: str = "comparison.json"
    ) -> Dict[str, Any]:
        """
        比较多个评估结果
        
        Args:
            result_files: 评估结果文件列表
            output_file: 比较结果输出文件
            
        Returns:
            比较结果字典
        """
        comparison = {}
        
        for result_file in result_files:
            with open(result_file, "r", encoding="utf-8") as f:
                result = json.load(f)
                comparison[result_file] = result
        
        # 保存比较结果
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(comparison, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 比较结果已保存至: {output_file}")
        
        return comparison


def main():
    """主函数 - 示例用法"""
    
    # 创建评估器
    evaluator = RAGEvaluator()
    
    # 检查测试数据是否存在
    data_file = "data.json"
    if not Path(data_file).exists():
        print(f"错误: 测试数据文件不存在: {data_file}")
        print("请先运行DataInit生成测试数据")
        
        # 创建示例数据
        print("\n创建示例数据用于演示...")
        sample_data = [
            {
                "question": "什么是机器学习？",
                "contexts": [
                    "机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习和改进。",
                    "机器学习算法通过分析数据来识别模式，并使用这些模式来做出预测或决策。"
                ],
                "answer": "机器学习是人工智能的一个分支，它使计算机能够从数据中学习并改进性能，而无需明确编程。",
                "ground_truth": "机器学习是人工智能的一个分支，它使计算机能够在没有明确编程的情况下学习和改进。"
            }
        ]
        
        with open(data_file, "w", encoding="utf-8") as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 已创建示例数据: {data_file}")
    
    # 执行评估
    try:
        # 方式1: 基本评估
        print("\n" + "=" * 60)
        print("方式1: 基本评估")
        print("=" * 60)
        scores = evaluator.evaluate(
            data_file=data_file,
            output_file="evaluation_results.json"
        )
        
        # 方式2: 详细评估
        print("\n" + "=" * 60)
        print("方式2: 详细评估")
        print("=" * 60)
        df = evaluator.evaluate_with_details(
            data_file=data_file,
            output_file="evaluation_results_detailed.csv"
        )
        
        print("\n" + "=" * 60)
        print("评估完成！")
        print("=" * 60)
        print(f"基本结果: evaluation_results.json")
        print(f"详细结果: evaluation_results_detailed.csv")
        
    except Exception as e:
        print(f"\n评估过程中出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
