/**
 * Enhanced Trading Page with Nova Trader Integration
 *
 * Provides a comprehensive trading interface that combines real-time data
 * from Nova Trader with the existing chart functionality.
 */

import React, { useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Activity,
  BarChart3,
  Power,
  PowerOff,
  AlertTriangle,
  RefreshCw,
  Target,
  Zap,
} from 'lucide-react'
import { EngineControl } from '../components/trading/EngineControl'
import {
  useTradingStore,
  useEngineRunning,
  useEngineHealthy,
  useConnectionStatus,
  useTotalPnL,
} from '../stores/tradingStore'

interface TradingStatsProps {
  title: string
  value: string
  change?: string
  changePercent?: string
  icon: React.ReactNode
  isPositive?: boolean
  isLoading?: boolean
}

const TradingStat: React.FC<TradingStatsProps> = ({
  title,
  value,
  change,
  changePercent,
  icon,
  isPositive = true,
  isLoading = false,
}) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className="bg-dark-800 border border-dark-700 rounded-lg p-6"
  >
    <div className="flex items-center justify-between mb-4">
      <div className={`p-3 rounded-lg ${isPositive ? 'bg-bullish-600/20' : 'bg-bearish-600/20'}`}>
        {isLoading ? (
          <RefreshCw className="h-6 w-6 text-gray-400 animate-spin" />
        ) : (
          <div className={`${isPositive ? 'text-bullish-400' : 'text-bearish-400'}`}>
            {icon}
          </div>
        )}
      </div>
    </div>
    <div>
      <h3 className="text-gray-400 text-sm font-medium mb-1">{title}</h3>
      <p className="text-2xl font-bold text-white mb-1">
        {isLoading ? '...' : value}
      </p>
      {change && (
        <p className={`text-sm ${isPositive ? 'text-bullish-400' : 'text-bearish-400'}`}>
          {change} <span className="text-gray-500">{changePercent}</span>
        </p>
      )}
    </div>
  </motion.div>
)

interface OrderBookEntryProps {
  price: number
  quantity: number
  side: 'bid' | 'ask'
  total: number
}

const OrderBookEntry: React.FC<OrderBookEntryProps> = ({ price, quantity, side, total }) => (
  <div className="flex items-center justify-between py-1">
    <span className={`text-sm font-mono ${side === 'bid' ? 'text-bullish-400' : 'text-bearish-400'}`}>
      {price.toFixed(2)}
    </span>
    <span className="text-sm text-gray-400">{quantity.toFixed(0)}</span>
    <span className="text-sm text-gray-500">{total.toFixed(0)}</span>
  </div>
)

const TradingNova: React.FC = () => {
  const {
    engineStatus,
    positions,
    orders,
    marketData,
    isLoading,
    lastError,
    initializeConnections,
    subscribeToMarketData,
  } = useTradingStore()

  const isRunning = useEngineRunning()
  const isHealthy = useEngineHealthy()
  const connectionStatus = useConnectionStatus()
  const totalPnL = useTotalPnL()

  // Initialize connections on mount
  useEffect(() => {
    initializeConnections()
  }, [initializeConnections])

  // Subscribe to market data for common symbols
  useEffect(() => {
    if (connectionStatus.healthy) {
      subscribeToMarketData(['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'BTC-USD', 'ETH-USD'])
    }
  }, [connectionStatus.healthy, subscribeToMarketData])

  // Generate mock order book data (in real implementation, this would come from Nova Trader)
  const generateOrderBook = () => {
    const basePrice = 175.50
    const bids = []
    const asks = []

    for (let i = 0; i < 10; i++) {
      bids.push({
        price: basePrice - (i * 0.01),
        quantity: Math.random() * 1000 + 100,
        total: 0
      })
      asks.push({
        price: basePrice + (i * 0.01),
        quantity: Math.random() * 1000 + 100,
        total: 0
      })
    }

    return { bids, asks }
  }

  const orderBook = generateOrderBook()

  const tradingStats = [
    {
      title: 'Total P&L',
      value: totalPnL !== 0 ? `${totalPnL >= 0 ? '+' : ''}$${totalPnL.toFixed(2)}` : '$0.00',
      change: 'All Time',
      changePercent: 'Total',
      icon: <DollarSign className="h-6 w-6" />,
      isPositive: totalPnL >= 0,
      isLoading: !connectionStatus.healthy,
    },
    {
      title: 'Open Positions',
      value: positions.length.toString(),
      change: positions.filter(p => p.unrealized_pnl > 0).length.toString(),
      changePercent: 'Winning',
      icon: <BarChart3 className="h-6 w-6" />,
      isPositive: true,
      isLoading: !connectionStatus.healthy,
    },
    {
      title: 'Active Orders',
      value: orders.length.toString(),
      change: orders.filter(o => o.status === 'pending').length.toString(),
      changePercent: 'Pending',
      icon: <Target className="h-6 w-6" />,
      isPositive: true,
      isLoading: !connectionStatus.healthy,
    },
    {
      title: 'Engine Status',
      value: isRunning ? 'RUNNING' : 'STOPPED',
      change: isHealthy ? 'Healthy' : 'Check Status',
      changePercent: 'System',
      icon: isRunning ? <Power className="h-6 w-6" /> : <PowerOff className="h-6 w-6" />,
      isPositive: isRunning && isHealthy,
      isLoading: false,
    },
  ]

  return (
    <div className="pt-5 pb-5 pl-5 pr-0 space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Nova Trading Interface</h1>
            <p className="text-gray-400">Advanced trading with real-time Nova Trader integration</p>
          </div>

          {/* Engine Status */}
          <div className={`flex items-center space-x-2 px-4 py-2 rounded-lg ${
            isRunning && isHealthy
              ? 'bg-bullish-400/20 text-bullish-400'
              : isRunning
              ? 'bg-yellow-400/20 text-yellow-400'
              : 'bg-gray-400/20 text-gray-400'
          }`}>
            <Zap className="h-4 w-4" />
            <span className="font-medium">
              {isRunning ? (isHealthy ? 'Engine Online' : 'Engine Issues') : 'Engine Offline'}
            </span>
          </div>
        </div>

        {/* Connection Warning */}
        {!connectionStatus.healthy && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="bg-yellow-400/20 border border-yellow-400/50 rounded-lg p-4 flex items-center space-x-3 mb-4"
          >
            <AlertTriangle className="h-5 w-5 text-yellow-400" />
            <span className="text-yellow-400">
              Nova Trader connection required for live trading. Some features may be limited.
            </span>
          </motion.div>
        )}
      </motion.div>

      {/* Trading Stats */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        {tradingStats.map((stat, index) => (
          <TradingStat key={stat.title} {...stat} />
        ))}
      </motion.div>

      {/* Main Trading Interface */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Engine Control - Full Width */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="lg:col-span-4"
        >
          <EngineControl />
        </motion.div>

        {/* Market Data */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="lg:col-span-2 bg-dark-800 border border-dark-700 rounded-lg p-6"
        >
          <div className="flex items-center justify-between mb-5">
            <h2 className="text-xl font-semibold text-white">Market Data</h2>
            <span className="text-xs text-gray-400">Real-time</span>
          </div>

          <div className="space-y-4">
            {connectionStatus.healthy ? (
              Array.from(marketData.entries()).slice(0, 6).map(([symbol, data]) => (
                <div key={symbol} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
                  <div>
                    <div className="font-semibold text-white">{symbol}</div>
                    <div className="text-sm text-gray-400">Real-time</div>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold text-white">${data.price.toFixed(2)}</div>
                    <div className={`text-sm flex items-center ${
                      data.change >= 0 ? 'text-bullish-400' : 'text-bearish-400'
                    }`}>
                      {data.change >= 0 ? (
                        <TrendingUp className="h-3 w-3 mr-1" />
                      ) : (
                        <TrendingDown className="h-3 w-3 mr-1" />
                      )}
                      {data.change >= 0 ? '+' : ''}{data.change.toFixed(2)} ({data.change_percent >= 0 ? '+' : ''}{data.change_percent.toFixed(2)}%)
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-8">
                <Activity className="h-12 w-12 text-gray-500 mx-auto mb-4" />
                <p className="text-gray-400">Connect to Nova Trader for live market data</p>
              </div>
            )}
          </div>
        </motion.div>

        {/* Order Book */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          className="lg:col-span-2 bg-dark-800 border border-dark-700 rounded-lg p-6"
        >
          <div className="flex items-center justify-between mb-5">
            <h2 className="text-xl font-semibold text-white">Order Book</h2>
            <span className="text-xs text-gray-400">AAPL</span>
          </div>

          <div className="space-y-2">
            {/* Header */}
            <div className="flex items-center justify-between text-xs text-gray-500 border-b border-dark-600 pb-2">
              <span>Price</span>
              <span>Size</span>
              <span>Total</span>
            </div>

            {/* Asks */}
            <div className="space-y-1">
              {orderBook.asks.slice(0, 5).reverse().map((ask, index) => (
                <OrderBookEntry key={`ask-${index}`} {...ask} side="ask" />
              ))}
            </div>

            {/* Spread */}
            <div className="text-center py-2 text-yellow-400 text-sm font-medium border-y border-dark-600">
              Spread: $0.02
            </div>

            {/* Bids */}
            <div className="space-y-1">
              {orderBook.bids.slice(0, 5).map((bid, index) => (
                <OrderBookEntry key={`bid-${index}`} {...bid} side="bid" />
              ))}
            </div>
          </div>
        </motion.div>
      </div>

      {/* Chart Placeholder */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
        className="bg-dark-800 border border-dark-700 rounded-lg p-6"
      >
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-xl font-semibold text-white">Trading Chart</h2>
          <p className="text-gray-400 text-sm">ChartNova integration ready</p>
        </div>

        <div className="h-96 bg-dark-700 rounded-lg flex items-center justify-center">
          <div className="text-center">
            <Activity className="h-12 w-12 text-gray-500 mx-auto mb-4" />
            <p className="text-gray-400">Advanced charting with Nova Trader data</p>
            <p className="text-gray-500 text-sm mt-2">Connect to Nova Trader for real-time market data and trading signals</p>
          </div>
        </div>
      </motion.div>
    </div>
  )
}

export default TradingNova