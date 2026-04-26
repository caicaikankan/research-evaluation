import { useState } from 'react'
import { Lightbulb, Search, Loader2 } from 'lucide-react'
import './App.css'

function App() {
  const [language, setLanguage] = useState('zh') // zh | en
  const [inputText, setInputText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [result, setResult] = useState(null)

  // 语言配置
  const lang = {
    zh: {
      title: '你的研究有',
      highlight: '创新性',
      titleEnd: '吗？',
      subtitle: '利用 AI 深度推理，即时在数百万篇学术论文中验证你的创新点。',
      placeholder: '在此描述你的研究想法、方法论或具体创新点…例如：\'一种用于Transformer模型的新型注意力机制，利用稀疏矩阵将计算复杂度降低40%…\'',
      button: '检查创新性',
      score: '创新性评分',
      overlap: '与已有研究重合度分析',
      improvement: '改进方向',
      papers: '相关论文列表',
    },
    en: {
      title: 'Is your research',
      highlight: 'innovative',
      titleEnd: '?',
      subtitle: 'Using AI deep reasoning, instantly validate your innovation among millions of academic papers.',
      placeholder: 'Describe your research idea, methodology or specific innovation here... For example: \'A novel attention mechanism for Transformer models that reduces computational complexity by 40% using sparse matrices...\'',
      button: 'Check Innovation',
      score: 'Innovation Score',
      overlap: 'Overlap Analysis with Existing Research',
      improvement: 'Improvement Directions',
      papers: 'Related Papers',
    }
  }

  // 切换语言
  const toggleLanguage = () => {
    setLanguage(language === 'zh' ? 'en' : 'zh')
  }

  // 提交检查
  const handleSubmit = async () => {
    if (!inputText.trim()) return
    
    setIsLoading(true)
    setResult(null)

    try {
      const response = await fetch('http://localhost:8000/api/check-innovation', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: inputText }),
      })

      if (!response.ok) {
        throw new Error('Failed to fetch')
      }

      const data = await response.json()
      setResult(data)
    } catch (error) {
      console.error('Error:', error)
      alert(language === 'zh' ? '检查失败，请稍后重试' : 'Check failed, please try again later')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* 顶部导航 */}
      <header className="w-full py-4 px-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          {/* 紫色灯泡图标 */}
          <div className="w-10 h-10 bg-primary rounded-xl flex items-center justify-center">
            <Lightbulb className="w-6 h-6 text-white" />
          </div>
          {/* Logo */}
          <span className="text-xl font-bold text-gray-900">NovoScan</span>
        </div>
        
        {/* 语言切换 */}
        <div className="flex items-center bg-gray-200 rounded-full p-1">
          <button
            onClick={toggleLanguage}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-200 ${
              language === 'en'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            EN
          </button>
          <button
            onClick={toggleLanguage}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all duration-200 ${
              language === 'zh'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            中文
          </button>
        </div>
      </header>

      {/* 主内容区 */}
      <main className="flex-1 flex flex-col items-center justify-center px-6 pb-12">
        {/* 标题区域 */}
        <div className="text-center mb-10 max-w-2xl">
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4 leading-tight">
            {lang[language].title} <span className="text-primary">{lang[language].highlight}</span>{lang[language].titleEnd}
          </h1>
          <p className="text-lg text-gray-600">{lang[language].subtitle}</p>
        </div>

        {/* 输入区域 */}
        <div className="w-full max-w-2xl bg-white rounded-2xl shadow-lg p-6">
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder={lang[language].placeholder}
            className="w-full h-40 p-4 border-none resize-none text-gray-700 placeholder-gray-400 focus:outline-none bg-transparent"
            rows={5}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && e.ctrlKey) {
                handleSubmit()
              }
            }}
          />
          
          {/* 提交按钮 */}
          <div className="flex justify-end">
            <button
              onClick={handleSubmit}
              disabled={isLoading || !inputText.trim()}
              className="flex items-center gap-2 px-6 py-3 bg-primary hover:bg-primaryHover text-white font-medium rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed hover:shadow-lg hover:shadow-primary/30"
            >
              {isLoading ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>{language === 'zh' ? '检查中...' : 'Checking...'}</span>
                </>
              ) : (
                <>
                  <Search className="w-5 h-5" />
                  <span>{lang[language].button}</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* 结果展示区域 */}
        {result && (
          <div className="w-full max-w-2xl mt-8 bg-white rounded-2xl shadow-lg p-6">
            {/* 创新性评分 */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{lang[language].score}</h3>
              <div className="flex items-center gap-3">
                <div className="w-24 h-24 bg-primary/10 rounded-2xl flex items-center justify-center">
                  <span className="text-4xl font-bold text-primary">{result.innovation_score}</span>
                </div>
                <div className="flex-1">
                  <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-primary rounded-full transition-all duration-500"
                      style={{ width: `${result.innovation_score * 10}%` }}
                    />
                  </div>
                </div>
              </div>
            </div>

            {/* 重合度分析 */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{lang[language].overlap}</h3>
              <p className="text-gray-600 leading-relaxed">{result.overlap_analysis}</p>
            </div>

            {/* 改进方向 */}
            <div className="mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{lang[language].improvement}</h3>
              <ul className="text-gray-600 space-y-2">
                {result.improvement_directions.map((item, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="text-primary mt-1">{index + 1}.</span>
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* 相关论文 */}
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">{lang[language].papers}</h3>
              <div className="space-y-3">
                {result.related_papers.map((paper, index) => (
                  <a
                    key={index}
                    href={paper.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="block p-4 bg-gray-50 rounded-xl hover:bg-gray-100 transition-colors duration-200 group"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h4 className="font-medium text-gray-900 group-hover:text-primary transition-colors">{paper.title}</h4>
                        <p className="text-sm text-gray-500 mt-1">{paper.year}</p>
                        <p className="text-sm text-gray-600 mt-2 line-clamp-2">{paper.abstract}</p>
                      </div>
                    </div>
                  </a>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
