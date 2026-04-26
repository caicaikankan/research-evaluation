"""
向量检索模块：使用 FAISS + BGE-M3 进行相似度匹配
支持纯本地模型加载，无需网络连接
"""
import logging
import os
import faiss
import numpy as np
from transformers import AutoTokenizer, AutoModel
import torch

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VectorRetriever:
    def __init__(self, model_name_or_path: str = "BAAI/bge-m3"):
        """
        初始化向量检索器
        
        Args:
            model_name_or_path: 向量模型名称（HuggingFace）或本地模型路径
                               默认使用 BGE-M3，可以设置为本地路径如 "./models/bge-m3"
        """
        logger.info(f"加载向量模型: {model_name_or_path}")
        
        # 检查是否为本地路径
        self.is_local_model = os.path.isdir(model_name_or_path)
        
        if self.is_local_model:
            logger.info(f"使用本地模型路径: {model_name_or_path}")
        else:
            logger.info(f"使用 HuggingFace 模型: {model_name_or_path}")
        
        # 根据路径类型选择加载方式
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name_or_path, 
            local_files_only=self.is_local_model,
            trust_remote_code=True
        )
        self.model = AutoModel.from_pretrained(
            model_name_or_path, 
            local_files_only=self.is_local_model,
            trust_remote_code=True
        )
        
        # 移动到 GPU 如果可用
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = self.model.to(self.device)
        self.model.eval()
        
        self.index = None
        self.papers = []
    
    def encode_text(self, text: str) -> np.ndarray:
        """
        将文本编码为向量
        
        Args:
            text: 输入文本
        
        Returns:
            文本向量
        """
        # 使用 BGE-M3 的编码方式
        inputs = self.tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # 使用 cls 池化输出作为向量
        embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
        return embeddings.flatten()
    
    def build_index(self, papers: list):
        """
        构建 FAISS 索引
        
        Args:
            papers: 论文列表，每篇包含 title、abstract 等字段
        """
        if not papers:
            logger.warning("论文列表为空，无法构建索引")
            return
        
        # 保存论文列表
        self.papers = papers
        
        # 提取所有论文的文本内容（标题+摘要）
        texts = [f"{paper['title']} {paper['abstract']}" for paper in papers]
        
        # 编码文本
        logger.info("正在编码论文向量...")
        embeddings = []
        for text in texts:
            emb = self.encode_text(text)
            embeddings.append(emb)
        embeddings = np.array(embeddings)
        
        # 获取向量维度
        dimension = embeddings.shape[1]
        
        # 构建 FAISS 索引
        logger.info("构建 FAISS 索引...")
        self.index = faiss.IndexFlatIP(dimension)  # 使用内积相似度
        self.index.add(embeddings)
        
        logger.info(f"索引构建完成，共 {len(papers)} 篇论文")
    
    def search_similar(self, query_text: str, top_k: int = 5, threshold: float = 0.7) -> list:
        """
        检索与查询最相似的论文
        
        Args:
            query_text: 查询文本
            top_k: 返回数量
            threshold: 相似度阈值
        
        Returns:
            过滤后的相似论文列表
        """
        if self.index is None or len(self.papers) == 0:
            logger.warning("索引未构建，返回空结果")
            return []
        
        # 编码查询文本
        query_embedding = self.encode_text(query_text).reshape(1, -1)
        
        # 搜索相似论文
        scores, indices = self.index.search(query_embedding, top_k)
        
        # 根据阈值过滤结果
        results = []
        for i in range(len(scores[0])):
            if scores[0][i] >= threshold:
                paper = self.papers[indices[0][i]]
                paper["similarity_score"] = float(scores[0][i])
                results.append(paper)
        
        logger.info(f"向量检索完成，找到 {len(results)} 篇高相关论文")
        return results

# 模型下载说明
# ======================================================
# BGE-M3 模型可以从以下渠道获取：
# 
# 1. HuggingFace Hub（推荐）:
#    https://huggingface.co/BAAI/bge-m3
#    下载所有文件到本地目录
# 
# 2. FlagEmbedding GitHub（官方）:
#    https://github.com/FlagOpen/FlagEmbedding
#    提供模型下载链接和使用说明
# 
# 3. 手动下载后使用本地路径:
#    1. 创建目录: mkdir -p models/bge-m3
#    2. 下载以下文件放入该目录:
#       - config.json
#       - config_sentence_transformers.json
#       - modules.json
#       - pytorch_model.bin
#       - sentence_bert_config.json
#       - sentencepiece.bpe.model
#       - special_tokens_map.json
#       - tokenizer.json
#       - tokenizer_config.json
#    3. 初始化时传入本地路径: VectorRetriever("./models/bge-m3")
# ======================================================
