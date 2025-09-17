import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { TrendingUp, TrendingDown, DollarSign, Clock, BarChart3, RefreshCw, AlertTriangle, CheckCircle, Target, Activity } from 'lucide-react'
import EnhancedChartNova from '@/components/charts/EnhancedChartNova'
import MarketDataService from '../services/MarketDataService'

interface WatchlistItem {
  symbol: string
  name: string
  price: number
  change: number
  changePercent: number
  volume: number
  high: number
  low: number
  marketCap?: string
  sector?: string
}

interface Order {
  id: string
  symbol: string
  type: 'buy' | 'sell'
  quantity: number
  price: number
  status: 'pending' | 'filled' | 'cancelled'
  timestamp: Date
  value: number
}

const Trading: React.FC = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('AAPL')
  const [orderType, setOrderType] = useState<'buy' | 'sell'>('buy')
  const [orderStyle, setOrderStyle] = useState<'market' | 'limit'>('limit')
  const [quantity, setQuantity] = useState('')
  const [price, setPrice] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([])
  const [openOrders, setOpenOrders] = useState<Order[]>([])
  const [tradeHistory, setTradeHistory] = useState<Order[]>([])

  const marketDataService = MarketDataService.getInstance()

  // Enhanced watchlist with more symbols and real-time data simulation
  const defaultWatchlist: WatchlistItem[] = [
    { symbol: 'AAPL', name: 'Apple Inc.', price: 175.43, change: 2.34, changePercent: 1.35, volume: 45678920, high: 177.50, low: 173.20, marketCap: '2.7T', sector: 'Technology' },
    { symbol: 'MSFT', name: 'Microsoft Corp.', price: 342.56, change: -1.23, changePercent: -0.36, volume: 28945620, high: 345.80, low: 340.10, marketCap: '2.5T', sector: 'Technology' },
    { symbol: 'GOOGL', name: 'Alphabet Inc.', price: 134.12, change: 1.67, changePercent: 1.26, volume: 19847350, high: 135.90, low: 132.45, marketCap: '1.7T', sector: 'Communication' },
    { symbol: 'TSLA', name: 'Tesla Inc.', price: 245.78, change: -8.92, changePercent: -3.51, volume: 67894520, high: 255.40, low: 243.10, marketCap: '780B', sector: 'Consumer Cyclical' },
    { symbol: 'NVDA', name: 'NVIDIA Corp.', price: 498.32, change: 12.45, changePercent: 2.57, volume: 34526780, high: 502.80, low: 485.60, marketCap: '1.2T', sector: 'Technology' },
    { symbol: 'SPY', name: 'SPDR S&P 500 ETF', price: 412.35, change: 1.85, changePercent: 0.45, volume: 89547620, high: 413.90, low: 410.20, marketCap: '370B', sector: 'ETF' },
    { symbol: 'BTC-USD', name: 'Bitcoin', price: 43250.00, change: 1250.50, changePercent: 2.98, volume: 28594763000, high: 44100.00, low: 42180.00, marketCap: '850B', sector: 'Crypto' },
    { symbol: 'ETH-USD', name: 'Ethereum', price: 2650.75, change: -125.25, changePercent: -4.51, volume: 15947582000, high: 2780.00, low: 2620.30, marketCap: '320B', sector: 'Crypto' },
  ]

  const sampleOrders: Order[] = [
    {
      id: '1',
      symbol: 'AAPL',
      type: 'buy',
      quantity: 10,
      price: 170.00,
      status: 'pending',
      timestamp: new Date(Date.now() - 15 * 60 * 1000),
      value: 1700.00
    },
    {
      id: '2',
      symbol: 'MSFT',
      type: 'sell',
      quantity: 5,
      price: 350.00,
      status: 'pending',
      timestamp: new Date(Date.now() - 45 * 60 * 1000),
      value: 1750.00
    },
    {
      id: '3',
      symbol: 'TSLA',
      type: 'buy',
      quantity: 20,
      price: 240.00,
      status: 'filled',
      timestamp: new Date(Date.now() - 2 * 60 * 60 * 1000),
      value: 4800.00
    },
  ]

  // Initialize data on component mount
  useEffect(() => {
    setWatchlist(defaultWatchlist)
    setOpenOrders(sampleOrders.filter(order => order.status === 'pending'))
    setTradeHistory(sampleOrders.filter(order => order.status === 'filled'))
  }, [])

  // Real-time data simulation
  useEffect(() => {
    const updateMarketData = () => {
      setWatchlist(prev => prev.map(item => ({
        ...item,
        price: item.price + (Math.random() - 0.5) * (item.price * 0.02),
        change: item.change + (Math.random() - 0.5) * 2,
        changePercent: item.changePercent + (Math.random() - 0.5) * 0.5
      })))
      setLastUpdate(new Date())
    }

    const interval = setInterval(updateMarketData, 15000) // Update every 15 seconds
    return () => clearInterval(interval)
  }, [])

  // Auto-update price field when symbol changes
  useEffect(() => {
    const selectedStock = watchlist.find(item => item.symbol === selectedSymbol)
    if (selectedStock && orderStyle === 'limit') {
      setPrice(selectedStock.price.toFixed(2))
    }
  }, [selectedSymbol, watchlist, orderStyle])

  const handlePlaceOrder = (e: React.FormEvent) => {
    e.preventDefault()
    if (!quantity || !selectedSymbol) return

    setIsLoading(true)

    const orderPrice = orderStyle === 'market' ?
      watchlist.find(item => item.symbol === selectedSymbol)?.price || 0 :
      parseFloat(price)

    const newOrder: Order = {
      id: Date.now().toString(),
      symbol: selectedSymbol,
      type: orderType,
      quantity: parseInt(quantity),
      price: orderPrice,
      status: Math.random() > 0.8 ? 'filled' : 'pending', // 80% chance of pending, 20% filled
      timestamp: new Date(),
      value: orderPrice * parseInt(quantity)
    }

    // Simulate order processing delay
    setTimeout(() => {
      if (newOrder.status === 'filled') {
        setTradeHistory(prev => [newOrder, ...prev])
      } else {
        setOpenOrders(prev => [newOrder, ...prev])
      }

      setQuantity('')
      if (orderStyle === 'market') setPrice('')
      setIsLoading(false)
    }, 1500)
  }

  const handleCancelOrder = (orderId: string) => {
    setOpenOrders(prev => prev.filter(order => order.id !== orderId))
  }

  const getCurrentPrice = (symbol: string) => {
    return watchlist.find(item => item.symbol === symbol)?.price || 0
  }

  const getOrderStatusIcon = (status: string) => {
    switch (status) {
      case 'filled': return <CheckCircle className="h-4 w-4 text-bullish-400" />
      case 'pending': return <Clock className="h-4 w-4 text-yellow-400" />
      case 'cancelled': return <AlertTriangle className="h-4 w-4 text-bearish-400" />
      default: return <Activity className="h-4 w-4 text-gray-400" />
    }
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
          <h1 className="text-3xl font-bold text-white mb-2">Professional Trading</h1>
          <p className="text-gray-400">Advanced trading interface with real-time market data</p>
        </div>
        <div className="flex items-center space-x-4">
          <button
            onClick={() => setWatchlist(defaultWatchlist)}
            className="flex items-center space-x-2 bg-primary-600 hover:bg-primary-700 px-4 py-2 rounded-lg font-medium transition-colors"
          >
            <RefreshCw className="h-4 w-4" />
            <span>Refresh Data</span>
          </button>
          <div className="text-right">
            <div className="text-xs text-gray-400">Last Update</div>
            <div className="text-sm text-white">{lastUpdate.toLocaleTimeString()}</div>
          </div>
        </div>
      </motion.div>

      {/* Main Trading Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Enhanced Watchlist */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.1 }}
          className="card"
        >
          <div className="card-header">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-white">Market Watchlist</h2>
              <div className="text-xs text-gray-400">{watchlist.length} assets</div>
            </div>
          </div>

          <div className="space-y-2 max-h-96 overflow-y-auto custom-scrollbar">
            {watchlist.map((stock) => (
              <div
                key={stock.symbol}
                onClick={() => setSelectedSymbol(stock.symbol)}
                className={`p-3 rounded-lg cursor-pointer transition-all duration-200 hover:scale-[1.02] ${
                  selectedSymbol === stock.symbol
                    ? 'bg-primary-600/20 border border-primary-600 shadow-lg'
                    : 'bg-dark-700 hover:bg-dark-600 border border-transparent'
                }`}
              >
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <span className="font-semibold text-white text-sm">{stock.symbol}</span>
                    {stock.sector && (
                      <span className="ml-2 text-xs bg-gray-600 text-gray-200 px-2 py-0.5 rounded">
                        {stock.sector}
                      </span>
                    )}
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-medium text-white">
                      ${stock.price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </div>
                    {stock.marketCap && (
                      <div className="text-xs text-gray-400">{stock.marketCap}</div>
                    )}
                  </div>
                </div>

                <div className="flex justify-between items-center mb-1">
                  <span className="text-xs text-gray-400 truncate max-w-32">{stock.name}</span>
                  <span className={`text-xs flex items-center font-medium ${
                    stock.change >= 0 ? 'text-bullish-400' : 'text-bearish-400'
                  }`}>
                    {stock.change >= 0 ? <TrendingUp className="h-3 w-3 mr-1" /> : <TrendingDown className="h-3 w-3 mr-1" />}
                    {stock.changePercent >= 0 ? '+' : ''}{stock.changePercent.toFixed(2)}%
                  </span>
                </div>

                <div className="flex justify-between text-xs text-gray-400">
                  <span>Vol: {(stock.volume / 1000000).toFixed(1)}M</span>
                  <span>H: ${stock.high.toFixed(2)} L: ${stock.low.toFixed(2)}</span>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Chart Area */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="lg:col-span-2"
        >
          <EnhancedChartNova
            symbol={selectedSymbol}
            timeframe="1h"
            height={500}
            className="rounded-lg"
            enableIndicators={true}
            enableDrawingTools={true}
          />
        </motion.div>

        {/* Enhanced Order Panel */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="space-y-6"
        >
          {/* Place Order */}
          <div className="card">
            <div className="card-header">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-white">Place Order</h2>
                <div className="text-xs text-gray-400">
                  Current: ${getCurrentPrice(selectedSymbol).toFixed(2)}
                </div>
              </div>
            </div>

            <form onSubmit={handlePlaceOrder} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Symbol</label>
                <input
                  type="text"
                  value={selectedSymbol}
                  onChange={(e) => setSelectedSymbol(e.target.value.toUpperCase())}
                  className="input w-full font-mono"
                  placeholder="AAPL"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Order Side</label>
                <div className="flex space-x-2">
                  <button
                    type="button"
                    onClick={() => setOrderType('buy')}
                    className={`flex-1 py-2 px-4 rounded-lg font-medium transition-colors ${
                      orderType === 'buy'
                        ? 'bg-bullish-600 text-white shadow-lg'
                        : 'bg-dark-700 text-gray-300 hover:bg-dark-600'
                    }`}
                  >
                    BUY
                  </button>
                  <button
                    type="button"
                    onClick={() => setOrderType('sell')}
                    className={`flex-1 py-2 px-4 rounded-lg font-medium transition-colors ${
                      orderType === 'sell'
                        ? 'bg-bearish-600 text-white shadow-lg'
                        : 'bg-dark-700 text-gray-300 hover:bg-dark-600'
                    }`}
                  >
                    SELL
                  </button>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Order Style</label>
                <div className="flex space-x-2">
                  <button
                    type="button"
                    onClick={() => setOrderStyle('market')}
                    className={`flex-1 py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
                      orderStyle === 'market'
                        ? 'bg-blue-600 text-white'
                        : 'bg-dark-700 text-gray-300 hover:bg-dark-600'
                    }`}
                  >
                    Market
                  </button>
                  <button
                    type="button"
                    onClick={() => setOrderStyle('limit')}
                    className={`flex-1 py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
                      orderStyle === 'limit'
                        ? 'bg-blue-600 text-white'
                        : 'bg-dark-700 text-gray-300 hover:bg-dark-600'
                    }`}
                  >
                    Limit
                  </button>
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Quantity</label>
                <input
                  type="number"
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  className="input w-full"
                  placeholder="100"
                  min="1"
                  required
                />
              </div>

              {orderStyle === 'limit' && (
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-2">Limit Price</label>
                  <input
                    type="number"
                    value={price}
                    onChange={(e) => setPrice(e.target.value)}
                    className="input w-full"
                    placeholder="0.00"
                    step="0.01"
                    required
                  />
                </div>
              )}

              {/* Order Value Preview */}
              {quantity && (orderStyle === 'market' || price) && (
                <div className="bg-dark-700 rounded-lg p-3">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-400">Estimated Value:</span>
                    <span className="text-white font-medium">
                      ${((orderStyle === 'market' ? getCurrentPrice(selectedSymbol) : parseFloat(price) || 0) * parseInt(quantity)).toLocaleString()}
                    </span>
                  </div>
                </div>
              )}

              <button
                type="submit"
                disabled={isLoading || !quantity || (orderStyle === 'limit' && !price)}
                className={`w-full py-3 px-4 rounded-lg font-bold transition-all disabled:opacity-50 disabled:cursor-not-allowed ${
                  orderType === 'buy'
                    ? 'bg-bullish-600 hover:bg-bullish-700 text-white shadow-lg hover:shadow-bullish-600/25'
                    : 'bg-bearish-600 hover:bg-bearish-700 text-white shadow-lg hover:shadow-bearish-600/25'
                }`}
              >
                {isLoading ? (
                  <div className="flex items-center justify-center space-x-2">
                    <RefreshCw className="h-4 w-4 animate-spin" />
                    <span>Processing...</span>
                  </div>
                ) : (
                  `${orderType.toUpperCase()} ${selectedSymbol}`
                )}
              </button>
            </form>
          </div>

          {/* Open Orders & Trade History */}
          <div className="space-y-4">
            {/* Open Orders */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold text-white">Open Orders</h2>
                  <div className="text-xs text-gray-400">{openOrders.length} active</div>
                </div>
              </div>

              <div className="space-y-2 max-h-64 overflow-y-auto custom-scrollbar">
                {openOrders.length > 0 ? (
                  openOrders.map((order) => (
                    <div key={order.id} className="p-3 bg-dark-700 rounded-lg border border-dark-600">
                      <div className="flex justify-between items-start mb-2">
                        <div className="flex items-center space-x-2">
                          <span className="font-semibold text-white">{order.symbol}</span>
                          <span className={`text-xs px-2 py-1 rounded font-medium ${
                            order.type === 'buy' ? 'bg-bullish-600/20 text-bullish-400' : 'bg-bearish-600/20 text-bearish-400'
                          }`}>
                            {order.type.toUpperCase()}
                          </span>
                        </div>
                        <button
                          onClick={() => handleCancelOrder(order.id)}
                          className="text-xs text-gray-400 hover:text-bearish-400 transition-colors"
                        >
                          Cancel
                        </button>
                      </div>
                      <div className="text-sm text-gray-400 space-y-1">
                        <div className="flex justify-between">
                          <span>{order.quantity} shares @ ${order.price.toFixed(2)}</span>
                          <span className="font-medium">${order.value.toLocaleString()}</span>
                        </div>
                        <div className="flex items-center justify-between">
                          <div className="flex items-center">
                            {getOrderStatusIcon(order.status)}
                            <span className="ml-1 text-xs">{order.status.toUpperCase()}</span>
                          </div>
                          <span className="text-xs">{order.timestamp.toLocaleTimeString()}</span>
                        </div>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-6">
                    <Target className="h-8 w-8 text-gray-600 mx-auto mb-2" />
                    <p className="text-gray-400 text-sm">No open orders</p>
                  </div>
                )}
              </div>
            </div>

            {/* Recent Trades */}
            <div className="card">
              <div className="card-header">
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold text-white">Recent Trades</h2>
                  <div className="text-xs text-gray-400">{tradeHistory.length} filled</div>
                </div>
              </div>

              <div className="space-y-2 max-h-48 overflow-y-auto custom-scrollbar">
                {tradeHistory.length > 0 ? (
                  tradeHistory.slice(0, 5).map((trade) => (
                    <div key={trade.id} className="p-3 bg-dark-700/50 rounded-lg border border-dark-600">
                      <div className="flex justify-between items-start mb-1">
                        <div className="flex items-center space-x-2">
                          <span className="font-medium text-white text-sm">{trade.symbol}</span>
                          <span className={`text-xs px-1.5 py-0.5 rounded ${
                            trade.type === 'buy' ? 'bg-bullish-600/20 text-bullish-400' : 'bg-bearish-600/20 text-bearish-400'
                          }`}>
                            {trade.type.toUpperCase()}
                          </span>
                        </div>
                        <CheckCircle className="h-4 w-4 text-bullish-400" />
                      </div>
                      <div className="text-xs text-gray-400 flex justify-between">
                        <span>{trade.quantity} @ ${trade.price.toFixed(2)}</span>
                        <span>${trade.value.toLocaleString()}</span>
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {trade.timestamp.toLocaleString()}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-4">
                    <Activity className="h-6 w-6 text-gray-600 mx-auto mb-2" />
                    <p className="text-gray-400 text-xs">No trades yet</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  )
}

export default Trading