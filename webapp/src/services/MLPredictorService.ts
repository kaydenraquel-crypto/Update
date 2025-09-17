// ML Price Prediction Service - Simulates PyTorch model predictions
interface PredictionData {
  timestamp: number
  predictedPrice: number
  confidence: number
  direction: 'bullish' | 'bearish' | 'neutral'
  horizon: '5m' | '15m' | '1h' | '4h' | '1d'
  features: {
    rsi: number
    macd: number
    bb_position: number
    volume_ratio: number
    volatility: number
  }
}

interface ModelMetrics {
  accuracy: number
  precision: number
  recall: number
  f1Score: number
  lastTrained: Date
  predictionsToday: number
}

class MLPredictorService {
  private static instance: MLPredictorService
  private predictions: Map<string, PredictionData[]> = new Map()
  private modelMetrics: ModelMetrics
  private isModelLoaded = false
  private predictionInterval: NodeJS.Timeout | null = null

  constructor() {
    this.modelMetrics = {
      accuracy: 0.742,
      precision: 0.785,
      recall: 0.698,
      f1Score: 0.739,
      lastTrained: new Date(Date.now() - 24 * 60 * 60 * 1000), // 24 hours ago
      predictionsToday: 0
    }
    this.initializeModel()
  }

  static getInstance(): MLPredictorService {
    if (!MLPredictorService.instance) {
      MLPredictorService.instance = new MLPredictorService()
    }
    return MLPredictorService.instance
  }

  // Initialize the ML model (simulated)
  private async initializeModel() {
    // Simulate model loading time
    await new Promise(resolve => setTimeout(resolve, 2000))
    this.isModelLoaded = true
    console.log('🧠 PyTorch ML Model Loaded - Price Prediction Engine Online')
  }

  // Generate technical features for prediction
  private calculateTechnicalFeatures(priceData: any[]): any {
    if (priceData.length < 20) {
      return {
        rsi: 50,
        macd: 0,
        bb_position: 0.5,
        volume_ratio: 1,
        volatility: 0.02
      }
    }

    const closes = priceData.map(d => d.close)
    const volumes = priceData.map(d => d.volume || 1000000)

    // RSI calculation (14-period)
    const rsi = this.calculateRSI(closes, 14)

    // MACD calculation
    const macd = this.calculateMACD(closes)

    // Bollinger Bands position
    const bb_position = this.calculateBBPosition(closes, 20, 2)

    // Volume ratio (current vs average)
    const avgVolume = volumes.slice(-20).reduce((a, b) => a + b, 0) / 20
    const volume_ratio = volumes[volumes.length - 1] / avgVolume

    // Volatility (20-period standard deviation)
    const volatility = this.calculateVolatility(closes, 20)

    return {
      rsi: rsi || 50,
      macd: macd || 0,
      bb_position: bb_position || 0.5,
      volume_ratio: volume_ratio || 1,
      volatility: volatility || 0.02
    }
  }

  // RSI calculation
  private calculateRSI(closes: number[], period: number = 14): number {
    if (closes.length < period + 1) return 50

    const gains: number[] = []
    const losses: number[] = []

    for (let i = 1; i < closes.length; i++) {
      const change = closes[i] - closes[i - 1]
      gains.push(change > 0 ? change : 0)
      losses.push(change < 0 ? Math.abs(change) : 0)
    }

    const avgGain = gains.slice(-period).reduce((a, b) => a + b, 0) / period
    const avgLoss = losses.slice(-period).reduce((a, b) => a + b, 0) / period

    if (avgLoss === 0) return 100
    const rs = avgGain / avgLoss
    return 100 - (100 / (1 + rs))
  }

  // MACD calculation
  private calculateMACD(closes: number[]): number {
    if (closes.length < 26) return 0

    const ema12 = this.calculateEMA(closes, 12)
    const ema26 = this.calculateEMA(closes, 26)
    return ema12 - ema26
  }

  // EMA calculation
  private calculateEMA(prices: number[], period: number): number {
    const multiplier = 2 / (period + 1)
    let ema = prices[0]

    for (let i = 1; i < prices.length; i++) {
      ema = (prices[i] * multiplier) + (ema * (1 - multiplier))
    }

    return ema
  }

  // Bollinger Bands position
  private calculateBBPosition(closes: number[], period: number, stdDev: number): number {
    if (closes.length < period) return 0.5

    const recentCloses = closes.slice(-period)
    const sma = recentCloses.reduce((a, b) => a + b, 0) / period
    const variance = recentCloses.reduce((acc, close) => acc + Math.pow(close - sma, 2), 0) / period
    const standardDev = Math.sqrt(variance)

    const upperBand = sma + (standardDev * stdDev)
    const lowerBand = sma - (standardDev * stdDev)
    const currentPrice = closes[closes.length - 1]

    return (currentPrice - lowerBand) / (upperBand - lowerBand)
  }

  // Volatility calculation
  private calculateVolatility(closes: number[], period: number): number {
    if (closes.length < period) return 0.02

    const returns = []
    for (let i = 1; i < closes.length; i++) {
      returns.push((closes[i] - closes[i - 1]) / closes[i - 1])
    }

    const recentReturns = returns.slice(-period)
    const meanReturn = recentReturns.reduce((a, b) => a + b, 0) / period
    const variance = recentReturns.reduce((acc, ret) => acc + Math.pow(ret - meanReturn, 2), 0) / period

    return Math.sqrt(variance)
  }

  // Generate price prediction using ML model (simulated)
  async generatePrediction(
    symbol: string,
    currentPrice: number,
    historicalData: any[],
    horizon: '5m' | '15m' | '1h' | '4h' | '1d' = '1h'
  ): Promise<PredictionData> {
    if (!this.isModelLoaded) {
      await this.initializeModel()
    }

    // Calculate technical features
    const features = this.calculateTechnicalFeatures(historicalData)

    // Simulate ML model prediction logic
    const baseConfidence = 0.65 + Math.random() * 0.25 // 65-90% confidence

    // Feature-based price prediction
    let priceMultiplier = 1
    let directionScore = 0

    // RSI influence
    if (features.rsi > 70) {
      directionScore -= 0.3 // Overbought
      priceMultiplier *= 0.995
    } else if (features.rsi < 30) {
      directionScore += 0.3 // Oversold
      priceMultiplier *= 1.005
    }

    // MACD influence
    if (features.macd > 0) {
      directionScore += 0.2
      priceMultiplier *= 1.003
    } else {
      directionScore -= 0.2
      priceMultiplier *= 0.997
    }

    // Bollinger Bands influence
    if (features.bb_position > 0.8) {
      directionScore -= 0.25
      priceMultiplier *= 0.996
    } else if (features.bb_position < 0.2) {
      directionScore += 0.25
      priceMultiplier *= 1.004
    }

    // Volume influence
    if (features.volume_ratio > 1.5) {
      priceMultiplier *= (1 + (directionScore * 0.001))
    }

    // Volatility adjustment
    const volatilityAdjustment = features.volatility * (Math.random() - 0.5) * 2
    priceMultiplier *= (1 + volatilityAdjustment)

    // Time horizon adjustments
    const horizonMultipliers = {
      '5m': 1 + (Math.random() - 0.5) * 0.005,
      '15m': 1 + (Math.random() - 0.5) * 0.01,
      '1h': 1 + (Math.random() - 0.5) * 0.02,
      '4h': 1 + (Math.random() - 0.5) * 0.05,
      '1d': 1 + (Math.random() - 0.5) * 0.1
    }

    priceMultiplier *= horizonMultipliers[horizon]

    const predictedPrice = currentPrice * priceMultiplier
    const direction = directionScore > 0.1 ? 'bullish' : directionScore < -0.1 ? 'bearish' : 'neutral'

    // Confidence adjustments based on market conditions
    let confidence = baseConfidence
    if (features.volatility > 0.05) confidence *= 0.8 // High volatility reduces confidence
    if (Math.abs(features.rsi - 50) > 20) confidence *= 0.9 // Extreme RSI reduces confidence
    if (features.volume_ratio < 0.5) confidence *= 0.85 // Low volume reduces confidence

    const prediction: PredictionData = {
      timestamp: Date.now(),
      predictedPrice: Math.max(0.01, predictedPrice),
      confidence: Math.min(0.95, Math.max(0.45, confidence)),
      direction,
      horizon,
      features
    }

    // Store prediction
    if (!this.predictions.has(symbol)) {
      this.predictions.set(symbol, [])
    }

    const symbolPredictions = this.predictions.get(symbol)!
    symbolPredictions.push(prediction)

    // Keep only last 100 predictions per symbol
    if (symbolPredictions.length > 100) {
      symbolPredictions.shift()
    }

    this.modelMetrics.predictionsToday++

    return prediction
  }

  // Get recent predictions for a symbol
  getPredictions(symbol: string, limit: number = 10): PredictionData[] {
    const predictions = this.predictions.get(symbol) || []
    return predictions.slice(-limit)
  }

  // Get model performance metrics
  getModelMetrics(): ModelMetrics {
    return { ...this.modelMetrics }
  }

  // Get prediction accuracy for backtesting
  calculateAccuracy(symbol: string, actualPrices: { timestamp: number, price: number }[]): number {
    const predictions = this.predictions.get(symbol) || []
    if (predictions.length === 0) return 0

    let correctPredictions = 0
    let totalPredictions = 0

    predictions.forEach(prediction => {
      const actualPrice = actualPrices.find(ap =>
        Math.abs(ap.timestamp - prediction.timestamp) < 300000 // 5 minutes tolerance
      )

      if (actualPrice) {
        const predictedDirection = prediction.predictedPrice > actualPrice.price ? 'up' : 'down'
        const actualDirection = prediction.direction === 'bullish' ? 'up' : 'down'

        if (predictedDirection === actualDirection) {
          correctPredictions++
        }
        totalPredictions++
      }
    })

    return totalPredictions > 0 ? correctPredictions / totalPredictions : 0
  }

  // Start continuous prediction updates
  startContinuousPredictions(symbol: string, callback: (prediction: PredictionData) => void) {
    if (this.predictionInterval) {
      clearInterval(this.predictionInterval)
    }

    this.predictionInterval = setInterval(async () => {
      try {
        // This would typically get real market data
        const mockHistoricalData = this.generateMockHistoricalData()
        const currentPrice = mockHistoricalData[mockHistoricalData.length - 1].close

        const prediction = await this.generatePrediction(symbol, currentPrice, mockHistoricalData)
        callback(prediction)
      } catch (error) {
        console.error('Prediction error:', error)
      }
    }, 30000) // Update every 30 seconds
  }

  // Stop continuous predictions
  stopContinuousPredictions() {
    if (this.predictionInterval) {
      clearInterval(this.predictionInterval)
      this.predictionInterval = null
    }
  }

  // Generate mock historical data for testing
  private generateMockHistoricalData(): any[] {
    const data = []
    let price = 150 + Math.random() * 50
    const now = Date.now()

    for (let i = 100; i >= 0; i--) {
      const timestamp = now - (i * 60 * 1000) // 1-minute intervals

      const change = (Math.random() - 0.5) * 4
      price = Math.max(1, price + change)

      const open = price
      const close = price + (Math.random() - 0.5) * 2
      const high = Math.max(open, close) + Math.random() * 1
      const low = Math.min(open, close) - Math.random() * 1
      const volume = Math.floor(Math.random() * 1000000)

      data.push({ timestamp, open, high, low, close, volume })
      price = close
    }

    return data
  }

  // Get prediction signals for trading
  getTradingSignals(symbol: string): {
    signal: 'BUY' | 'SELL' | 'HOLD'
    strength: number
    reasons: string[]
  } {
    const recentPredictions = this.getPredictions(symbol, 5)
    if (recentPredictions.length === 0) {
      return { signal: 'HOLD', strength: 0, reasons: ['No predictions available'] }
    }

    const latest = recentPredictions[recentPredictions.length - 1]
    const reasons: string[] = []
    let signal: 'BUY' | 'SELL' | 'HOLD' = 'HOLD'
    let strength = 0

    // Analyze prediction confidence and direction
    if (latest.confidence > 0.7) {
      if (latest.direction === 'bullish') {
        signal = 'BUY'
        strength = latest.confidence
        reasons.push(`High confidence bullish prediction (${(latest.confidence * 100).toFixed(1)}%)`)
      } else if (latest.direction === 'bearish') {
        signal = 'SELL'
        strength = latest.confidence
        reasons.push(`High confidence bearish prediction (${(latest.confidence * 100).toFixed(1)}%)`)
      }
    }

    // Technical analysis factors
    if (latest.features.rsi < 30) {
      reasons.push('RSI oversold condition')
      if (signal !== 'SELL') strength += 0.1
    } else if (latest.features.rsi > 70) {
      reasons.push('RSI overbought condition')
      if (signal !== 'BUY') strength += 0.1
    }

    if (latest.features.macd > 0) {
      reasons.push('MACD positive momentum')
    }

    if (latest.features.volume_ratio > 1.5) {
      reasons.push('High volume confirmation')
      strength += 0.05
    }

    return {
      signal,
      strength: Math.min(1, strength),
      reasons
    }
  }
}

export default MLPredictorService