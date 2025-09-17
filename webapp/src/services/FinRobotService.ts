// FinRobot Integration Service
interface FinRobotResponse {
  analysis: string
  sentiment: 'bullish' | 'bearish' | 'neutral'
  confidence: number
  recommendation: string
  technical_indicators: {
    rsi: number
    macd: number
    moving_averages: {
      sma_20: number
      sma_50: number
      ema_12: number
      ema_26: number
    }
  }
  price_prediction: {
    target_price: number
    time_horizon: string
    probability: number
  }
}

class FinRobotService {
  private static instance: FinRobotService
  private baseUrl = 'http://localhost:8000' // Default FinRobot API endpoint
  private isConnected = false

  static getInstance(): FinRobotService {
    if (!FinRobotService.instance) {
      FinRobotService.instance = new FinRobotService()
    }
    return FinRobotService.instance
  }

  constructor() {
    this.testConnection()
  }

  // Test connection to FinRobot service (via SuperNova Bridge)
  private async testConnection() {
    try {
      console.log('🤖 FinRobot Service: Checking SuperNova Bridge connection...')

      // Test the actual SuperNova Bridge API
      const response = await fetch(`${this.baseUrl}/health`)

      if (response.ok) {
        const data = await response.json()
        if (data.status === 'healthy' && data.architecture?.includes('finrobot')) {
          this.isConnected = true
          console.log('✅ FinRobot Service: Connected to SuperNova Bridge (Claude + FinRobot)')
          console.log(`🔧 Architecture: ${data.architecture}`)
        } else {
          this.isConnected = false
          console.log('⚠️ FinRobot Service: Bridge found but no FinRobot architecture detected')
        }
      } else {
        this.isConnected = false
        console.log('❌ FinRobot Service: SuperNova Bridge not responding')
      }
    } catch (error) {
      console.error('FinRobot connection failed:', error)
      this.isConnected = false
      console.log('🔄 FinRobot Service: Running in simulation mode (Bridge unavailable)')
    }
  }

  // Get financial analysis from FinRobot
  async getFinancialAnalysis(symbol: string, query: string): Promise<FinRobotResponse> {
    if (this.isConnected) {
      return this.callFinRobotAPI(symbol, query)
    } else {
      return this.getSimulatedAnalysis(symbol, query)
    }
  }

  // Call actual FinRobot API via SuperNova Bridge
  private async callFinRobotAPI(symbol: string, query: string): Promise<FinRobotResponse> {
    try {
      console.log('🚀 FinRobot Service: Making real API call to SuperNova Bridge...')

      // Use SuperNova bridge endpoint with portfolio value
      const response = await fetch(`${this.baseUrl}/supernova/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: `Analyze ${symbol}: ${query}`,
          portfolio_value: 10000
        })
      })

      if (!response.ok) {
        throw new Error(`SuperNova Bridge API error: ${response.status}`)
      }

      const data = await response.json()

      // Convert SuperNova response to FinRobot format
      if (data.success && data.recommendation) {
        return this.convertSuperNovaToFinRobot(data.recommendation, symbol)
      } else {
        throw new Error(data.error || 'SuperNova analysis failed')
      }
    } catch (error) {
      console.error('SuperNova Bridge API call failed:', error)
      console.log('🔄 Falling back to simulation mode...')
      return this.getSimulatedAnalysis(symbol, query)
    }
  }

  // Simulated FinRobot analysis (fallback mode)
  private async getSimulatedAnalysis(symbol: string, query: string): Promise<FinRobotResponse> {
    // Simulate API delay
    await new Promise(resolve => setTimeout(resolve, 800 + Math.random() * 400))

    const sentiments: ('bullish' | 'bearish' | 'neutral')[] = ['bullish', 'bearish', 'neutral']
    const sentiment = sentiments[Math.floor(Math.random() * sentiments.length)]

    const basePrice = 100 + Math.random() * 200
    const priceChange = sentiment === 'bullish' ?
      1 + Math.random() * 0.1 :
      sentiment === 'bearish' ?
      1 - Math.random() * 0.1 :
      1 + (Math.random() - 0.5) * 0.05

    const analysis = this.generateFinRobotAnalysis(symbol, sentiment, query)

    return {
      analysis,
      sentiment,
      confidence: 0.75 + Math.random() * 0.2,
      recommendation: this.getFinRobotRecommendation(sentiment),
      technical_indicators: {
        rsi: 30 + Math.random() * 40,
        macd: (Math.random() - 0.5) * 2,
        moving_averages: {
          sma_20: basePrice * 0.98,
          sma_50: basePrice * 0.95,
          ema_12: basePrice * 1.01,
          ema_26: basePrice * 0.99
        }
      },
      price_prediction: {
        target_price: basePrice * priceChange,
        time_horizon: '1-3 days',
        probability: 0.7 + Math.random() * 0.25
      }
    }
  }

  private generateFinRobotAnalysis(symbol: string, sentiment: string, query: string): string {
    const analyses = {
      bullish: [
        `FinRobot financial analysis indicates strong ${symbol} fundamentals with positive earnings momentum and institutional buying pressure.`,
        `Advanced FinRobot models detect bullish divergence in ${symbol} with favorable risk-adjusted returns and technical breakout patterns.`,
        `FinRobot quantitative analysis shows ${symbol} exhibiting strong relative strength with positive cash flow projections.`
      ],
      bearish: [
        `FinRobot analysis reveals concerning ${symbol} metrics with declining revenue growth and increased volatility indicators.`,
        `FinRobot risk models flag ${symbol} with bearish technical patterns and deteriorating fundamental ratios.`,
        `Advanced FinRobot algorithms detect ${symbol} weakness with institutional selling pressure and negative momentum indicators.`
      ],
      neutral: [
        `FinRobot analysis shows ${symbol} in consolidation phase with mixed signals from technical and fundamental indicators.`,
        `FinRobot models indicate ${symbol} trading within normal parameters with balanced risk-reward profile.`,
        `FinRobot quantitative analysis suggests ${symbol} in sideways trend with no clear directional bias currently.`
      ]
    }

    const sentimentAnalyses = analyses[sentiment as keyof typeof analyses] || analyses.neutral
    return sentimentAnalyses[Math.floor(Math.random() * sentimentAnalyses.length)]
  }

  private getFinRobotRecommendation(sentiment: string): string {
    const recommendations = {
      bullish: [
        'Consider accumulating on pullbacks with stop-loss below key support',
        'Scale into long positions with proper risk management',
        'Monitor for breakout confirmation before increasing exposure'
      ],
      bearish: [
        'Consider reducing exposure or taking profits on bounces',
        'Implement hedging strategies or protective stops',
        'Wait for oversold bounce before reassessing position'
      ],
      neutral: [
        'Maintain current position size and monitor for directional catalyst',
        'Consider range-trading strategy with defined support/resistance',
        'Wait for clearer technical or fundamental signals before adjusting'
      ]
    }

    const sentimentRecs = recommendations[sentiment as keyof typeof recommendations] || recommendations.neutral
    return sentimentRecs[Math.floor(Math.random() * sentimentRecs.length)]
  }

  // Convert SuperNova response format to FinRobot format
  private convertSuperNovaToFinRobot(recommendation: any, symbol: string): FinRobotResponse {
    // Extract sentiment from action
    const sentiment: 'bullish' | 'bearish' | 'neutral' =
      recommendation.action === 'BUY' ? 'bullish' :
      recommendation.action === 'SELL' ? 'bearish' : 'neutral'

    return {
      analysis: recommendation.rationale || 'SuperNova AI analysis via FinRobot',
      sentiment: sentiment,
      confidence: recommendation.confidence || 0.75,
      recommendation: `${recommendation.action} ${symbol} - ${recommendation.rationale?.substring(0, 100)}...`,
      technical_indicators: {
        rsi: 50 + (Math.random() - 0.5) * 40, // Mock RSI for now
        macd: (Math.random() - 0.5) * 2,
        moving_averages: {
          sma_20: recommendation.entry_price * 0.98 || 100,
          sma_50: recommendation.entry_price * 0.95 || 95,
          ema_12: recommendation.entry_price * 1.01 || 101,
          ema_26: recommendation.entry_price * 0.99 || 99
        }
      },
      price_prediction: {
        target_price: recommendation.target_price || recommendation.entry_price * 1.05 || 105,
        time_horizon: recommendation.holding_period || '1-3 months',
        probability: recommendation.probability_of_success || 0.7
      }
    }
  }

  // Get FinRobot service status
  getServiceStatus() {
    return {
      connected: this.isConnected,
      endpoint: this.baseUrl,
      mode: this.isConnected ? 'Live SuperNova Bridge (Claude + FinRobot)' : 'Simulation Mode',
      architecture: this.isConnected ? 'Claude → FinRobot → Claude' : 'Mock Data',
      lastCheck: new Date().toISOString()
    }
  }

  // Update FinRobot endpoint
  setEndpoint(url: string) {
    this.baseUrl = url
    this.testConnection()
  }

  // Get available FinRobot models/capabilities
  async getCapabilities() {
    if (this.isConnected) {
      try {
        const response = await fetch(`${this.baseUrl}/capabilities`)
        return await response.json()
      } catch (error) {
        console.error('Failed to get FinRobot capabilities:', error)
      }
    }

    // Return simulated capabilities (when not connected to bridge)
    return {
      models: ['FinRobot-v1', 'FinRobot-Technical', 'FinRobot-Fundamental'],
      features: [
        'Technical Analysis',
        'Fundamental Analysis',
        'Price Prediction',
        'Risk Assessment',
        'Portfolio Optimization',
        'Market Sentiment Analysis'
      ],
      supported_assets: ['Stocks', 'Crypto', 'Forex', 'Commodities', 'ETFs'],
      real_time: this.isConnected,
      simulation_mode: !this.isConnected,
      bridge_connected: this.isConnected,
      architecture: this.isConnected ? 'Claude + FinRobot + Claude' : 'Mock Data'
    }
  }
}

export default FinRobotService