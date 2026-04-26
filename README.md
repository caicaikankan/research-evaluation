# NovoScan - 学术创新点检测 Agent

利用 AI 深度推理，即时在数百万篇学术论文中验证你的研究创新点。

## 🌟 功能特点

- **论文检索**：通过 OpenAlex API 检索相关学术论文
- **智能关键词提取**：自动提取专业术语进行精准搜索
- **向量相似度匹配**：使用 FAISS + BGE-M3 进行语义相似度分析
- **AI 深度分析**：调用大模型进行创新性评估和建议
- **中英文支持**：支持中英文研究创新点分析

## 🛠️ 技术栈

- **前端**: React + TailwindCSS + Lucide React
- **后端**: Python FastAPI
- **论文检索**: OpenAlex API
- **向量检索**: FAISS + BGE-M3
- **AI 模型**: 火山引擎大模型

## 📁 项目结构

```
research-evaluation/
├── frontend/           # 前端 React 项目
│   ├── src/
│   │   ├── App.jsx     # 主应用组件
│   │   ├── App.css     # 应用样式
│   │   ├── index.css   # 全局样式
│   │   └── main.jsx    # 入口文件
│   ├── index.html      # HTML 模板
│   ├── vite.config.js  # Vite 配置
│   ├── tailwind.config.js # TailwindCSS 配置
│   ├── postcss.config.js  # PostCSS 配置
│   └── vercel.json     # Vercel 部署配置
├── backend/            # 后端 FastAPI 项目
│   ├── main.py         # 主应用入口
│   ├── config.py       # 配置文件
│   ├── paper_retrieval.py    # 论文检索模块
│   ├── vector_retrieval.py   # 向量检索模块
│   ├── volc_engine.py        # 火山引擎大模型模块
│   ├── requirements.txt      # 依赖列表
│   ├── .env.example          # 环境变量示例
│   └── render.yaml           # Render 部署配置
└── README.md           # 项目说明
```

## 🚀 快速开始

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

前端将在 http://localhost:5173 运行

### 后端启动

```bash
cd backend
pip install -r requirements.txt
# 复制并修改环境变量配置
cp .env.example .env
# 编辑 .env 文件，填写你的配置
python main.py
```

后端将在 http://localhost:8000 运行

## ⚙️ 配置说明

### 后端配置 (.env)

```env
# 火山引擎大模型配置 - 从火山方舟控制台获取
VOLC_API_KEY=your_api_key_here
VOLC_MODEL_NAME=your_model_name_here
VOLC_API_URL=https://ark.cn-beijing.volces.com/api/v3/responses

# 服务配置
PORT=8000
HOST=0.0.0.0

# 向量模型配置
VECTOR_MODEL_PATH=models/bge-m3
```

### 火山引擎配置获取

请访问火山引擎控制台获取：
- API Key
- 模型名称（如：ep-xxx）
- API 访问地址

## 🔌 API 接口

### POST /api/check-innovation

检查研究创新点

**请求体**:
```json
{
  "text": "你的研究创新点描述",
  "top_k": 10,
  "threshold": 0.7
}
```

**响应体**:
```json
{
  "innovation_score": 8,
  "overlap_analysis": "与已有研究的重合度分析...",
  "improvement_directions": ["改进方向1", "改进方向2", "改进方向3", "改进方向4"],
  "related_papers": [
    {
      "title": "论文标题",
      "abstract": "论文摘要",
      "year": "2024",
      "url": "https://openalex.org/..."
    }
  ]
}
```

## 📦 部署说明

### 前端部署（Vercel）

1. 将 frontend 文件夹上传到 GitHub/GitLab
2. 在 Vercel 中导入项目
3. 设置环境变量 `REACT_APP_API_URL` 为后端地址

### 后端部署（Render）

1. 将 backend 文件夹上传到 GitHub/GitLab
2. 在 Render 中创建 Web Service
3. 设置环境变量：
   - VOLC_API_KEY
   - VOLC_MODEL_NAME
   - VOLC_API_URL

## 🔄 功能流程

1. **用户输入**: 用户在前端输入研究创新点描述
2. **关键词提取**: 自动提取专业术语进行精准搜索
3. **论文检索**: 使用 OpenAlex API 检索相关论文
4. **向量过滤**: 使用 FAISS + BGE-M3 进行相似度匹配，过滤高相关论文
5. **AI 分析**: 调用火山引擎大模型进行创新性分析
6. **结果展示**: 将分析结果返回给前端展示

## 📝 使用示例

**输入**:
```
Two similar black holes will suddenly become a big black hole when they are too close
```

**输出**:
- 创新性评分：1-10分
- 重合度分析：与已有研究的对比分析
- 改进方向：具体的改进建议
- 相关论文：5篇高相关论文列表

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
