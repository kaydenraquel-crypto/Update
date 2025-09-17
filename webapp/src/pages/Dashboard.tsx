import React, { useState, useEffect, useRef } from 'react'
import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Activity,
  BarChart3,
  PieChart,
  Brain,
  Zap,
  Shield,
  Radio,
  AlertTriangle,
  CheckCircle,
  Target,
  Lock
} from 'lucide-react'
import EnhancedChartNova, { EnhancedChartNovaHandle } from '../components/charts/EnhancedChartNova'
import SuperNovaSnapshot from '../components/dashboard/SuperNovaSnapshot'
import MarketDataService from '../services/MarketDataService'
import MLPredictorService from '../services/MLPredictorService'

// Mock data for demonstration
const portfolioStats = {
  totalValue: 125430.50,
  dayChange: 2534.20,
  dayChangePercent: 2.06,
  totalGain: 15430.50,
  totalGainPercent: 14.05
}

const quickStats = [
  {
    title: 'Portfolio Value',
    value: '$125,430.50',
    change: '+$2,534.20',
    changePercent: '+2.06%',
    icon: DollarSign,
    isPositive: true
  },
  {
    title: 'Day P&L',
    value: '+$2,534.20',
    change: '+2.06%',
    changePercent: 'Today',
    icon: TrendingUp,
    isPositive: true
  },
  {
    title: 'Active Positions',
    value: '12',
    change: '3 new',
    changePercent: 'Today',
    icon: BarChart3,
    isPositive: true
  },
  {
    title: 'Win Rate',
    value: '73.2%',
    change: '+1.2%',
    changePercent: 'This week',
    icon: PieChart,
    isPositive: true
  }
]

const topMovers = [
  { symbol: 'AAPL', name: 'Apple Inc.', price: 175.43, change: 2.34, changePercent: 1.35 },
  { symbol: 'MSFT', name: 'Microsoft Corp.', price: 342.56, change: -1.23, changePercent: -0.36 },
  { symbol: 'GOOGL', name: 'Alphabet Inc.', price: 2834.12, change: 15.67, changePercent: 0.56 },
  { symbol: 'TSLA', name: 'Tesla Inc.', price: 245.78, change: -8.92, changePercent: -3.51 },
]

const Dashboard: React.FC = () => {
  const chartRef = useRef<EnhancedChartNovaHandle>(null)
  const [predictions, setPredictions] = useState<any[]>([])
  const mlPredictor = MLPredictorService.getInstance()
  const navigate = useNavigate()

  useEffect(() => {
    const generatePredictions = async () => {
      try {
        const symbols = ['BTC-USD', 'ETH-USD', 'AAPL']
        const predictionData = []

        for (const symbol of symbols) {
          const currentPrice = 100 + Math.random() * 100
          const mockHistoricalData = generateMockData()
          const prediction = await mlPredictor.generatePrediction(symbol, currentPrice, mockHistoricalData, '15m')
          const signals = mlPredictor.getTradingSignals(symbol)

          predictionData.push({
            symbol,
            price: prediction.predictedPrice,
            change: (Math.random() - 0.5) * 5,
            changePercent: (Math.random() - 0.5) * 5,
            confidence: prediction.confidence * 100,
            signal: signals.signal
          })
        }

        setPredictions(predictionData)
      } catch (error) {
        console.error('Failed to generate predictions:', error)
      }
    }

    generatePredictions()
  }, [mlPredictor])

  const generateMockData = () => {
    const data = []
    let price = 100 + Math.random() * 50
    for (let i = 0; i < 50; i++) {
      price += (Math.random() - 0.5) * 2
      data.push({
        timestamp: Date.now() - i * 60000,
        close: price,
        volume: Math.random() * 1000000
      })
    }
    return data
  }

  return (
    <div className="pt-5 pb-5 pl-5 pr-0 space-y-6">
      {/* Main Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Dashboard</h1>
          <p className="text-gray-400">AI-Powered Multi-Agent Trading System</p>
        </div>
        <button
          onClick={() => navigate('/vault')}
          className="flex items-center space-x-2 bg-primary-600 hover:bg-primary-700 px-4 py-2 rounded-lg font-semibold transition-colors"
        >
          <Lock className="h-4 w-4" />
          <span>Manage API Keys</span>
        </button>
      </motion.div>

      {/* AI Predictions Panel */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="bg-dark-800 border border-dark-700 rounded-lg p-6"
      >
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center space-x-4">
            <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
              <Target className="h-5 w-5 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-white">AI Predictions</h2>
              <p className="text-sm text-gray-400">Real-time price predictions and market analysis</p>
            </div>
          </div>
          <span className="text-xs text-gray-400">Updated 2 min ago</span>
        </div>

        {/* Prediction Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {predictions.map((pred, index) => (
            <motion.div
              key={pred.symbol}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: 0.2 + index * 0.1 }}
              className="bg-dark-700 rounded-lg p-4 hover:bg-dark-600 transition-colors cursor-pointer"
            >
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold text-white">{pred.symbol}</h3>
                <div className={`px-2 py-1 rounded text-xs font-bold ${
                  pred.signal === 'BUY' ? 'bg-bullish-600 text-white' :
                  pred.signal === 'SELL' ? 'bg-bearish-600 text-white' :
                  'bg-yellow-600 text-white'
                }`}>
                  {pred.signal}
                </div>
              </div>
              <div className="text-lg font-bold text-white mb-1">
                ${pred.price.toFixed(2)}
              </div>
              <div className={`text-sm mb-2 ${pred.change >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>
                {pred.change >= 0 ? '+' : ''}{pred.change.toFixed(1)}% (15min)
              </div>
              <div className="text-xs text-gray-400">
                Confidence: {pred.confidence.toFixed(0)}%
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* System Status and Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* System Status */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="bg-dark-800 border border-dark-700 rounded-lg p-6"
        >
          <div className="flex items-center space-x-4 mb-5">
            <div className="w-10 h-10 bg-bullish-600 rounded-lg flex items-center justify-center">
              <Activity className="h-5 w-5 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-white">System Status</h2>
              <p className="text-sm text-gray-400">All systems operational</p>
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                <span className="text-sm text-gray-300">SuperNova AI Engine</span>
              </div>
              <span className="text-xs text-bullish-400 font-medium">ONLINE</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                <span className="text-sm text-gray-300">ML Prediction Service</span>
              </div>
              <span className="text-xs text-bullish-400 font-medium">ACTIVE</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                <span className="text-sm text-gray-300">Market Data Feed</span>
              </div>
              <span className="text-xs text-bullish-400 font-medium">CONNECTED</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-yellow-400 rounded-full animate-pulse" />
                <span className="text-sm text-gray-300">Risk Manager</span>
              </div>
              <span className="text-xs text-yellow-400 font-medium">MONITORING</span>
            </div>
          </div>
        </motion.div>

        {/* Model Performance */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          className="bg-dark-800 border border-dark-700 rounded-lg p-6"
        >
          <div className="flex items-center space-x-4 mb-5">
            <div className="w-10 h-10 bg-purple-600 rounded-lg flex items-center justify-center">
              <Brain className="h-5 w-5 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-white">Model Performance</h2>
              <p className="text-sm text-gray-400">Last 24 hours</p>
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-300">Accuracy</span>
              <span className="text-lg font-bold text-bullish-400">87.3%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-300">Predictions Made</span>
              <span className="text-lg font-bold text-white">2,847</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-300">Successful Trades</span>
              <span className="text-lg font-bold text-bullish-400">94.2%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-300">Risk Score</span>
              <span className="text-lg font-bold text-yellow-400">Low</span>
            </div>
          </div>
        </motion.div>
      </div>

      {/* SuperNova Snapshot */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
      >
        <SuperNovaSnapshot defaultSymbol="AAPL" />
      </motion.div>

      {/* Chart Integration */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
        className="bg-dark-800 border border-dark-700 rounded-lg p-6"
      >
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center space-x-4">
          <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
            <BarChart3 className="h-5 w-5 text-white" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-white">Market Analysis</h2>
            <p className="text-sm text-gray-400">Real-time charts with ML predictions</p>
          </div>
          </div>
          <div className="flex items-center space-x-2 text-sm">
            <button onClick={() => chartRef.current?.reload()} className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md transition-colors">Reload</button>
            <select onChange={(e) => chartRef.current?.setProviderPref(e.target.value as any)} className="px-3 py-2 bg-dark-700 text-white rounded-md border border-dark-600 focus:ring-2 focus:ring-blue-500">
              <option value="auto">Auto</option>
              <option value="polygon">Polygon</option>
              <option value="alpha">Alpha Vantage</option>
              <option value="mock">Mock</option>
            </select>
            <button onClick={() => chartRef.current?.toggleVolume()} className="px-3 py-2 bg-sky-600 hover:bg-sky-700 text-white rounded-md transition-colors">Volume</button>
            <button onClick={() => chartRef.current?.toggleSignals()} className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md transition-colors">Signals</button>
            <button onClick={() => chartRef.current?.openSignalSettings()} className="px-3 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-md transition-colors">Signal Settings</button>
            <button onClick={() => chartRef.current?.openCompare()} className="px-3 py-2 bg-amber-600 hover:bg-amber-700 text-white rounded-md transition-colors">Compare</button>
            <button onClick={() => chartRef.current?.exportPNG()} className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md transition-colors">Export PNG</button>
            <button onClick={() => chartRef.current?.savePreset()} className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md transition-colors">Save Preset</button>
            <button onClick={() => chartRef.current?.openPresets()} className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md transition-colors">Load Preset</button>
          </div>
        </div>
        {(() => { return null })()}
        <EnhancedChartNova
          ref={chartRef}
          symbol="AAPL"
          timeframe="1h"
          height={450}
          className="rounded-lg border border-dark-600"
          showControls={true}
          enableIndicators={true}
          enableDrawingTools={false}
          enableRealTimeData={true}
          showPredictionOverlay={true}
          onPriceUpdate={(price, change) => console.log(`AAPL: $${price.toFixed(2)} (${change >= 0 ? '+' : ''}${change.toFixed(2)})`)}
          onDataLoaded={(data) => console.log('Chart data loaded:', data)}
          onError={(error) => console.error('Chart error:', error)}
          mlPredictions={[
            {
              time: Date.now() / 1000 - (25 * 24 * 60 * 60), // 25 days ago
              predictedPrice: 120.0,
              confidence: 87.3,
              signal: 'BUY',
              direction: 'UP'
            },
            {
              time: Date.now() / 1000 - (15 * 24 * 60 * 60), // 15 days ago
              predictedPrice: 145.0,
              confidence: 92.1,
              signal: 'HOLD',
              direction: 'UP'
            },
            {
              time: Date.now() / 1000 - (5 * 24 * 60 * 60), // 5 days ago
              predictedPrice: 165.0,
              confidence: 85.2,
              signal: 'BUY',
              direction: 'UP'
            },
            {
              time: Date.now() / 1000 - (1 * 24 * 60 * 60), // 1 day ago
              predictedPrice: 175.0,
              confidence: 78.5,
              signal: 'SELL',
              direction: 'DOWN'
            }
          ]}
        />
      </motion.div>
    </div>
  )
}

export default Dashboard





