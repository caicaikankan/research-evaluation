"""
配置文件：加载环境变量和配置参数
"""
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 火山引擎配置（火山方舟 REST API）
VOLC_API_KEY = os.getenv("VOLC_API_KEY", "")
VOLC_MODEL_NAME = os.getenv("VOLC_MODEL_NAME", "")
VOLC_API_URL = os.getenv("VOLC_API_URL", "")

# 服务配置
PORT = int(os.getenv("PORT", 8000))
HOST = os.getenv("HOST", "0.0.0.0")

# 向量检索配置
TOP_K_PAPERS = 10  # 检索返回的论文数量
SIMILARITY_THRESHOLD = 0.7  # 相似度阈值
VECTOR_MODEL_PATH = os.getenv("VECTOR_MODEL_PATH", "./models/bge-m3")  # 向量模型路径（优先使用本地模型）

# 验证配置是否完整
def validate_config():
    if not all([VOLC_API_KEY, VOLC_MODEL_NAME, VOLC_API_URL]):
        print("警告：火山引擎配置不完整，请检查 .env 文件")
        return False
    return True
