"""
DataInit - RAGAS测试数据生成器
根据种子问题和答案，生成类似问题并通过RAG获取上下文，生成RAGAS测试数据
"""
import os
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
from tqdm import tqdm

# 加载环境变量
load_dotenv()


class DataGenerator:
    """RAGAS测试数据生成器"""
    
    def __init__(self, rag_system=None):
        """
        初始化数据生成器
        
        Args:
            rag_system: LocalRAG系统实例（可选，如果不提供则需要手动提供contexts）
        """
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_BASE")
        )
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        self.rag_system = rag_system
        
    def generate_similar_questions(
        self, 
        seed_question: str, 
        num_variations: int = 5
    ) -> List[str]:
        """
        根据种子问题生成相似的问题变体
        
        Args:
            seed_question: 种子问题
            num_variations: 生成变体数量
            
        Returns:
            问题列表
        """
        prompt = f"""请根据以下问题生成{num_variations}个语义相似但表达不同的问题变体。

原始问题: {seed_question}

要求:
1. 保持问题的核心意图不变
2. 使用不同的表达方式和措辞
3. 可以改变问题的角度或细节
4. 每个问题独立一行
5. 不要添加编号或其他标记

生成的问题:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的问题生成助手。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8
            )
            
            content = response.choices[0].message.content.strip()
            questions = [q.strip() for q in content.split('\n') if q.strip()]
            
            # 确保返回正确数量的问题
            return questions[:num_variations]
            
        except Exception as e:
            print(f"生成问题失败: {e}")
            return []
    
    def get_rag_response(self, question: str) -> Dict[str, Any]:
        """
        通过RAG系统获取问题的回答和上下文
        
        Args:
            question: 用户问题
            
        Returns:
            包含contexts和answer的字典
        """
        if self.rag_system is None:
            raise ValueError("RAG系统未初始化，请提供rag_system参数或手动提供contexts")
        
        # 获取相关文档
        results = self.rag_system.query(question, top_k=3)
        contexts = [result["text"] for result in results]
        
        # 使用LLM生成答案
        context_text = "\n\n".join(contexts)
        prompt = f"""基于以下上下文信息回答问题。

上下文:
{context_text}

问题: {question}

请提供准确、简洁的答案:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是一个专业的问答助手，基于提供的上下文回答问题。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            answer = response.choices[0].message.content.strip()
            
            return {
                "contexts": contexts,
                "answer": answer
            }
            
        except Exception as e:
            print(f"生成答案失败: {e}")
            return {
                "contexts": contexts,
                "answer": ""
            }
    
    def generate_test_data(
        self,
        seed_data: List[Dict[str, str]],
        num_variations_per_seed: int = 3,
        output_file: str = "data.json"
    ) -> List[Dict[str, Any]]:
        """
        生成RAGAS测试数据
        
        Args:
            seed_data: 种子数据列表，每个包含 question 和 ground_truth
            num_variations_per_seed: 每个种子生成的变体数量
            output_file: 输出文件路径
            
        Returns:
            RAGAS测试数据列表
        """
        ragas_data = []
        
        print(f"开始生成测试数据，共 {len(seed_data)} 个种子...")
        
        for seed in tqdm(seed_data, desc="处理种子数据"):
            seed_question = seed["question"]
            ground_truth = seed["ground_truth"]
            
            # 生成问题变体
            variations = self.generate_similar_questions(
                seed_question, 
                num_variations_per_seed
            )
            
            # 将原始问题也加入
            all_questions = [seed_question] + variations
            
            # 为每个问题生成RAG响应
            for question in all_questions:
                try:
                    rag_response = self.get_rag_response(question)
                    
                    ragas_data.append({
                        "question": question,
                        "contexts": rag_response["contexts"],
                        "answer": rag_response["answer"],
                        "ground_truth": ground_truth
                    })
                    
                except Exception as e:
                    print(f"\n处理问题失败 '{question}': {e}")
                    continue
        
        # 保存到文件
        output_path = Path(output_file)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(ragas_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ 测试数据生成完成！")
        print(f"  - 总计: {len(ragas_data)} 条数据")
        print(f"  - 保存至: {output_path.absolute()}")
        
        return ragas_data
    
    def generate_from_manual_contexts(
        self,
        seed_data_with_contexts: List[Dict[str, Any]],
        num_variations_per_seed: int = 3,
        output_file: str = "data.json"
    ) -> List[Dict[str, Any]]:
        """
        从手动提供的contexts生成测试数据（不依赖RAG系统）
        
        Args:
            seed_data_with_contexts: 包含question, ground_truth, contexts的种子数据
            num_variations_per_seed: 每个种子生成的变体数量
            output_file: 输出文件路径
            
        Returns:
            RAGAS测试数据列表
        """
        ragas_data = []
        
        print(f"开始生成测试数据（手动contexts模式），共 {len(seed_data_with_contexts)} 个种子...")
        
        for seed in tqdm(seed_data_with_contexts, desc="处理种子数据"):
            seed_question = seed["question"]
            ground_truth = seed["ground_truth"]
            contexts = seed["contexts"]
            
            # 生成问题变体
            variations = self.generate_similar_questions(
                seed_question, 
                num_variations_per_seed
            )
            
            # 将原始问题也加入
            all_questions = [seed_question] + variations
            
            # 为每个问题生成答案
            for question in all_questions:
                try:
                    # 使用提供的contexts生成答案
                    context_text = "\n\n".join(contexts)
                    prompt = f"""基于以下上下文信息回答问题。

上下文:
{context_text}

问题: {question}

请提供准确、简洁的答案:"""

                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": "你是一个专业的问答助手，基于提供的上下文回答问题。"},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.3
                    )
                    
                    answer = response.choices[0].message.content.strip()
                    
                    ragas_data.append({
                        "question": question,
                        "contexts": contexts,
                        "answer": answer,
                        "ground_truth": ground_truth
                    })
                    
                except Exception as e:
                    print(f"\n处理问题失败 '{question}': {e}")
                    continue
        
        # 保存到文件
        output_path = Path(output_file)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(ragas_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ 测试数据生成完成！")
        print(f"  - 总计: {len(ragas_data)} 条数据")
        print(f"  - 保存至: {output_path.absolute()}")
        
        return ragas_data

