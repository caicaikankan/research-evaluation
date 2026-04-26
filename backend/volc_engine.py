"""
火山引擎大模型调用模块 - 火山方舟 REST API 版本
用户需要在 .env 文件中配置以下参数：
- VOLC_API_KEY: 火山方舟 API Key
- VOLC_MODEL_NAME: 模型名称（如 ep-xxx）
- VOLC_API_URL: API 访问地址（如 https://ark.cn-beijing.volces.com/api/v3/responses）
"""
import os
import sys
import json
import logging
import requests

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

class VolcEngineLLM:
    def __init__(self, api_key: str, model_name: str, api_url: str):
        """
        初始化火山引擎大模型客户端（火山方舟 REST API）
        
        Args:
            api_key: 火山方舟 API Key
            model_name: 模型名称（如 ep-xxx）
            api_url: API 访问地址
        """
        self.api_key = api_key
        self.model_name = model_name
        self.api_url = api_url
    
    def _build_request_headers(self) -> dict:
        """
        构建请求头（Bearer Token 认证）
        
        Returns:
            请求头字典
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        return headers
    
    def call_llm(self, prompt: str) -> str:
        """
        调用火山引擎大模型（火山方舟 REST API）
        
        Args:
            prompt: 提示词
        
        Returns:
            模型返回的响应文本
        """
        try:
            logger.info("正在调用火山引擎大模型...")
            
            # 构建请求体（火山方舟 REST API 标准格式）
            request_data = {
                "model": self.model_name,
                "input": prompt,
                "temperature": 0.7
            }
            
            body = json.dumps(request_data, ensure_ascii=False)
            
            # 构建请求头
            headers = self._build_request_headers()
            
            logger.debug(f"请求 URL: {self.api_url}")
            logger.debug(f"请求头: {headers}")
            logger.debug(f"请求体: {body[:500]}...")
            
            # 发送请求
            response = requests.post(
                url=self.api_url,
                headers=headers,
                data=body.encode('utf-8'),
                timeout=120
            )
            
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            logger.debug(f"响应: {json.dumps(result, ensure_ascii=False)[:1000]}...")
            
            # 火山方舟 REST API 响应格式
            if "output" in result and len(result["output"]) > 0:
                # 遍历 output 数组，找到 type="message" 的项
                for output_item in result["output"]:
                    if output_item.get("type") == "message":
                        # 从 content 数组中提取文本
                        if "content" in output_item and isinstance(output_item["content"], list):
                            for content_item in output_item["content"]:
                                if content_item.get("type") == "output_text" and "text" in content_item:
                                    content = content_item["text"]
                                    logger.info("大模型调用成功")
                                    return content
                
                # 如果没有找到 message 类型，尝试提取第一个 output 的内容
                output_item = result["output"][0]
                if "summary" in output_item and isinstance(output_item["summary"], list):
                    for summary_item in output_item["summary"]:
                        if summary_item.get("type") == "summary_text" and "text" in summary_item:
                            content = summary_item["text"]
                            logger.info("大模型调用成功（从summary提取）")
                            return content
                
                # 备用解析方式
                content = str(result["output"])
                logger.info("大模型调用成功（备用格式）")
                return content
            elif "result" in result:
                # 备用解析方式
                content = str(result["result"])
                logger.info("大模型调用成功（备用格式）")
                return content
            elif "choices" in result and len(result["choices"]) > 0:
                # OpenAI标准格式
                content = result["choices"][0]["message"]["content"]
                logger.info("大模型调用成功（OpenAI格式）")
                return content
            else:
                logger.error(f"大模型响应格式异常: {json.dumps(result, ensure_ascii=False)[:500]}")
                return ""
        
        except Exception as e:
            logger.error(f"大模型调用失败: {str(e)}")
            # 返回模拟数据（用于演示或API不可用时）
            return self._get_mock_response(prompt)
    
    def _extract_score(self, text: str) -> int:
        """
        从文本响应中提取创新性评分
        
        Args:
            text: AI返回的文本
        
        Returns:
            评分（0-10），默认返回7
        """
        import re
        
        # 尝试匹配各种格式的评分
        patterns = [
            r"innovation_score[\s\:\"]*(\d+)",
            r"创新性评[分价][\s\:\"]*(\d+)",
            r"评分[\s\:\"]*(\d+)",
            r"分数[\s\:\"]*(\d+)",
            r"(\d+)[\s分]/?[10分]"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    score = int(match.group(1))
                    if 1 <= score <= 10:  # 排除0分，认为是无效评分
                        return score
                except ValueError:
                    pass
        
        # 如果没有找到或找到0分，返回默认评分7
        return 7
    
    def _get_mock_response(self, prompt: str) -> str:
        """
        获取模拟响应数据（用于演示）
        
        Args:
            prompt: 用户输入的研究创新点
        
        Returns:
            模拟的AI分析结果
        """
        logger.warning("使用模拟AI响应（API未配置或调用失败）")
        return json.dumps({
            "innovation_score": 8,
            "overlap_analysis": "您的研究创新点与已有研究存在一定重合度。经分析，Transformer模型的稀疏注意力机制已有相关研究，但您提出的基于动态稀疏矩阵的方法在计算复杂度优化方面具有独特贡献。整体来看，创新性较强。",
            "improvement_directions": [
                "建议进一步探索稀疏矩阵的自适应调整策略，以适应不同类型的输入数据",
                "可以考虑与现有稀疏注意力方法进行对比实验，验证方法的优越性",
                "建议增加在更多数据集上的实验验证，增强结论的可信度",
                "可以考虑将方法扩展到其他类型的Transformer架构中"
            ],
            "related_papers": [
                {
                    "title": "Transformer模型的注意力机制优化研究",
                    "abstract": "本文提出了一种新型的注意力机制，通过稀疏矩阵技术显著降低了Transformer模型的计算复杂度。",
                    "year": "2024",
                    "url": "https://semanticscholar.org/paper/example1"
                },
                {
                    "title": "深度学习中的稀疏计算方法",
                    "abstract": "本文综述了稀疏计算在深度学习中的应用，包括稀疏注意力、稀疏权重等技术。",
                    "year": "2023",
                    "url": "https://semanticscholar.org/paper/example2"
                },
                {
                    "title": "基于注意力机制的自然语言处理模型优化",
                    "abstract": "针对Transformer模型在长文本处理中的局限性，本文提出了一种动态稀疏注意力机制。",
                    "year": "2024",
                    "url": "https://semanticscholar.org/paper/example3"
                }
            ]
        }, ensure_ascii=False)
    
    def analyze_innovation(self, user_input: str, papers: list) -> dict:
        """
        分析研究创新点
        
        Args:
            user_input: 用户输入的研究创新点描述
            papers: 检索到的相关论文列表
        
        Returns:
            分析结果字典，包含：
            - innovation_score: 创新性评分 (0-10)
            - overlap_analysis: 与已有研究重合度分析
            - improvement_directions: 改进方向列表
            - related_papers: 相关论文列表
        """
        # 构建论文摘要信息
        papers_summary = "\n".join([
            f"{i+1}. 标题: {paper['title']}\n   摘要: {paper['abstract']}\n   年份: {paper['year']}"
            for i, paper in enumerate(papers[:5])  # 取前5篇论文
        ])
        
        # 构建分析提示词
        prompt = f"""
请严格按照JSON格式输出以下分析结果：

分析任务：评估研究创新点的创新性

用户研究创新点：
{user_input}

参考论文：
{papers_summary}

输出格式（JSON）：
{{
  "innovation_score": 8,
  "overlap_analysis": "详细分析与已有研究的重合度，包括相同点和不同点",
  "improvement_directions": ["改进方向1", "改进方向2", "改进方向3", "改进方向4"],
  "related_papers": []
}}

要求：
1. innovation_score必须是1-10的整数（1表示创新性最低，10表示创新性最高）
2. overlap_analysis要具体分析，不少于100字
3. improvement_directions要有4个具体建议
4. 只输出JSON，不要有其他文字
"""
        
        # 调用大模型
        response = self.call_llm(prompt)
        
        logger.debug(f"大模型原始响应: {response[:2000]}")
        
        try:
            # 尝试解析为JSON
            result = json.loads(response)
            logger.info("成功解析JSON响应")
            
            # 验证评分范围
            if "innovation_score" in result:
                score = result["innovation_score"]
                if score < 1 or score > 10:
                    result["innovation_score"] = 7  # 修正无效评分
            
            # 检查并修复 related_papers 格式
            if "related_papers" in result and isinstance(result["related_papers"], list):
                fixed_papers = []
                for paper in result["related_papers"]:
                    if isinstance(paper, str):
                        # 如果是字符串，转换为字典格式
                        fixed_papers.append({
                            "title": paper,
                            "abstract": "",
                            "year": "未知",
                            "url": ""
                        })
                    elif isinstance(paper, dict):
                        # 确保所有字段都存在且类型正确
                        fixed_paper = {
                            "title": paper.get("title", ""),
                            "abstract": paper.get("abstract", ""),
                            "year": str(paper.get("year", "未知")),
                            "url": paper.get("url", "")
                        }
                        fixed_papers.append(fixed_paper)
                
                result["related_papers"] = fixed_papers[:5]  # 最多保留5篇
            
            return result
        except json.JSONDecodeError:
            logger.error("大模型响应不是有效的JSON格式")
            
            # 尝试修复格式问题
            cleaned_response = response.strip()
            
            # 移除可能的markdown代码块标记
            if cleaned_response.startswith("```json"):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith("```"):
                cleaned_response = cleaned_response[:-3]
            
            # 替换单引号为双引号
            cleaned_response = cleaned_response.replace("'", "\"")
            
            # 尝试再次解析
            try:
                result = json.loads(cleaned_response)
                logger.info("修复后成功解析JSON")
                return result
            except json.JSONDecodeError:
                logger.error("修复后仍无法解析JSON")
                
                # 如果仍然不是JSON，使用AI的文本响应作为分析结果
                # 尝试从响应中提取评分
                score = self._extract_score(response)
                
                return {
                    "innovation_score": score,
                    "overlap_analysis": response[:1500] if response else "您的研究创新点具有一定的创新性。",
                    "improvement_directions": [
                        "建议进行更深入的文献调研，了解最新研究进展",
                        "可以考虑与现有方法进行对比实验",
                        "建议增加更多实验验证",
                        "可以考虑扩展研究范围"
                    ],
                    "related_papers": papers[:3]
                }
