import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  Globe,
  DollarSign,
  BarChart3,
  PieChart,
  Activity,
  Clock,
  Flame,
  Eye,
  Star,
  ArrowUpRight,
  ArrowDownRight,
  RefreshCw,
  Target,
  Zap,
  AlertTriangle,
  CheckCircle,
  Radio,
  Volume2
} from 'lucide-react'

interface MarketIndex {
  symbol: string
  name: string
  value: number
  change: number
  changePercent: number
  volume: number
  high: number
  low: number
}

interface TopMover {
  symbol: string
  name: string
  price: number
  change: number
  changePercent: number
  volume: number
  marketCap: string
  sector: string
}

interface SectorData {
  name: string
  change: number
  changePercent: number
  marketCap: string
  volume: number
  topStock: string
  color: string
}

interface MarketSentiment {
  bullishPercent: number
  bearishPercent: number
  fearGreedIndex: number
  volatilityIndex: number
  putCallRatio: number
}

const Markets: React.FC = () => {
  const [marketIndices, setMarketIndices] = useState<MarketIndex[]>([])
  const [topGainers, setTopGainers] = useState<TopMover[]>([])
  const [topLosers, setTopLosers] = useState<TopMover[]>([])
  const [sectors, setSectors] = useState<SectorData[]>([])
  const [sentiment, setSentiment] = useState<MarketSentiment>({
    bullishPercent: 0,
    bearishPercent: 0,
    fearGreedIndex: 0,
    volatilityIndex: 0,
    putCallRatio: 0
  })
  const [selectedTab, setSelectedTab] = useState<'overview' | 'sectors' | 'movers'>('overview')
  const [isLoading, setIsLoading] = useState(false)
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())

  const sampleIndices: MarketIndex[] = [
    {
      symbol: 'SPY',
      name: 'S&P 500',
      value: 4127.83,
      change: 15.67,
      changePercent: 0.38,
      volume: 95678432,
      high: 4135.22,
      low: 4118.90
    },
    {
      symbol: 'QQQ',
      name: 'NASDAQ 100',
      value: 368.45,
      change: -2.34,
      changePercent: -0.63,
      volume: 78432167,
      high: 371.80,
      low: 367.12
    },
    {
      symbol: 'DIA',
      name: 'Dow Jones',
      value: 334.78,
      change: 8.92,
      changePercent: 2.74,
      volume: 23456789,
      high: 336.45,
      low: 332.10
    },
    {
      symbol: 'IWM',
      name: 'Russell 2000',
      value: 187.34,
      change: -3.45,
      changePercent: -1.81,
      volume: 45632178,
      high: 189.80,
      low: 186.25
    }
  ]

  const sampleTopGainers: TopMover[] = [
    { symbol: 'NVDA', name: 'NVIDIA Corp.', price: 498.32, change: 62.45, changePercent: 14.32, volume: 98765432, marketCap: '1.2T', sector: 'Technology' },
    { symbol: 'AMD', name: 'Advanced Micro Devices', price: 112.78, change: 12.34, changePercent: 12.29, volume: 67894521, marketCap: '182B', sector: 'Technology' },
    { symbol: 'TSLA', name: 'Tesla Inc.', price: 245.78, change: 24.56, changePercent: 11.10, volume: 89765432, marketCap: '780B', sector: 'Consumer Cyclical' },
    { symbol: 'PLTR', name: 'Palantir Technologies', price: 18.92, change: 1.78, changePercent: 10.38, volume: 45678912, marketCap: '38B', sector: 'Technology' },
    { symbol: 'SOFI', name: 'SoFi Technologies', price: 8.45, change: 0.74, changePercent: 9.61, volume: 23456789, marketCap: '8.2B', sector: 'Financial' }
  ]

  const sampleTopLosers: TopMover[] = [
    { symbol: 'NFLX', name: 'Netflix Inc.', price: 387.45, change: -43.56, changePercent: -10.11, volume: 78945632, marketCap: '172B', sector: 'Communication' },
    { symbol: 'SHOP', name: 'Shopify Inc.', price: 67.89, change: -7.23, changePercent: -9.63, volume: 34567891, marketCap: '85B', sector: 'Technology' },
    { symbol: 'ROKU', name: 'Roku Inc.', price: 45.67, change: -4.32, changePercent: -8.64, volume: 12345678, marketCap: '5.1B', sector: 'Communication' },
    { symbol: 'ZOOM', name: 'Zoom Video Communications', price: 68.34, change: -5.78, changePercent: -7.80, volume: 23456789, marketCap: '20B', sector: 'Technology' },
    { symbol: 'PELOTON', name: 'Peloton Interactive', price: 3.45, change: -0.28, changePercent: -7.50, volume: 45678912, marketCap: '1.2B', sector: 'Consumer Cyclical' }
  ]

  const sampleSectors: SectorData[] = [
    { name: 'Technology', change: 2.45, changePercent: 1.83, marketCap: '12.8T', volume: 2345678901, topStock: 'AAPL', color: 'bg-blue-600' },
    { name: 'Healthcare', change: 1.23, changePercent: 0.92, marketCap: '6.4T', volume: 1234567890, topStock: 'JNJ', color: 'bg-red-600' },
    { name: 'Financial', change: -0.87, changePercent: -0.45, marketCap: '4.2T', volume: 987654321, topStock: 'JPM', color: 'bg-yellow-600' },
    { name: 'Consumer Cyclical', change: 3.45, changePercent: 2.34, marketCap: '3.8T', volume: 876543210, topStock: 'AMZN', color: 'bg-green-600' },
    { name: 'Communication', change: -1.56, changePercent: -1.12, marketCap: '3.2T', volume: 765432109, topStock: 'GOOGL', color: 'bg-purple-600' },
    { name: 'Energy', change: 4.67, changePercent: 3.21, marketCap: '2.1T', volume: 654321098, topStock: 'XOM', color: 'bg-orange-600' }
  ]

  const sampleSentiment: MarketSentiment = {
    bullishPercent: 67.3,
    bearishPercent: 32.7,
    fearGreedIndex: 72,
    volatilityIndex: 18.4,
    putCallRatio: 0.78
  }

  useEffect(() => {
    setMarketIndices(sampleIndices)
    setTopGainers(sampleTopGainers)
    setTopLosers(sampleTopLosers)
    setSectors(sampleSectors)
    setSentiment(sampleSentiment)
  }, [])

  // Real-time updates simulation
  useEffect(() => {
    const updateMarketData = () => {
      setMarketIndices(prev => prev.map(index => ({
        ...index,
        value: index.value + (Math.random() - 0.5) * (index.value * 0.01),
        change: index.change + (Math.random() - 0.5) * 2,
        changePercent: index.changePercent + (Math.random() - 0.5) * 0.5
      })))
      setLastUpdate(new Date())
    }

    const interval = setInterval(updateMarketData, 15000) // Update every 15 seconds
    return () => clearInterval(interval)
  }, [])

  const refreshData = () => {
    setIsLoading(true)
    setTimeout(() => {
      setLastUpdate(new Date())
      setIsLoading(false)
    }, 1000)
  }

  const getSentimentColor = (value: number, threshold1: number, threshold2: number) => {
    if (value >= threshold2) return 'text-bullish-400'
    if (value >= threshold1) return 'text-yellow-400'
    return 'text-bearish-400'
  }

  const getFearGreedLabel = (value: number) => {
    if (value >= 75) return 'Extreme Greed'
    if (value >= 55) return 'Greed'
    if (value >= 45) return 'Neutral'
    if (value >= 25) return 'Fear'
    return 'Extreme Fear'
  }

  return (
    <div className="pt-5 pb-5 pl-5 pr-0 space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Global Markets</h1>
          <p className="text-gray-400">Real-time market overview and sector analysis</p>
        </div>
        <div className="flex items-center space-x-4">
          {/* Tab Selector */}
          <div className="flex bg-dark-800 rounded-lg p-1">
            {[
              { id: 'overview', label: 'Overview', icon: Globe },
              { id: 'sectors', label: 'Sectors', icon: PieChart },
              { id: 'movers', label: 'Movers', icon: Flame }
            ].map(tab => {
              const IconComponent = tab.icon
              return (
                <button
                  key={tab.id}
                  onClick={() => setSelectedTab(tab.id as any)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded text-sm font-medium transition-colors ${
                    selectedTab === tab.id
                      ? 'bg-primary-600 text-white'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <IconComponent className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              )
            })}
          </div>

          <button
            onClick={refreshData}
            disabled={isLoading}
            className="flex items-center space-x-2 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-800 px-4 py-2 rounded-lg font-medium transition-colors"
          >
            <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>

          <div className="text-right">
            <div className="text-xs text-gray-400">Market Status</div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
              <span className="text-sm text-white">Open</span>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Market Indices */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        {marketIndices.map((index, i) => (
          <div key={index.symbol} className="card">
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-lg font-semibold text-white">{index.symbol}</h3>
                <p className="text-xs text-gray-400">{index.name}</p>
              </div>
              <div className={`p-2 rounded-lg ${
                index.changePercent >= 0 ? 'bg-bullish-600/20' : 'bg-bearish-600/20'
              }`}>
                {index.changePercent >= 0 ?
                  <TrendingUp className="h-5 w-5 text-bullish-400" /> :
                  <TrendingDown className="h-5 w-5 text-bearish-400" />
                }
              </div>
            </div>
            <div className="space-y-2">
              <div className="text-2xl font-bold text-white">{index.value.toFixed(2)}</div>
              <div className={`flex items-center space-x-1 text-sm ${
                index.changePercent >= 0 ? 'text-bullish-400' : 'text-bearish-400'
              }`}>
                {index.changePercent >= 0 ? <ArrowUpRight className="h-4 w-4" /> : <ArrowDownRight className="h-4 w-4" />}
                <span>{index.changePercent >= 0 ? '+' : ''}{index.change.toFixed(2)} ({index.changePercent >= 0 ? '+' : ''}{index.changePercent.toFixed(2)}%)</span>
              </div>
              <div className="text-xs text-gray-400">
                Vol: {(index.volume / 1000000).toFixed(1)}M | H: {index.high.toFixed(2)} | L: {index.low.toFixed(2)}
              </div>
            </div>
          </div>
        ))}
      </motion.div>

      {/* Market Sentiment */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="card"
      >
        <div className="card-header">
          <h2 className="text-lg font-semibold text-white">Market Sentiment</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
          <div className="text-center">
            <div className="text-2xl font-bold text-bullish-400">{sentiment.bullishPercent.toFixed(1)}%</div>
            <div className="text-sm text-gray-400">Bullish</div>
            <div className="w-full bg-dark-700 rounded-full h-2 mt-2">
              <div
                className="bg-bullish-400 h-2 rounded-full"
                style={{ width: `${sentiment.bullishPercent}%` }}
              />
            </div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-bearish-400">{sentiment.bearishPercent.toFixed(1)}%</div>
            <div className="text-sm text-gray-400">Bearish</div>
            <div className="w-full bg-dark-700 rounded-full h-2 mt-2">
              <div
                className="bg-bearish-400 h-2 rounded-full"
                style={{ width: `${sentiment.bearishPercent}%` }}
              />
            </div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${getSentimentColor(sentiment.fearGreedIndex, 40, 70)}`}>
              {sentiment.fearGreedIndex}
            </div>
            <div className="text-sm text-gray-400">Fear & Greed</div>
            <div className="text-xs text-gray-500 mt-1">{getFearGreedLabel(sentiment.fearGreedIndex)}</div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${getSentimentColor(sentiment.volatilityIndex, 20, 30)}`}>
              {sentiment.volatilityIndex.toFixed(1)}
            </div>
            <div className="text-sm text-gray-400">VIX</div>
            <div className="text-xs text-gray-500 mt-1">Volatility Index</div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${getSentimentColor(sentiment.putCallRatio, 0.8, 1.2)}`}>
              {sentiment.putCallRatio.toFixed(2)}
            </div>
            <div className="text-sm text-gray-400">Put/Call</div>
            <div className="text-xs text-gray-500 mt-1">Ratio</div>
          </div>
        </div>
      </motion.div>

      {/* Dynamic Content Based on Selected Tab */}
      {selectedTab === 'overview' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="grid grid-cols-1 lg:grid-cols-2 gap-6"
        >
          {/* Top Gainers Preview */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white">Top Gainers</h2>
            </div>
            <div className="space-y-3">
              {topGainers.slice(0, 3).map(stock => (
                <div key={stock.symbol} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
                  <div>
                    <div className="font-semibold text-white">{stock.symbol}</div>
                    <div className="text-xs text-gray-400 truncate max-w-32">{stock.name}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-white font-medium">${stock.price.toFixed(2)}</div>
                    <div className="text-bullish-400 text-sm">+{stock.changePercent.toFixed(2)}%</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Top Losers Preview */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white">Top Losers</h2>
            </div>
            <div className="space-y-3">
              {topLosers.slice(0, 3).map(stock => (
                <div key={stock.symbol} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
                  <div>
                    <div className="font-semibold text-white">{stock.symbol}</div>
                    <div className="text-xs text-gray-400 truncate max-w-32">{stock.name}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-white font-medium">${stock.price.toFixed(2)}</div>
                    <div className="text-bearish-400 text-sm">{stock.changePercent.toFixed(2)}%</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </motion.div>
      )}

      {selectedTab === 'sectors' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="card"
        >
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Sector Performance</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {sectors.map(sector => (
              <div key={sector.name} className="p-4 bg-dark-700 rounded-lg">
                <div className="flex items-center space-x-3 mb-3">
                  <div className={`w-4 h-4 rounded ${sector.color}`} />
                  <h3 className="font-semibold text-white">{sector.name}</h3>
                </div>
                <div className="space-y-2">
                  <div className={`text-lg font-bold ${
                    sector.changePercent >= 0 ? 'text-bullish-400' : 'text-bearish-400'
                  }`}>
                    {sector.changePercent >= 0 ? '+' : ''}{sector.changePercent.toFixed(2)}%
                  </div>
                  <div className="text-sm text-gray-400">
                    Market Cap: {sector.marketCap}
                  </div>
                  <div className="text-sm text-gray-400">
                    Top: {sector.topStock}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {selectedTab === 'movers' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="grid grid-cols-1 lg:grid-cols-2 gap-6"
        >
          {/* All Top Gainers */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white">Top Gainers</h2>
            </div>
            <div className="space-y-2">
              {topGainers.map(stock => (
                <div key={stock.symbol} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <div>
                        <div className="font-semibold text-white">{stock.symbol}</div>
                        <div className="text-xs text-gray-400">{stock.name}</div>
                      </div>
                      <span className="text-xs bg-gray-600 text-gray-200 px-2 py-1 rounded">
                        {stock.sector}
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-white font-medium">${stock.price.toFixed(2)}</div>
                    <div className="text-bullish-400 text-sm font-medium">
                      +${stock.change.toFixed(2)} (+{stock.changePercent.toFixed(2)}%)
                    </div>
                    <div className="text-xs text-gray-400">{stock.marketCap}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* All Top Losers */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-white">Top Losers</h2>
            </div>
            <div className="space-y-2">
              {topLosers.map(stock => (
                <div key={stock.symbol} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <div>
                        <div className="font-semibold text-white">{stock.symbol}</div>
                        <div className="text-xs text-gray-400">{stock.name}</div>
                      </div>
                      <span className="text-xs bg-gray-600 text-gray-200 px-2 py-1 rounded">
                        {stock.sector}
                      </span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-white font-medium">${stock.price.toFixed(2)}</div>
                    <div className="text-bearish-400 text-sm font-medium">
                      ${stock.change.toFixed(2)} ({stock.changePercent.toFixed(2)}%)
                    </div>
                    <div className="text-xs text-gray-400">{stock.marketCap}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </motion.div>
      )}
    </div>
  )
}

export default Markets