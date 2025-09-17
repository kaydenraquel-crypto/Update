import React from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Activity,
  BarChart3,
  PieChart
} from 'lucide-react'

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
  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h1 className="text-3xl font-bold text-white mb-2">Dashboard</h1>
        <p className="text-gray-400">Welcome back! Here's your trading overview.</p>
      </motion.div>

      {/* Quick Stats Grid */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        {quickStats.map((stat, index) => {
          const Icon = stat.icon
          return (
            <motion.div
              key={stat.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.1 + index * 0.1 }}
              className="card hover:bg-dark-700 transition-colors duration-200"
            >
              <div className="flex items-center justify-between mb-4">
                <div className={`p-3 rounded-lg ${stat.isPositive ? 'bg-bullish-600/20' : 'bg-bearish-600/20'}`}>
                  <Icon className={`h-6 w-6 ${stat.isPositive ? 'text-bullish-400' : 'text-bearish-400'}`} />
                </div>
              </div>
              <div>
                <h3 className="text-gray-400 text-sm font-medium mb-1">{stat.title}</h3>
                <p className="text-2xl font-bold text-white mb-1">{stat.value}</p>
                <p className={`text-sm ${stat.isPositive ? 'text-bullish-400' : 'text-bearish-400'}`}>
                  {stat.change} <span className="text-gray-500">{stat.changePercent}</span>
                </p>
              </div>
            </motion.div>
          )
        })}
      </motion.div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chart Area - This will integrate ChartNova */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="lg:col-span-2 card"
        >
          <div className="card-header">
            <h2 className="text-xl font-semibold text-white">Market Chart</h2>
            <p className="text-gray-400 text-sm">Real-time price action</p>
          </div>

          {/* Placeholder for ChartNova integration */}
          <div className="h-96 bg-dark-700 rounded-lg flex items-center justify-center">
            <div className="text-center">
              <Activity className="h-12 w-12 text-gray-500 mx-auto mb-4" />
              <p className="text-gray-400">ChartNova will be integrated here</p>
              <p className="text-gray-500 text-sm mt-2">Interactive trading charts with real-time data</p>
            </div>
          </div>
        </motion.div>

        {/* Top Movers */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          className="card"
        >
          <div className="card-header">
            <h2 className="text-xl font-semibold text-white">Top Movers</h2>
            <p className="text-gray-400 text-sm">Today's biggest moves</p>
          </div>

          <div className="space-y-4">
            {topMovers.map((stock, index) => (
              <motion.div
                key={stock.symbol}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: 0.5 + index * 0.1 }}
                className="flex items-center justify-between p-3 bg-dark-700 rounded-lg hover:bg-dark-600 transition-colors duration-200 cursor-pointer"
              >
                <div>
                  <div className="font-semibold text-white">{stock.symbol}</div>
                  <div className="text-sm text-gray-400">{stock.name}</div>
                </div>
                <div className="text-right">
                  <div className="font-semibold text-white">${stock.price}</div>
                  <div className={`text-sm flex items-center ${stock.change >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>
                    {stock.change >= 0 ? <TrendingUp className="h-3 w-3 mr-1" /> : <TrendingDown className="h-3 w-3 mr-1" />}
                    {stock.change >= 0 ? '+' : ''}{stock.change} ({stock.changePercent >= 0 ? '+' : ''}{stock.changePercent}%)
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Recent Activity */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
        className="card"
      >
        <div className="card-header">
          <h2 className="text-xl font-semibold text-white">Recent Activity</h2>
          <p className="text-gray-400 text-sm">Your latest trades and transactions</p>
        </div>

        <div className="space-y-3">
          {[1, 2, 3].map((_, index) => (
            <div key={index} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
              <div className="flex items-center space-x-3">
                <div className="w-8 h-8 bg-bullish-600 rounded-full flex items-center justify-center">
                  <TrendingUp className="h-4 w-4 text-white" />
                </div>
                <div>
                  <div className="text-white font-medium">Bought AAPL</div>
                  <div className="text-gray-400 text-sm">10 shares at $175.43</div>
                </div>
              </div>
              <div className="text-right">
                <div className="text-white font-medium">$1,754.30</div>
                <div className="text-gray-400 text-sm">2 minutes ago</div>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}

export default Dashboard