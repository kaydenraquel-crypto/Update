import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Briefcase,
  PieChart,
  BarChart3,
  Target,
  Activity,
  Calendar,
  Eye,
  RefreshCw,
  ArrowUpRight,
  ArrowDownRight,
  Clock,
  Star,
  AlertTriangle,
  CheckCircle
} from 'lucide-react'

interface Position {
  id: string
  symbol: string
  name: string
  quantity: number
  avgPrice: number
  currentPrice: number
  marketValue: number
  totalCost: number
  unrealizedPnL: number
  unrealizedPnLPercent: number
  dayChange: number
  dayChangePercent: number
  sector: string
  weight: number
  lastUpdated: Date
}

interface PortfolioMetrics {
  totalValue: number
  totalCost: number
  totalPnL: number
  totalPnLPercent: number
  dayChange: number
  dayChangePercent: number
  cashBalance: number
  buyingPower: number
  dividendYield: number
  beta: number
}

const Portfolio: React.FC = () => {
  const [positions, setPositions] = useState<Position[]>([])
  const [metrics, setMetrics] = useState<PortfolioMetrics>({
    totalValue: 0,
    totalCost: 0,
    totalPnL: 0,
    totalPnLPercent: 0,
    dayChange: 0,
    dayChangePercent: 0,
    cashBalance: 0,
    buyingPower: 0,
    dividendYield: 0,
    beta: 0
  })
  const [selectedTimeframe, setSelectedTimeframe] = useState('1M')
  const [isLoading, setIsLoading] = useState(false)
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())

  const timeframes = ['1D', '1W', '1M', '3M', '1Y', 'ALL']

  // Sample portfolio data
  const samplePositions: Position[] = [
    {
      id: '1',
      symbol: 'AAPL',
      name: 'Apple Inc.',
      quantity: 50,
      avgPrice: 165.25,
      currentPrice: 175.43,
      marketValue: 8771.50,
      totalCost: 8262.50,
      unrealizedPnL: 509.00,
      unrealizedPnLPercent: 6.16,
      dayChange: 117.00,
      dayChangePercent: 1.35,
      sector: 'Technology',
      weight: 28.5,
      lastUpdated: new Date()
    },
    {
      id: '2',
      symbol: 'MSFT',
      name: 'Microsoft Corp.',
      quantity: 25,
      avgPrice: 350.80,
      currentPrice: 342.56,
      marketValue: 8564.00,
      totalCost: 8770.00,
      unrealizedPnL: -206.00,
      unrealizedPnLPercent: -2.35,
      dayChange: -30.75,
      dayChangePercent: -0.36,
      sector: 'Technology',
      weight: 27.8,
      lastUpdated: new Date()
    },
    {
      id: '3',
      symbol: 'GOOGL',
      name: 'Alphabet Inc.',
      quantity: 15,
      avgPrice: 128.90,
      currentPrice: 134.12,
      marketValue: 2011.80,
      totalCost: 1933.50,
      unrealizedPnL: 78.30,
      unrealizedPnLPercent: 4.05,
      dayChange: 25.05,
      dayChangePercent: 1.26,
      sector: 'Communication',
      weight: 6.5,
      lastUpdated: new Date()
    },
    {
      id: '4',
      symbol: 'TSLA',
      name: 'Tesla Inc.',
      quantity: 20,
      avgPrice: 255.00,
      currentPrice: 245.78,
      marketValue: 4915.60,
      totalCost: 5100.00,
      unrealizedPnL: -184.40,
      unrealizedPnLPercent: -3.62,
      dayChange: -178.40,
      dayChangePercent: -3.51,
      sector: 'Consumer Cyclical',
      weight: 16.0,
      lastUpdated: new Date()
    },
    {
      id: '5',
      symbol: 'NVDA',
      name: 'NVIDIA Corp.',
      quantity: 12,
      avgPrice: 485.50,
      currentPrice: 498.32,
      marketValue: 5979.84,
      totalCost: 5826.00,
      unrealizedPnL: 153.84,
      unrealizedPnLPercent: 2.64,
      dayChange: 149.40,
      dayChangePercent: 2.57,
      sector: 'Technology',
      weight: 19.4,
      lastUpdated: new Date()
    }
  ]

  // Initialize portfolio data
  useEffect(() => {
    setPositions(samplePositions)

    // Calculate portfolio metrics
    const totalValue = samplePositions.reduce((sum, pos) => sum + pos.marketValue, 0)
    const totalCost = samplePositions.reduce((sum, pos) => sum + pos.totalCost, 0)
    const totalPnL = totalValue - totalCost
    const dayChange = samplePositions.reduce((sum, pos) => sum + pos.dayChange, 0)

    setMetrics({
      totalValue,
      totalCost,
      totalPnL,
      totalPnLPercent: (totalPnL / totalCost) * 100,
      dayChange,
      dayChangePercent: (dayChange / (totalValue - dayChange)) * 100,
      cashBalance: 5284.36,
      buyingPower: 15853.08,
      dividendYield: 1.85,
      beta: 1.12
    })
  }, [])

  // Real-time price simulation
  useEffect(() => {
    const updatePrices = () => {
      setPositions(prev => prev.map(pos => {
        const priceChange = (Math.random() - 0.5) * (pos.currentPrice * 0.02)
        const newPrice = Math.max(0.01, pos.currentPrice + priceChange)
        const newMarketValue = newPrice * pos.quantity
        const newDayChange = (newPrice - pos.avgPrice) * pos.quantity

        return {
          ...pos,
          currentPrice: newPrice,
          marketValue: newMarketValue,
          unrealizedPnL: newMarketValue - pos.totalCost,
          unrealizedPnLPercent: ((newMarketValue - pos.totalCost) / pos.totalCost) * 100,
          dayChange: newDayChange,
          dayChangePercent: (newDayChange / pos.totalCost) * 100,
          lastUpdated: new Date()
        }
      }))
      setLastUpdate(new Date())
    }

    const interval = setInterval(updatePrices, 10000) // Update every 10 seconds
    return () => clearInterval(interval)
  }, [])

  const refreshPortfolio = () => {
    setIsLoading(true)
    setTimeout(() => {
      setLastUpdate(new Date())
      setIsLoading(false)
    }, 1000)
  }

  const getPositionIcon = (pnlPercent: number) => {
    if (pnlPercent > 0) return <TrendingUp className="h-4 w-4 text-bullish-400" />
    if (pnlPercent < 0) return <TrendingDown className="h-4 w-4 text-bearish-400" />
    return <Activity className="h-4 w-4 text-gray-400" />
  }

  const getSectorColor = (sector: string) => {
    const colors: { [key: string]: string } = {
      'Technology': 'bg-blue-600',
      'Communication': 'bg-purple-600',
      'Consumer Cyclical': 'bg-green-600',
      'Healthcare': 'bg-red-600',
      'Financial': 'bg-yellow-600',
      'Energy': 'bg-orange-600'
    }
    return colors[sector] || 'bg-gray-600'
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
          <h1 className="text-3xl font-bold text-white mb-2">Portfolio</h1>
          <p className="text-gray-400">Comprehensive portfolio tracking and analysis</p>
        </div>
        <div className="flex items-center space-x-4">
          {/* Timeframe Selector */}
          <div className="flex bg-dark-800 rounded-lg p-1">
            {timeframes.map(tf => (
              <button
                key={tf}
                onClick={() => setSelectedTimeframe(tf)}
                className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                  selectedTimeframe === tf
                    ? 'bg-primary-600 text-white'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                {tf}
              </button>
            ))}
          </div>

          <button
            onClick={refreshPortfolio}
            disabled={isLoading}
            className="flex items-center space-x-2 bg-primary-600 hover:bg-primary-700 disabled:bg-primary-800 px-4 py-2 rounded-lg font-medium transition-colors"
          >
            <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>

          <div className="text-right">
            <div className="text-xs text-gray-400">Last Update</div>
            <div className="text-sm text-white">{lastUpdate.toLocaleTimeString()}</div>
          </div>
        </div>
      </motion.div>

      {/* Portfolio Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="card"
        >
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-primary-600 rounded-lg">
              <Briefcase className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-300">Total Value</h3>
              <p className="text-xl font-bold text-white">${metrics.totalValue.toLocaleString()}</p>
            </div>
          </div>
          <div className={`text-sm flex items-center ${
            metrics.totalPnL >= 0 ? 'text-bullish-400' : 'text-bearish-400'
          }`}>
            {metrics.totalPnL >= 0 ? <ArrowUpRight className="h-4 w-4 mr-1" /> : <ArrowDownRight className="h-4 w-4 mr-1" />}
            ${Math.abs(metrics.totalPnL).toLocaleString()} ({metrics.totalPnLPercent >= 0 ? '+' : ''}{metrics.totalPnLPercent.toFixed(2)}%)
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="card"
        >
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-bullish-600 rounded-lg">
              <TrendingUp className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-300">Day Change</h3>
              <p className="text-xl font-bold text-white">${metrics.dayChange.toLocaleString()}</p>
            </div>
          </div>
          <div className={`text-sm flex items-center ${
            metrics.dayChangePercent >= 0 ? 'text-bullish-400' : 'text-bearish-400'
          }`}>
            {metrics.dayChangePercent >= 0 ? <ArrowUpRight className="h-4 w-4 mr-1" /> : <ArrowDownRight className="h-4 w-4 mr-1" />}
            {metrics.dayChangePercent >= 0 ? '+' : ''}{metrics.dayChangePercent.toFixed(2)}%
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="card"
        >
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-green-600 rounded-lg">
              <DollarSign className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-300">Cash Balance</h3>
              <p className="text-xl font-bold text-white">${metrics.cashBalance.toLocaleString()}</p>
            </div>
          </div>
          <div className="text-sm text-gray-400">
            Buying Power: ${metrics.buyingPower.toLocaleString()}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          className="card"
        >
          <div className="flex items-center space-x-3 mb-4">
            <div className="p-2 bg-purple-600 rounded-lg">
              <Target className="h-5 w-5 text-white" />
            </div>
            <div>
              <h3 className="text-sm font-medium text-gray-300">Portfolio Beta</h3>
              <p className="text-xl font-bold text-white">{metrics.beta.toFixed(2)}</p>
            </div>
          </div>
          <div className="text-sm text-gray-400">
            Dividend Yield: {metrics.dividendYield.toFixed(2)}%
          </div>
        </motion.div>
      </div>

      {/* Holdings Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
        className="card"
      >
        <div className="card-header">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-white">Current Positions</h2>
            <div className="text-sm text-gray-400">{positions.length} positions</div>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-dark-700">
                <th className="text-left text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Symbol</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Quantity</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Avg Price</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Current Price</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Market Value</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Unrealized P&L</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Day Change</th>
                <th className="text-right text-xs font-medium text-gray-400 uppercase tracking-wider py-3">Weight</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-dark-700">
              {positions.map((position, index) => (
                <motion.tr
                  key={position.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.3, delay: 0.6 + index * 0.1 }}
                  className="hover:bg-dark-700/50 transition-colors"
                >
                  <td className="py-4">
                    <div className="flex items-center space-x-3">
                      <div className={`w-2 h-8 rounded ${getSectorColor(position.sector)}`} />
                      <div>
                        <div className="font-semibold text-white">{position.symbol}</div>
                        <div className="text-xs text-gray-400 truncate max-w-32">{position.name}</div>
                      </div>
                    </div>
                  </td>
                  <td className="py-4 text-right text-white font-medium">{position.quantity}</td>
                  <td className="py-4 text-right text-white">${position.avgPrice.toFixed(2)}</td>
                  <td className="py-4 text-right text-white font-medium">${position.currentPrice.toFixed(2)}</td>
                  <td className="py-4 text-right text-white font-bold">${position.marketValue.toLocaleString()}</td>
                  <td className="py-4 text-right">
                    <div className={`flex items-center justify-end space-x-1 ${
                      position.unrealizedPnL >= 0 ? 'text-bullish-400' : 'text-bearish-400'
                    }`}>
                      {getPositionIcon(position.unrealizedPnLPercent)}
                      <div>
                        <div className="font-medium">${Math.abs(position.unrealizedPnL).toLocaleString()}</div>
                        <div className="text-xs">
                          {position.unrealizedPnLPercent >= 0 ? '+' : ''}{position.unrealizedPnLPercent.toFixed(2)}%
                        </div>
                      </div>
                    </div>
                  </td>
                  <td className="py-4 text-right">
                    <div className={`${
                      position.dayChangePercent >= 0 ? 'text-bullish-400' : 'text-bearish-400'
                    }`}>
                      <div className="font-medium">${Math.abs(position.dayChange).toLocaleString()}</div>
                      <div className="text-xs">
                        {position.dayChangePercent >= 0 ? '+' : ''}{position.dayChangePercent.toFixed(2)}%
                      </div>
                    </div>
                  </td>
                  <td className="py-4 text-right">
                    <div className="flex items-center justify-end space-x-2">
                      <div className="text-white font-medium">{position.weight.toFixed(1)}%</div>
                      <div className="w-12 bg-dark-600 rounded-full h-2">
                        <div
                          className="bg-primary-600 h-2 rounded-full"
                          style={{ width: `${Math.min(position.weight, 100)}%` }}
                        />
                      </div>
                    </div>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </motion.div>
    </div>
  )
}

export default Portfolio