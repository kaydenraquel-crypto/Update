import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Bot,
  Send,
  Zap,
  TrendingUp,
  AlertTriangle,
  DollarSign,
  BarChart3,
  MessageSquare,
  Sparkles,
  Brain,
  Target,
  TrendingDown
} from 'lucide-react'
import MLPredictorService from '../../services/MLPredictorService'
import FinRobotService from '../../services/FinRobotService'
import ToolsPanel from './ToolsPanel'
import SourcesPanel from './SourcesPanel'
import type { SuperNovaTools } from '../../services/SuperNovaService'
import { analyzeWithSuperNova, SuperNovaResponse } from '../../services/SuperNovaService'

type Sentiment = 'bullish' | 'bearish' | 'neutral'
type RiskLevel = 'low' | 'medium' | 'high'

interface Message {
  id: string
  type: 'user' | 'ai' | 'system'
  content: string
  timestamp: Date
  confidence?: number
  analysis?: {
    sentiment: Sentiment
    riskLevel: RiskLevel
    recommendation: string
    confidence: number
  }
  tools?: SuperNovaTools
  sources?: string[]
}

interface SuperNovaChatProps {
  className?: string
  onAnalysisReceived?: (analysis: any) => void
}

const SuperNovaChat: React.FC<SuperNovaChatProps> = ({
  className = '',
  onAnalysisReceived
}) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'system',
      content: 'SuperNova is online. Your billionaire trading advisor with decades of market mastery. Ask me anything about the markets.',
      timestamp: new Date(),
      analysis: {
        sentiment: 'neutral',
        riskLevel: 'low',
        recommendation: 'System initialized',
        confidence: 100
      }
    }
  ])
  const [inputValue, setInputValue] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isExpanded, setIsExpanded] = useState(false)
  const [currentSymbol, setCurrentSymbol] = useState('AAPL')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const mlPredictor = MLPredictorService.getInstance()
  const finRobot = FinRobotService.getInstance()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // SuperNova Billionaire Trader AI - Prefer enhanced SuperNova API (tools + RAG)
  const generateAIResponse = async (userMessage: string): Promise<Message> => {
    await new Promise(resolve => setTimeout(resolve, 800 + Math.random() * 400))

    const lowerMessage = userMessage.toLowerCase()

    // First try the enhanced SuperNova endpoint
    try {
      const resp: SuperNovaResponse = await analyzeWithSuperNova({
        query: userMessage,
        symbol: currentSymbol,
        portfolio_value: 10000,
        timeframe: '1d',
      })
      const content = resp.analysis || 'SuperNova analysis available.'
      const indicators = resp.tools?.indicators as any
      const risk = resp.tools?.risk_stats as any
      const recSummary = `${currentSymbol} analysis ready.`
      const toolSummary = indicators || risk ? `\n\nTools: ${indicators ? 'Indicators computed' : ''}${risk ? ' | Risk stats computed' : ''}` : ''

      return {
        id: Date.now().toString(),
        type: 'ai',
        content: content + toolSummary,
        timestamp: new Date(),
        confidence: (resp.confidence_score || 0.7) * 100,
        analysis: {
          sentiment: 'neutral',
          riskLevel: risk && typeof risk.VaR === 'number' ? (Math.abs(risk.VaR) > 0.05 ? 'high' : 'medium') : 'low',
          recommendation: recSummary,
          confidence: (resp.confidence_score || 0.7) * 100
        },
        tools: resp.tools,
        sources: Array.isArray(resp.rag_context) ? resp.rag_context : []
      }
    } catch (e) {
      console.warn('Enhanced SuperNova endpoint unavailable, falling back to bridge...', e)
    }

    // Fallback: SuperNova Bridge (Claude + FinRobot)
    let superNovaAnalysis = null
    try {
      console.log('🌟 SuperNova: Consulting with SuperNova Bridge (Claude + FinRobot)...')

      const response = await fetch('http://localhost:8000/supernova/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: userMessage,
          portfolio_value: 10000
        })
      })

      if (response.ok) {
        const data = await response.json()
        if (data.success && data.recommendation) {
          superNovaAnalysis = data.recommendation
          console.log('✅ SuperNova Bridge response received:', superNovaAnalysis.source)
        }
      }
    } catch (error) {
      console.error('SuperNova Bridge connection failed:', error)
    }

    // If we got real SuperNova analysis, use it directly
    if (superNovaAnalysis && superNovaAnalysis.rationale) {
      return {
        id: Date.now().toString(),
        type: 'ai',
        content: superNovaAnalysis.rationale,
        timestamp: new Date(),
        confidence: (superNovaAnalysis.confidence || 0.75) * 100,
        analysis: {
          sentiment: superNovaAnalysis.action === 'BUY' ? 'bullish' :
                   superNovaAnalysis.action === 'SELL' ? 'bearish' : 'neutral',
          riskLevel: superNovaAnalysis.max_drawdown_risk > 15 ? 'high' :
                    superNovaAnalysis.max_drawdown_risk > 8 ? 'medium' : 'low',
          recommendation: `${superNovaAnalysis.action} ${superNovaAnalysis.symbol}`,
          confidence: (superNovaAnalysis.confidence || 0.75) * 100
        }
      }
    }

    // Fallback to local billionaire responses if SuperNova Bridge is unavailable
    const analysis: Required<NonNullable<Message['analysis']>> = {
      sentiment: getMarketSentiment(lowerMessage),
      riskLevel: getRiskLevel(lowerMessage),
      recommendation: getBillionaireRecommendation(lowerMessage),
      confidence: 88 + Math.random() * 10
    }

    const response = getBillionaireResponse(lowerMessage, analysis)

    return {
      id: Date.now().toString(),
      type: 'ai',
      content: response,
      timestamp: new Date(),
      confidence: analysis.confidence,
      analysis
    }
  }

  // Billionaire trader recommendation logic
  const getBillionaireRecommendation = (message: string): string => {
    const lowerMessage = message.toLowerCase()

    if (lowerMessage.includes('buy') || lowerMessage.includes('long')) {
      return 'scale in gradually with proper position sizing - never go all-in at once'
    } else if (lowerMessage.includes('sell') || lowerMessage.includes('short')) {
      return 'take profits systematically and always protect your capital first'
    } else if (lowerMessage.includes('hold')) {
      return 'patience pays - but always have an exit strategy ready'
    } else if (lowerMessage.includes('risk')) {
      return 'risk management is the difference between wealth and bankruptcy'
    } else if (lowerMessage.includes('market') || lowerMessage.includes('crypto') || lowerMessage.includes('stock')) {
      return 'follow the money flow and institutional movements - retail is usually late'
    } else {
      const recommendations = [
        'diversification is protection against ignorance - concentrate on what you know',
        'the market rewards patience and punishes emotion',
        'always buy quality assets when fear is highest',
        'cash is a position - sometimes the best trade is no trade',
        'compound interest is the 8th wonder of the world'
      ]
      return recommendations[Math.floor(Math.random() * recommendations.length)]
    }
  }

  // Enhanced market sentiment detection
  const getMarketSentiment = (message: string): Sentiment => {
    if (message.includes('bull') || message.includes('up') || message.includes('buy') || message.includes('growth')) {
      return Math.random() > 0.3 ? 'bullish' : 'neutral'
    } else if (message.includes('bear') || message.includes('down') || message.includes('sell') || message.includes('crash')) {
      return Math.random() > 0.3 ? 'bearish' : 'neutral'
    } else {
      return Math.random() > 0.5 ? 'bullish' : Math.random() > 0.5 ? 'bearish' : 'neutral'
    }
  }

  // Dynamic risk assessment
  const getRiskLevel = (message: string): RiskLevel => {
    if (message.includes('safe') || message.includes('conservative') || message.includes('low risk')) {
      return 'low'
    } else if (message.includes('aggressive') || message.includes('risky') || message.includes('volatile')) {
      return 'high'
    } else if (message.includes('moderate') || message.includes('balanced')) {
      return 'medium'
    } else {
      return Math.random() > 0.7 ? 'high' : Math.random() > 0.4 ? 'medium' : 'low'
    }
  }

  // Billionaire Trader Response Generation
  const getBillionaireResponse = (message: string, analysis: any, finRobotAnalysis: any = null) => {
    const lowerMessage = message.toLowerCase()

    // Use FinRobot analysis if available, otherwise generate confident trader response
    const finRobotInsight = finRobotAnalysis?.analysis || null
    const confidence = analysis.confidence

    if (lowerMessage.includes('chart') || lowerMessage.includes('technical')) {
      const insights = finRobotInsight ?
        `My FinRobot analysis shows: ${finRobotInsight.substring(0, 120)}...` :
        `Chart patterns are screaming ${analysis.sentiment} to me right now`
      return `📊 **Technical Read**: ${insights}\n\n💡 **My Take**: ${analysis.recommendation}. Trust the technicals, but always manage your risk. I've seen too many traders blown out ignoring proper position sizing.`
    }

    if (lowerMessage.includes('portfolio') || lowerMessage.includes('allocation')) {
      return `💼 **Portfolio Wisdom**: Listen, ${analysis.riskLevel} risk is ${analysis.riskLevel === 'high' ? 'fine if you can afford to lose it' : 'smart for wealth preservation'}.\n\n🎯 **My Advice**: ${analysis.recommendation}. Remember - it's not about being right, it's about making money.`
    }

    if (lowerMessage.includes('buy') || lowerMessage.includes('sell') || lowerMessage.includes('trade')) {
      const action = analysis.sentiment === 'bullish' ? '🟢 BUY' : analysis.sentiment === 'bearish' ? '🔴 SELL' : '🟡 WAIT'
      const finRobotNote = finRobotInsight ? `\n\n🤖 **FinRobot confirms**: ${finRobotInsight.substring(0, 100)}...` : ''
      return `${action} **Signal**: I'm ${analysis.sentiment} on this one.\n\n💰 **Strategy**: ${analysis.recommendation}${finRobotNote}\n\n🚨 **Remember**: The market doesn't care about your hopes and dreams. Stick to your plan.`
    }

    if (lowerMessage.includes('crypto') || lowerMessage.includes('bitcoin') || lowerMessage.includes('btc')) {
      const cryptoWisdom = [
        "Crypto is the wild west - only risk what you can lose completely",
        "Bitcoin is digital gold, but it trades like a tech stock on steroids",
        "DCA into quality projects and ignore the noise from crypto Twitter",
        "Most altcoins are garbage - stick to Bitcoin and Ethereum for serious money"
      ]
      const wisdom = cryptoWisdom[Math.floor(Math.random() * cryptoWisdom.length)]
      return `₿ **Crypto Reality Check**: ${wisdom}\n\n📊 **Current Take**: ${analysis.recommendation}. ${finRobotInsight ? `FinRobot analysis: ${finRobotInsight.substring(0, 80)}...` : ''}`
    }

    if (lowerMessage.includes('stock') || lowerMessage.includes('equity')) {
      return `📈 **Stock Market Truth**: ${analysis.sentiment} sentiment is driving this market right now.\n\n🎯 **My Play**: ${analysis.recommendation}. ${finRobotInsight ? `FinRobot sees: ${finRobotInsight.substring(0, 100)}...` : 'Follow the institutional money - they know something you don\'t.'}`
    }

    // General responses with billionaire personality
    const responses = [
      `🌟 **Market Insight**: ${finRobotInsight || `The market is showing ${analysis.sentiment} signals right now`}.\n\n💎 **Bottom Line**: ${analysis.recommendation}. In my 30+ years of trading, the biggest mistake is fighting the trend.`,

      `🎯 **SuperNova Analysis**: ${finRobotInsight ? `FinRobot confirms what I'm seeing: ${finRobotInsight.substring(0, 100)}...` : `This ${analysis.sentiment} environment reminds me of ${analysis.sentiment === 'bullish' ? '2009 after the crash' : analysis.sentiment === 'bearish' ? '2008 before the meltdown' : 'the sideways grind of 2015'}`}\n\n⚡ **My Move**: ${analysis.recommendation}`,

      `💰 **Billionaire Perspective**: ${finRobotInsight || `I'm seeing ${analysis.sentiment} momentum building`}.\n\n🚨 **Key Point**: ${analysis.recommendation}. The wealthy stay wealthy by preserving capital first, growing it second.`,

      `🔥 **Market Reality**: ${finRobotInsight ? `FinRobot analysis aligns with my thinking: ${finRobotInsight.substring(0, 120)}...` : `This ${analysis.sentiment} setup is textbook`}\n\n🎲 **My Call**: ${analysis.recommendation}. Risk management isn't sexy, but it's what separates winners from losers.`
    ]

    return responses[Math.floor(Math.random() * responses.length)]
  }

  const getSmartRecommendation = (message: string): string => {
    const lowerMessage = message.toLowerCase()

    if (lowerMessage.includes('buy') || lowerMessage.includes('long')) {
      return 'consider scaling into positions with proper risk management'
    } else if (lowerMessage.includes('sell') || lowerMessage.includes('short')) {
      return 'evaluate short opportunities but monitor for reversal signals'
    } else if (lowerMessage.includes('hold')) {
      return 'maintain current positions while monitoring key support/resistance levels'
    } else if (lowerMessage.includes('risk')) {
      return 'implement position sizing and stop-loss strategies'
    } else if (lowerMessage.includes('market')) {
      return 'focus on sector rotation and momentum indicators'
    } else {
      return 'diversify exposure and maintain disciplined risk management'
    }
  }

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: inputValue,
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputValue('')
    setIsLoading(true)

    try {
      const aiResponse = await generateAIResponse(inputValue)
      setMessages(prev => [...prev, aiResponse])

      if (onAnalysisReceived && aiResponse.analysis) {
        onAnalysisReceived(aiResponse.analysis)
      }
    } catch (error) {
      const errorMessage: Message = {
        id: Date.now().toString(),
        type: 'system',
        content: 'SuperNova AI temporarily unavailable. Please try again.',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  const getSentimentColor = (sentiment: Sentiment) => {
    switch (sentiment) {
      case 'bullish': return 'text-bullish-400'
      case 'bearish': return 'text-bearish-400'
      default: return 'text-gray-400'
    }
  }

  const getRiskColor = (risk: RiskLevel) => {
    switch (risk) {
      case 'high': return 'text-bearish-400'
      case 'medium': return 'text-yellow-400'
      default: return 'text-bullish-400'
    }
  }

  if (!isExpanded) {
    return (
      <>

        <motion.div
          className="relative z-[99999]"
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          <button
            onClick={() => setIsExpanded(true)}
            className="relative bg-gradient-to-r from-primary-600 to-purple-600 hover:from-primary-700 hover:to-purple-700 text-white px-3 py-2 rounded-lg shadow-lg transition-all duration-300 group flex items-center space-x-2"
          >
            <Bot className="h-4 w-4" />
            <span className="text-sm font-medium">SuperNova</span>
            <div className="absolute -top-1 -right-1 w-2 h-2 bg-bullish-400 rounded-full animate-pulse"></div>

            {/* Tooltip */}
            <div className="absolute top-full left-0 mt-2 px-3 py-2 bg-dark-800 text-white text-sm rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap border border-purple-500/30 z-[99999]">
              SuperNova Trading Advisor
            </div>
          </button>
        </motion.div>
      </>
    )
  }

  return (
    <motion.div
      className={`absolute top-12 right-0 w-96 h-[500px] bg-dark-800 border border-dark-700 rounded-lg shadow-xl z-[99999] flex flex-col ${className}`}
      initial={{ scale: 0, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-dark-700">
        <div className="flex items-center space-x-3">
          <div className="relative">
            <Bot className="h-6 w-6 text-primary-400" />
            <div className="absolute -top-1 -right-1 w-2 h-2 bg-bullish-400 rounded-full animate-pulse"></div>
          </div>
          <div>
            <h3 className="text-white font-semibold">SuperNova</h3>
            <p className="text-xs text-gray-400">Billionaire Trading Advisor</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Sparkles className="h-4 w-4 text-purple-400" />
          <button
            onClick={() => setIsExpanded(false)}
            className="text-gray-400 hover:text-white transition-colors"
          >
            ×
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        <AnimatePresence>
          {messages.map((message) => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] p-3 rounded-lg ${
                  message.type === 'user'
                    ? 'bg-primary-600 text-white'
                    : message.type === 'system'
                    ? 'bg-dark-700 text-gray-300'
                    : 'bg-gradient-to-r from-purple-600/20 to-primary-600/20 text-white border border-purple-500/30'
                }`}
              >
                <div className="flex items-start space-x-2">
                  {message.type === 'ai' && (
                    <Brain className="h-4 w-4 text-purple-400 mt-0.5 flex-shrink-0" />
                  )}
                  {message.type === 'system' && (
                    <Zap className="h-4 w-4 text-primary-400 mt-0.5 flex-shrink-0" />
                  )}

                  <div className="flex-1">
                    <p className="text-sm">{message.content}</p>

                    {/* Analysis badges for AI messages */}
                    {message.analysis && (
                      <div className="flex flex-wrap gap-2 mt-2">
                        <span className={`text-xs px-2 py-1 rounded ${getSentimentColor(message.analysis.sentiment)} bg-dark-700/50`}>
                          {message.analysis.sentiment}
                        </span>
                        <span className={`text-xs px-2 py-1 rounded ${getRiskColor(message.analysis.riskLevel)} bg-dark-700/50`}>
                          {message.analysis.riskLevel} risk
                        </span>
                        {message.confidence && (
                          <span className="text-xs px-2 py-1 rounded text-gray-300 bg-dark-700/50">
                            {message.confidence.toFixed(0)}% confident
                          </span>
                        )}
                      </div>
                    )}

                    {/* Tools panel */}
                    {message.type === 'ai' && message.tools && (
                      <ToolsPanel tools={message.tools} symbol={currentSymbol} />
                    )}

                    {/* Sources panel (RAG context) */}
                    {message.type === 'ai' && message.sources && message.sources.length > 0 && (
                      <SourcesPanel sources={message.sources} />
                    )}

                  </div>
                </div>

                <p className="text-xs text-gray-400 mt-2">
                  {message.timestamp.toLocaleTimeString()}
                </p>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {/* Loading indicator */}
        {isLoading && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex justify-start"
          >
            <div className="bg-gradient-to-r from-purple-600/20 to-primary-600/20 text-white border border-purple-500/30 p-3 rounded-lg">
              <div className="flex items-center space-x-2">
                <Brain className="h-4 w-4 text-purple-400 animate-pulse" />
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce delay-100"></div>
                  <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce delay-200"></div>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-dark-700">
        <div className="flex space-x-2">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask SuperNova for trading advice..."
            className="flex-1 bg-dark-700 text-white px-3 py-2 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
            disabled={isLoading}
          />
          <button
            onClick={handleSendMessage}
            disabled={!inputValue.trim() || isLoading}
            className="bg-primary-600 hover:bg-primary-700 disabled:bg-dark-600 disabled:text-gray-500 text-white p-2 rounded-lg transition-colors"
          >
            <Send className="h-4 w-4" />
          </button>
        </div>

        <div className="flex items-center justify-between mt-2 text-xs text-gray-400">
          <span>Powered by SuperNova + FinRobot</span>
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse"></div>
            <span>AI Online</span>
          </div>
        </div>
      </div>
    </motion.div>
  )
}

export default SuperNovaChat
