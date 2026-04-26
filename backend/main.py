"""
NovoScan 学术创新点检测 Agent - 主应用入口
"""
import logging
import sys
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import time

# 设置UTF-8编码
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)

# 导入模块
from config import (
    PORT,
    HOST,
    VOLC_API_KEY,
    VOLC_MODEL_NAME,
    VOLC_API_URL,
    TOP_K_PAPERS,
    SIMILARITY_THRESHOLD,
    VECTOR_MODEL_PATH,
    validate_config
)
from paper_retrieval import PaperRetriever
from vector_retrieval import VectorRetriever
from volc_engine import VolcEngineLLM

# 初始化 FastAPI 应用
app = FastAPI(
    title="NovoScan - 学术创新点检测 API",
    description="利用 AI 深度推理，即时在数百万篇学术论文中验证你的创新点",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定义请求模型
class InnovationCheckRequest(BaseModel):
    text: str
    top_k: Optional[int] = TOP_K_PAPERS
    threshold: Optional[float] = SIMILARITY_THRESHOLD

# 定义响应模型
class RelatedPaper(BaseModel):
    title: str
    abstract: str
    year: str
    url: str

class InnovationCheckResponse(BaseModel):
    innovation_score: int
    overlap_analysis: str
    improvement_directions: list[str]
    related_papers: list[RelatedPaper]

# 初始化各个模块
logger.info("初始化模块...")

# 论文检索器（使用真实 OpenAlex API）
paper_retriever = PaperRetriever(use_mock_data=False)

# 向量检索器（支持本地模型路径）
vector_retriever = VectorRetriever(model_name_or_path=VECTOR_MODEL_PATH)

# 火山引擎大模型客户端（火山方舟 REST API）
llm_client = VolcEngineLLM(
    api_key=VOLC_API_KEY,
    model_name=VOLC_MODEL_NAME,
    api_url=VOLC_API_URL
)

# 验证配置
validate_config()

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    全局异常处理器：捕获所有未处理的异常并返回统一格式的错误响应
    """
    logger.error(f"全局异常捕获: {type(exc).__name__} - {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "服务器内部错误，请稍后重试",
            "detail": str(exc)
        }
    )

@app.get("/")
async def root():
    """
    健康检查接口
    """
    return {"message": "NovoScan API is running", "status": "healthy"}

@app.post("/api/check-innovation", response_model=InnovationCheckResponse)
async def check_innovation(request: InnovationCheckRequest):
    """
    检查研究创新点的核心接口
    
    流程：
    1. 用户输入 → 检索论文 → 向量过滤 → AI分析 → 返回结果
    
    Args:
        request: 包含用户输入的研究创新点文本
    
    Returns:
        分析结果，包含创新性评分、重合度分析、改进方向和相关论文列表
    """
    start_time = time.time()
    
    try:
        logger.info(f"收到创新点检查请求: {request.text[:50]}...")
        
        # Step 1: 检索相关论文
        logger.info("Step 1: 检索论文")
        papers = paper_retriever.search_papers(request.text, limit=request.top_k)
        
        if not papers:
            logger.warning("未检索到相关论文")
            return {
                "innovation_score": 5,
                "overlap_analysis": "未检索到相关论文，无法进行重合度分析",
                "improvement_directions": ["建议尝试使用更精确的关键词进行搜索"],
                "related_papers": []
            }
        
        # Step 2: 向量检索过滤
        logger.info("Step 2: 向量过滤")
        vector_retriever.build_index(papers)
        filtered_papers = vector_retriever.search_similar(
            request.text,
            top_k=min(5, len(papers)),
            threshold=request.threshold
        )
        
        # 如果过滤后没有结果，使用原始论文
        if not filtered_papers:
            logger.warning("向量过滤后无结果，使用原始论文")
            filtered_papers = papers[:5]
        
        # Step 3: AI 分析
        logger.info("Step 3: AI 分析")
        result = llm_client.analyze_innovation(request.text, filtered_papers)
        
        # 确保返回格式正确
        if "related_papers" not in result:
            result["related_papers"] = filtered_papers[:3]
        
        # 验证评分是否有效（防止0分或无效评分）
        if "innovation_score" not in result or result["innovation_score"] < 1:
            result["innovation_score"] = 5  # 默认评分为5
        
        elapsed_time = time.time() - start_time
        logger.info(f"创新点检查完成，评分: {result.get('innovation_score', 0)}，耗时: {elapsed_time:.2f}秒")
        
        return result
    
    except HTTPException as e:
        # 重新抛出 HTTPException，保持原有状态码
        raise e
    except Exception as e:
        logger.error(f"创新点检查失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"创新点检查失败: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    logger.info(f"启动 NovoScan API 服务，端口: {PORT}")
    uvicorn.run(app, host=HOST, port=PORT)
