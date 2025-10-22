"""
LocalRAG - 本地向量数据库RAG系统
使用LanceDB存储和检索文档向量
"""
import os
from pathlib import Path
from typing import List, Dict, Any
import lancedb
from openai import OpenAI
import docx2txt
from dotenv import load_dotenv
try:
    import pypdf
except ImportError:
    pypdf = None

# 加载环境变量
load_dotenv()


class LocalRAG:
    """本地RAG系统，使用LanceDB作为向量数据库"""
    
    def __init__(self, db_path: str = "./lancedb", data_path: str = "./data"):
        """
        初始化RAG系统
        
        Args:
            db_path: LanceDB数据库路径
            data_path: 文档数据路径
        """
        self.db_path = db_path
        self.data_path = data_path
        self.table_name = "documents"
        
        # 初始化OpenAI客户端
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_API_BASE")
        )
        self.embedding_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
        
        # 文本分割参数
        self.chunk_size = 1000
        self.chunk_overlap = 200
        
        # 连接数据库
        self.db = lancedb.connect(self.db_path)
        
    def load_documents(self) -> List[Dict[str, Any]]:
        """
        从data文件夹加载所有文档
        
        Returns:
            文档列表
        """
        documents = []
        data_dir = Path(self.data_path)
        
        if not data_dir.exists():
            print(f"数据目录不存在: {self.data_path}")
            return documents
        
        # 遍历所有文件
        for file_path in data_dir.rglob("*"):
            if file_path.is_file():
                try:
                    content = self._load_file(file_path)
                    if content:
                        documents.append({
                            "content": content,
                            "source": str(file_path),
                            "filename": file_path.name
                        })
                        print(f"已加载: {file_path.name}")
                except Exception as e:
                    print(f"加载文件失败 {file_path}: {e}")
        
        return documents
    
    def _load_file(self, file_path: Path) -> str:
        """
        根据文件类型加载文件内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容
        """
        suffix = file_path.suffix.lower()
        
        if suffix == ".pdf":
            if pypdf is None:
                print(f"警告: pypdf未安装，跳过PDF文件 {file_path}")
                return ""
            try:
                reader = pypdf.PdfReader(str(file_path))
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            except Exception as e:
                print(f"读取PDF失败 {file_path}: {e}")
                return ""
        
        elif suffix == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        
        elif suffix in [".docx", ".doc"]:
            return docx2txt.process(str(file_path))
        
        elif suffix == ".md":
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        
        return ""
    
    def _split_text(self, text: str) -> List[str]:
        """
        简单的文本分割函数
        
        Args:
            text: 要分割的文本
            
        Returns:
            文本块列表
        """
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap
        
        return chunks
    
    def _get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        获取文本的embeddings
        
        Args:
            texts: 文本列表
            
        Returns:
            embeddings列表
        """
        embeddings = []
        batch_size = 100  # 每批处理100个文本
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = self.client.embeddings.create(
                model=self.embedding_model,
                input=batch
            )
            batch_embeddings = [item.embedding for item in response.data]
            embeddings.extend(batch_embeddings)
        
        return embeddings
    
    def build_index(self):
        """构建向量索引"""
        print("开始构建向量索引...")
        
        # 加载文档
        documents = self.load_documents()
        if not documents:
            print("没有找到文档，请在data文件夹中添加文档")
            return
        
        # 分割文档
        all_chunks = []
        for doc in documents:
            chunks = self._split_text(doc["content"])
            for i, chunk in enumerate(chunks):
                if chunk.strip():  # 跳过空白chunks
                    all_chunks.append({
                        "text": chunk,
                        "source": doc["source"],
                        "filename": doc["filename"],
                        "chunk_id": i
                    })
        
        print(f"文档已分割为 {len(all_chunks)} 个chunks")
        
        # 生成embeddings
        print("正在生成embeddings...")
        texts = [chunk["text"] for chunk in all_chunks]
        embeddings = self._get_embeddings(texts)
        
        # 准备数据
        data = []
        for chunk, embedding in zip(all_chunks, embeddings):
            data.append({
                "vector": embedding,
                "text": chunk["text"],
                "source": chunk["source"],
                "filename": chunk["filename"],
                "chunk_id": chunk["chunk_id"]
            })
        
        # 创建或覆盖表
        if self.table_name in self.db.table_names():
            self.db.drop_table(self.table_name)
        
        table = self.db.create_table(self.table_name, data=data)
        print(f"向量索引构建完成！共 {len(data)} 条记录")
        
    def query(self, question: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        查询接口
        
        Args:
            question: 用户问题
            top_k: 返回top k个最相关的文档
            
        Returns:
            相关文档列表
        """
        # 检查表是否存在
        if self.table_name not in self.db.table_names():
            print("向量索引不存在，请先构建索引")
            return []
        
        # 生成问题的embedding
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=question
        )
        query_embedding = response.data[0].embedding
        
        # 查询
        table = self.db.open_table(self.table_name)
        results = table.search(query_embedding).limit(top_k).to_list()
        
        # 格式化结果
        formatted_results = []
        for result in results:
            formatted_results.append({
                "text": result["text"],
                "source": result["source"],
                "filename": result["filename"],
                "chunk_id": result["chunk_id"],
                "score": float(result.get("_distance", 0))
            })
        
        return formatted_results
    
    def get_context(self, question: str, top_k: int = 3) -> str:
        """
        获取问题的上下文文本（用于RAG）
        
        Args:
            question: 用户问题
            top_k: 返回top k个最相关的文档
            
        Returns:
            拼接的上下文文本
        """
        results = self.query(question, top_k)
        contexts = [result["text"] for result in results]
        return "\n\n".join(contexts)


def main():
    """主函数 - 示例用法"""
    # 创建RAG系统实例
    rag = LocalRAG(db_path="./lancedb", data_path="./data")
    
    # 构建索引
    print("=" * 50)
    print("步骤1: 构建向量索引")
    print("=" * 50)
    rag.build_index()
    
    # 测试查询
    print("\n" + "=" * 50)
    print("步骤2: 测试查询")
    print("=" * 50)
    
    test_question = "什么是机器学习？"
    print(f"\n问题: {test_question}")
    
    results = rag.query(test_question, top_k=3)
    print(f"\n找到 {len(results)} 个相关文档:")
    
    for i, result in enumerate(results, 1):
        print(f"\n--- 结果 {i} ---")
        print(f"文件: {result['filename']}")
        print(f"相似度分数: {result['score']:.4f}")
        print(f"内容: {result['text'][:200]}...")
    
    # 获取上下文
    context = rag.get_context(test_question, top_k=3)
    print(f"\n拼接的上下文长度: {len(context)} 字符")


if __name__ == "__main__":
    main()
