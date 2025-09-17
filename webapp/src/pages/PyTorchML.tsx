import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Brain,
  TrendingUp,
  TrendingDown,
  Activity,
  Target,
  Zap,
  AlertTriangle,
  RefreshCw,
  BarChart3,
  PieChart,
  LineChart,
  Settings,
  Play,
  Pause,
  ChevronRight,
  Info,
  Cpu
} from 'lucide-react'
import MLPredictorService from '../services/MLPredictorService'

type Horizon = '5m' | '15m' | '1h' | '4h' | '1d'
type Direction = 'bullish' | 'bearish' | 'neutral'

interface MLPrediction {
  symbol: string
  prediction: number
  confidence: number
  direction: Direction
  timeframe: Horizon
  modelType: string
  features: {
    rsi: number
    macd: number
    bb_position: number
    volume_ratio: number
    volatility: number
  }
  accuracy: number
  volatility: number
  timestamp: Date
}

const PyTorchML: React.FC = () => {
  const [predictions, setPredictions] = useState<MLPrediction[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [autoRefresh, setAutoRefresh] = useState(false)
  const [selectedTimeframe, setSelectedTimeframe] = useState<Horizon>('15m')
  const [selectedAsset, setSelectedAsset] = useState('BTC-USD')
  const [focusMode, setFocusMode] = useState(false)
  const [isRealTime, setIsRealTime] = useState(false)
  const [modelStatus, setModelStatus] = useState('MOCK') // 'MOCK' | 'REAL' | 'LOADING'
  const [customTicker, setCustomTicker] = useState('')
  const [showCustomInput, setShowCustomInput] = useState(false)
  const [userAssets, setUserAssets] = useState<string[]>([])
  const [modelPerformance, setModelPerformance] = useState({
    accuracy: 0,
    totalPredictions: 0,
    successRate: 0,
    avgConfidence: 0
  })

  const mlPredictor = MLPredictorService.getInstance()
  const defaultSymbols = ['BTC-USD', 'ETH-USD', 'AAPL', 'TSLA', 'GOOGL', 'AMZN', 'NVDA', 'SPY', 'DOGE-USD', 'SHIB-USD', 'PEPE-USD', 'WIF-USD']
  const symbols = [...defaultSymbols, ...userAssets]
  const timeframes: Horizon[] = ['5m', '15m', '1h', '4h', '1d']

  useEffect(() => {
    if (focusMode) {
      generateFocusedPrediction()
    } else {
      generateAllPredictions()
    }
  }, [selectedTimeframe, selectedAsset, focusMode])

  useEffect(() => {
    let interval: NodeJS.Timeout
    if (autoRefresh || isRealTime) {
      const refreshRate = isRealTime ? 5000 : 30000 // Real-time: 5s, Auto: 30s
      interval = setInterval(() => {
        if (focusMode) {
          generateFocusedPrediction()
        } else {
          generateAllPredictions()
        }
      }, refreshRate)
    }
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [autoRefresh, isRealTime, selectedTimeframe, selectedAsset, focusMode])

  const generateAllPredictions = async () => {
    setIsLoading(true)
    const newPredictions: MLPrediction[] = []
    const targetSymbols = focusMode ? [selectedAsset] : symbols.slice(0, 8) // Focus on selected or show 8 symbols

    try {
      for (const symbol of targetSymbols) {
        // Generate mock historical data for ML prediction
        const historicalData = Array.from({ length: 100 }, (_, i) => ({
          timestamp: new Date(Date.now() - (100 - i) * 15 * 60 * 1000),
          open: 100 + Math.random() * 50,
          high: 105 + Math.random() * 60,
          low: 95 + Math.random() * 40,
          close: 100 + Math.random() * 50,
          volume: Math.random() * 1000000
        }))

        const currentPrice = historicalData[historicalData.length - 1].close
        const prediction = await mlPredictor.generatePrediction(symbol, currentPrice, historicalData, selectedTimeframe)

        newPredictions.push({
          symbol,
          prediction: prediction.predictedPrice,
          confidence: prediction.confidence,
          direction: prediction.direction,
          timeframe: selectedTimeframe,
          modelType: modelStatus === 'REAL' ? 'PyTorch LSTM' : 'Mock Simulator',
          features: prediction.features,
          accuracy: 78.5 + Math.random() * 15, // Mock accuracy 78-93%
          volatility: prediction.features.volatility,
          timestamp: new Date()
        })
      }

      setPredictions(newPredictions)

      // Update model performance metrics
      const totalConfidence = newPredictions.reduce((sum, p) => sum + p.confidence, 0)
      const avgAccuracy = newPredictions.reduce((sum, p) => sum + p.accuracy, 0) / newPredictions.length

      setModelPerformance({
        accuracy: avgAccuracy,
        totalPredictions: newPredictions.length,
        successRate: Math.random() * 20 + 70, // Mock success rate 70-90%
        avgConfidence: totalConfidence / newPredictions.length
      })

    } catch (error) {
      console.error('Error generating ML predictions:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const generateFocusedPrediction = async () => {
    setIsLoading(true)

    try {
      // Generate more detailed historical data for focused prediction
      const historicalData = Array.from({ length: 200 }, (_, i) => ({
        timestamp: new Date(Date.now() - (200 - i) * 15 * 60 * 1000),
        open: 100 + Math.random() * 50,
        high: 105 + Math.random() * 60,
        low: 95 + Math.random() * 40,
        close: 100 + Math.random() * 50,
        volume: Math.random() * 1000000
      }))

      const currentPrice = historicalData[historicalData.length - 1].close
      const prediction = await mlPredictor.generatePrediction(selectedAsset, currentPrice, historicalData, selectedTimeframe)

      const focusedPrediction: MLPrediction = {
        symbol: selectedAsset,
        prediction: prediction.predictedPrice,
        confidence: prediction.confidence,
        direction: prediction.direction,
        timeframe: selectedTimeframe,
        modelType: modelStatus === 'REAL' ? 'PyTorch LSTM' : 'Mock Simulator',
        features: prediction.features,
        accuracy: 78.5 + Math.random() * 15,
        volatility: prediction.features.volatility,
        timestamp: new Date()
      }

      setPredictions([focusedPrediction])

      setModelPerformance({
        accuracy: focusedPrediction.accuracy,
        totalPredictions: 1,
        successRate: Math.random() * 20 + 70,
        avgConfidence: focusedPrediction.confidence * 100
      })

    } catch (error) {
      console.error('Error generating focused prediction:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const addCustomAsset = () => {
    if (customTicker.trim() && !symbols.includes(customTicker.toUpperCase())) {
      const newAsset = customTicker.toUpperCase()
      setUserAssets(prev => [...prev, newAsset])
      setSelectedAsset(newAsset)
      setCustomTicker('')
      setShowCustomInput(false)

      // Generate prediction for new asset immediately
      if (focusMode) {
        generateFocusedPrediction()
      } else {
        generateAllPredictions()
      }
    }
  }

  const removeAsset = (asset: string) => {
    if (!defaultSymbols.includes(asset)) {
      setUserAssets(prev => prev.filter(a => a !== asset))
      if (selectedAsset === asset) {
        setSelectedAsset(defaultSymbols[0])
      }
    }
  }

  const validateTicker = (ticker: string) => {
    // Basic validation - alphanumeric with optional dash
    return /^[A-Z0-9-]+$/.test(ticker.toUpperCase())
  }

  const getPredictionColor = (direction: string) => {
    switch (direction) {
      case 'bullish': return 'text-green-400'
      case 'bearish': return 'text-red-400'
      default: return 'text-yellow-400'
    }
  }

  const getPredictionIcon = (direction: string) => {
    switch (direction) {
      case 'bullish': return TrendingUp
      case 'bearish': return TrendingDown
      default: return Activity
    }
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'bg-green-500'
    if (confidence >= 0.6) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  return (
    <div className="min-h-screen bg-dark-900 text-white pt-6 pb-6 pl-6 pr-0">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-purple-600 rounded-lg">
              <Brain className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">PyTorch ML Predictions</h1>
              <div className="flex items-center space-x-3">
                <p className="text-gray-400">Advanced machine learning market analysis</p>
                <div className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${
                  modelStatus === 'REAL' ? 'bg-green-600/20 text-green-400' :
                  modelStatus === 'LOADING' ? 'bg-yellow-600/20 text-yellow-400' :
                  'bg-gray-600/20 text-gray-400'
                }`}>
                  <div className={`w-2 h-2 rounded-full mr-1 ${
                    modelStatus === 'REAL' ? 'bg-green-400' :
                    modelStatus === 'LOADING' ? 'bg-yellow-400' :
                    'bg-gray-400'
                  }`} />
                  {modelStatus} MODE
                </div>
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            {/* Asset Selector with Custom Input */}
            <div className="relative">
              {showCustomInput ? (
                <div className="flex items-center space-x-2">
                  <input
                    type="text"
                    value={customTicker}
                    onChange={(e) => setCustomTicker(e.target.value.toUpperCase())}
                    onKeyPress={(e) => e.key === 'Enter' && addCustomAsset()}
                    placeholder="Enter ticker (e.g., AAPL)"
                    className="bg-dark-800 border border-purple-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-purple-600 w-48"
                    autoFocus
                  />
                  <button
                    onClick={addCustomAsset}
                    disabled={!customTicker.trim() || !validateTicker(customTicker)}
                    className="bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed px-3 py-2 rounded-lg text-white transition-colors"
                  >
                    ✓
                  </button>
                  <button
                    onClick={() => {
                      setShowCustomInput(false)
                      setCustomTicker('')
                    }}
                    className="bg-gray-600 hover:bg-gray-700 px-3 py-2 rounded-lg text-white transition-colors"
                  >
                    ✕
                  </button>
                </div>
              ) : (
                <div className="flex items-center space-x-2">
                  <select
                    value={selectedAsset}
                    onChange={(e) => {
                      if (e.target.value === '__ADD_CUSTOM__') {
                        setShowCustomInput(true)
                      } else {
                        setSelectedAsset(e.target.value)
                      }
                    }}
                    className="bg-dark-800 border border-dark-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-purple-600"
                  >
                    {defaultSymbols.map(symbol => (
                      <option key={symbol} value={symbol}>{symbol}</option>
                    ))}
                    {userAssets.length > 0 && (
                      <optgroup label="Custom Assets">
                        {userAssets.map(asset => (
                          <option key={asset} value={asset}>{asset}</option>
                        ))}
                      </optgroup>
                    )}
                    <option value="__ADD_CUSTOM__">+ Add Custom Ticker</option>
                  </select>

                  {/* Remove Custom Asset Button */}
                  {userAssets.includes(selectedAsset) && (
                    <button
                      onClick={() => removeAsset(selectedAsset)}
                      className="bg-red-600 hover:bg-red-700 px-2 py-2 rounded-lg text-white transition-colors text-sm"
                      title="Remove custom asset"
                    >
                      🗑️
                    </button>
                  )}
                </div>
              )}
            </div>

            {/* Timeframe Selector */}
            <select
              value={selectedTimeframe}
              onChange={(e) => setSelectedTimeframe(e.target.value as Horizon)}
              className="bg-dark-800 border border-dark-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-purple-600"
            >
              {timeframes.map(tf => (
                <option key={tf} value={tf}>{tf}</option>
              ))}
            </select>

            {/* Focus Mode Toggle */}
            <button
              onClick={() => setFocusMode(!focusMode)}
              className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                focusMode
                  ? 'bg-blue-600 hover:bg-blue-700'
                  : 'bg-dark-700 hover:bg-dark-600'
              }`}
            >
              <Target className="h-4 w-4" />
              <span>{focusMode ? 'Focus' : 'Grid'}</span>
            </button>

            {/* Real-time Toggle */}
            <button
              onClick={() => setIsRealTime(!isRealTime)}
              className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                isRealTime
                  ? 'bg-red-600 hover:bg-red-700'
                  : 'bg-dark-700 hover:bg-dark-600'
              }`}
            >
              <Zap className="h-4 w-4" />
              <span>{isRealTime ? 'Live' : 'Static'}</span>
            </button>

            {/* Auto Refresh Toggle */}
            <button
              onClick={() => setAutoRefresh(!autoRefresh)}
              className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                autoRefresh
                  ? 'bg-green-600 hover:bg-green-700'
                  : 'bg-dark-700 hover:bg-dark-600'
              }`}
            >
              {autoRefresh ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
              <span>Auto</span>
            </button>

            {/* Manual Refresh */}
            <button
              onClick={() => focusMode ? generateFocusedPrediction() : generateAllPredictions()}
              disabled={isLoading}
              className="flex items-center space-x-2 bg-purple-600 hover:bg-purple-700 disabled:bg-dark-700 px-3 py-2 rounded-lg transition-colors"
            >
              <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Custom Assets Display */}
        {userAssets.length > 0 && (
          <div className="mb-6">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-medium text-gray-300">Custom Assets ({userAssets.length})</h3>
              <button
                onClick={() => setUserAssets([])}
                className="text-xs text-red-400 hover:text-red-300 transition-colors"
              >
                Clear All
              </button>
            </div>
            <div className="flex flex-wrap gap-2">
              {userAssets.map(asset => (
                <div
                  key={asset}
                  className={`flex items-center space-x-2 px-3 py-1 rounded-lg border transition-colors cursor-pointer ${
                    selectedAsset === asset
                      ? 'bg-purple-600/20 border-purple-500 text-purple-300'
                      : 'bg-dark-700 border-dark-600 text-gray-300 hover:border-gray-500'
                  }`}
                  onClick={() => setSelectedAsset(asset)}
                >
                  <span className="text-sm font-medium">{asset}</span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      removeAsset(asset)
                    }}
                    className="text-xs text-red-400 hover:text-red-300 ml-1"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Model Performance Dashboard */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          <div className="bg-dark-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Target className="h-5 w-5 text-green-400" />
              <h3 className="text-sm font-medium text-gray-300">Model Accuracy</h3>
            </div>
            <p className="text-2xl font-bold text-green-400">{modelPerformance.accuracy.toFixed(1)}%</p>
          </div>

          <div className="bg-dark-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <BarChart3 className="h-5 w-5 text-blue-400" />
              <h3 className="text-sm font-medium text-gray-300">Success Rate</h3>
            </div>
            <p className="text-2xl font-bold text-blue-400">{modelPerformance.successRate.toFixed(1)}%</p>
          </div>

          <div className="bg-dark-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Zap className="h-5 w-5 text-yellow-400" />
              <h3 className="text-sm font-medium text-gray-300">Avg Confidence</h3>
            </div>
            <p className="text-2xl font-bold text-yellow-400">{(modelPerformance.avgConfidence * 100).toFixed(0)}%</p>
          </div>

          <div className="bg-dark-800 rounded-lg p-4">
            <div className="flex items-center space-x-2 mb-2">
              <Cpu className="h-5 w-5 text-purple-400" />
              <h3 className="text-sm font-medium text-gray-300">Active Models</h3>
            </div>
            <p className="text-2xl font-bold text-purple-400">{modelPerformance.totalPredictions}</p>
          </div>
        </div>
      </div>

      {/* Predictions Display */}
      {focusMode ? (
        // Single Asset Focus Mode
        <div className="max-w-4xl mx-auto">
          {predictions.map((prediction, index) => {
            const PredictionIcon = getPredictionIcon(prediction.direction)

            return (
              <motion.div
                key={prediction.symbol}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
                className="bg-dark-800 rounded-lg p-8 border border-dark-700 hover:border-purple-500/50 transition-colors"
              >
                {/* Large Asset Header */}
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center space-x-4">
                    <div className="p-3 bg-dark-700 rounded-lg">
                      <PredictionIcon className={`h-8 w-8 ${getPredictionColor(prediction.direction)}`} />
                    </div>
                    <div>
                      <h2 className="text-3xl font-bold text-white">{prediction.symbol}</h2>
                      <p className="text-gray-400">{prediction.modelType} • {prediction.timeframe}</p>
                      {isRealTime && (
                        <div className="flex items-center space-x-2 mt-1">
                          <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                          <span className="text-red-400 text-sm">Live Streaming</span>
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-gray-400">Last Update</p>
                    <p className="text-white font-semibold">{prediction.timestamp.toLocaleTimeString()}</p>
                  </div>
                </div>

                {/* Large Prediction Display */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                  <div className="text-center">
                    <p className="text-gray-400 mb-2">Predicted Price</p>
                    <p className={`text-4xl font-bold ${getPredictionColor(prediction.direction)}`}>
                      ${prediction.prediction.toFixed(2)}
                    </p>
                    <p className={`text-lg ${getPredictionColor(prediction.direction)}`}>
                      {prediction.direction.toUpperCase()} Signal
                    </p>
                  </div>

                  <div className="text-center">
                    <p className="text-gray-400 mb-2">Confidence</p>
                    <p className="text-3xl font-bold text-white">{(prediction.confidence * 100).toFixed(0)}%</p>
                    <div className="w-full bg-dark-700 rounded-full h-3 mt-2">
                      <div
                        className={`h-3 rounded-full ${getConfidenceColor(prediction.confidence)}`}
                        style={{ width: `${prediction.confidence * 100}%` }}
                      />
                    </div>
                  </div>

                  <div className="text-center">
                    <p className="text-gray-400 mb-2">Model Accuracy</p>
                    <p className="text-3xl font-bold text-green-400">{prediction.accuracy.toFixed(1)}%</p>
                    <p className="text-sm text-gray-400">Historical Performance</p>
                  </div>
                </div>

                {/* Detailed Technical Features */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-dark-700 rounded-lg p-4 text-center">
                    <p className="text-purple-400 text-sm mb-1">RSI</p>
                    <p className="text-2xl font-bold text-white">{prediction.features.rsi.toFixed(1)}</p>
                    <p className="text-xs text-gray-400">
                      {prediction.features.rsi > 70 ? 'Overbought' : prediction.features.rsi < 30 ? 'Oversold' : 'Neutral'}
                    </p>
                  </div>
                  <div className="bg-dark-700 rounded-lg p-4 text-center">
                    <p className="text-blue-400 text-sm mb-1">MACD</p>
                    <p className="text-2xl font-bold text-white">{prediction.features.macd.toFixed(3)}</p>
                    <p className="text-xs text-gray-400">
                      {prediction.features.macd > 0 ? 'Bullish' : 'Bearish'}
                    </p>
                  </div>
                  <div className="bg-dark-700 rounded-lg p-4 text-center">
                    <p className="text-green-400 text-sm mb-1">Bollinger %</p>
                    <p className="text-2xl font-bold text-white">{(prediction.features.bb_position * 100).toFixed(0)}%</p>
                    <p className="text-xs text-gray-400">Band Position</p>
                  </div>
                  <div className="bg-dark-700 rounded-lg p-4 text-center">
                    <p className="text-yellow-400 text-sm mb-1">Volume</p>
                    <p className="text-2xl font-bold text-white">{prediction.features.volume_ratio.toFixed(1)}x</p>
                    <p className="text-xs text-gray-400">vs Average</p>
                  </div>
                </div>

                {/* Risk Metrics */}
                <div className="bg-dark-700 rounded-lg p-4">
                  <h4 className="text-white font-medium mb-3">Risk Assessment</h4>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-gray-400 text-sm">Volatility Score</p>
                      <p className="text-yellow-400 font-semibold">{(prediction.volatility * 100).toFixed(1)}%</p>
                    </div>
                    <div>
                      <p className="text-gray-400 text-sm">Risk Level</p>
                      <p className={`font-semibold ${
                        prediction.volatility > 0.05 ? 'text-red-400' :
                        prediction.volatility > 0.03 ? 'text-yellow-400' : 'text-green-400'
                      }`}>
                        {prediction.volatility > 0.05 ? 'High' : prediction.volatility > 0.03 ? 'Medium' : 'Low'}
                      </p>
                    </div>
                  </div>
                </div>
              </motion.div>
            )
          })}
        </div>
      ) : (
        // Multi-Asset Grid Mode
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {predictions.map((prediction, index) => {
            const PredictionIcon = getPredictionIcon(prediction.direction)

            return (
              <motion.div
                key={prediction.symbol}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className="bg-dark-800 rounded-lg p-6 border border-dark-700 hover:border-purple-500/50 transition-colors cursor-pointer"
                onClick={() => {
                  setSelectedAsset(prediction.symbol)
                  setFocusMode(true)
                }}
              >
              {/* Header */}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <div className="p-2 bg-dark-700 rounded">
                    <PredictionIcon className={`h-5 w-5 ${getPredictionColor(prediction.direction)}`} />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-white">{prediction.symbol}</h3>
                    <p className="text-xs text-gray-400">{prediction.modelType}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-400">{prediction.timeframe}</p>
                  <p className="text-xs text-gray-500">{prediction.timestamp.toLocaleTimeString()}</p>
                </div>
              </div>

              {/* Prediction Value */}
              <div className="mb-4">
                <div className="flex items-center space-x-2 mb-2">
                  <span className="text-sm text-gray-400">Predicted Price:</span>
                </div>
                <p className={`text-2xl font-bold ${getPredictionColor(prediction.direction)}`}>
                  ${prediction.prediction.toFixed(2)}
                </p>
                <p className={`text-sm ${getPredictionColor(prediction.direction)}`}>
                  {prediction.direction.toUpperCase()} Signal
                </p>
              </div>

              {/* Confidence Bar */}
              <div className="mb-4">
                <div className="flex justify-between text-xs text-gray-400 mb-1">
                  <span>Confidence</span>
                  <span>{(prediction.confidence * 100).toFixed(0)}%</span>
                </div>
                <div className="w-full bg-dark-700 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${getConfidenceColor(prediction.confidence)}`}
                    style={{ width: `${prediction.confidence * 100}%` }}
                  />
                </div>
              </div>

              {/* Model Metrics */}
              <div className="space-y-2 mb-4">
                <div className="flex justify-between text-xs">
                  <span className="text-gray-400">Accuracy:</span>
                  <span className="text-green-400">{prediction.accuracy.toFixed(1)}%</span>
                </div>
                <div className="flex justify-between text-xs">
                  <span className="text-gray-400">Volatility:</span>
                  <span className="text-yellow-400">{(prediction.volatility * 100).toFixed(0)}%</span>
                </div>
              </div>

              {/* Features Used */}
              <div className="border-t border-dark-700 pt-3">
                <p className="text-xs text-gray-400 mb-2">Technical Features:</p>
                <div className="flex flex-wrap gap-1">
                  <span className="text-xs bg-purple-600/20 text-purple-300 px-2 py-1 rounded">
                    RSI: {prediction.features.rsi.toFixed(1)}
                  </span>
                  <span className="text-xs bg-blue-600/20 text-blue-300 px-2 py-1 rounded">
                    MACD: {prediction.features.macd.toFixed(2)}
                  </span>
                  <span className="text-xs bg-green-600/20 text-green-300 px-2 py-1 rounded">
                    BB: {(prediction.features.bb_position * 100).toFixed(0)}%
                  </span>
                  <span className="text-xs bg-yellow-600/20 text-yellow-300 px-2 py-1 rounded">
                    Vol: {(prediction.features.volume_ratio).toFixed(1)}x
                  </span>
                </div>
              </div>
            </motion.div>
          )
        })}
        </div>
      )}

      {/* Loading State */}
      {isLoading && predictions.length === 0 && (
        <div className="text-center py-12">
          <RefreshCw className="h-8 w-8 text-purple-400 animate-spin mx-auto mb-4" />
          <p className="text-gray-400">
            {focusMode ? `Generating focused prediction for ${selectedAsset}...` : 'Generating ML predictions...'}
          </p>
        </div>
      )}

      {/* Info Footer */}
      <div className="mt-8 p-4 bg-dark-800 rounded-lg border border-dark-700">
        <div className="flex items-start space-x-3">
          <Info className="h-5 w-5 text-blue-400 mt-0.5" />
          <div>
            <h4 className="text-sm font-medium text-blue-400 mb-1">
              {modelStatus === 'REAL' ? 'PyTorch ML Analysis' : 'Mock PyTorch Simulation'}
            </h4>
            <p className="text-xs text-gray-400">
              {modelStatus === 'REAL' ? (
                'These predictions are generated using advanced PyTorch neural networks trained on historical price data, technical indicators, and market sentiment. Models include LSTM, GRU, and Transformer architectures optimized for time-series forecasting.'
              ) : (
                'Currently running in simulation mode using mathematical models that mimic PyTorch behavior. Enable real PyTorch models for live neural network predictions with actual trained models.'
              )}
              {' '}Use for technical analysis purposes only.
              {isRealTime && ' Real-time mode updates every 5 seconds.'}
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default PyTorchML
