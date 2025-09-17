import React, { useState } from 'react'
import { motion } from 'framer-motion'
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  BarChart3,
  AlertTriangle,
  Shield,
  Target,
  Activity,
  Zap,
  Brain
} from 'lucide-react'

const Analytics: React.FC = () => {
  const [selectedPeriod, setSelectedPeriod] = useState('1M')

  const portfolioMetrics = {
    totalValue: 487650.32,
    dayChange: 12847.65,
    dayChangePercent: 2.71,
    totalReturn: 87650.32,
    totalReturnPercent: 21.9,
    sharpeRatio: 1.85,
    maxDrawdown: -12.4,
    volatility: 18.7,
    beta: 1.12,
    var95: -8.2
  }

  const riskMetrics = [
    { name: 'Portfolio VaR', value: '-$39,828', change: -2.3, level: 'medium' },
    { name: 'Beta', value: '1.12', change: 0.05, level: 'low' },
    { name: 'Volatility', value: '18.7%', change: -1.2, level: 'medium' },
    { name: 'Sharpe Ratio', value: '1.85', change: 0.08, level: 'low' },
    { name: 'Max Drawdown', value: '-12.4%', change: 1.1, level: 'high' },
    { name: 'Correlation', value: '0.76', change: -0.03, level: 'low' }
  ]

  const performanceData = [
    { period: '1D', return: 2.71, benchmark: 1.82 },
    { period: '1W', return: 5.24, benchmark: 3.45 },
    { period: '1M', return: 8.91, benchmark: 6.12 },
    { period: '3M', return: 15.67, benchmark: 11.24 },
    { period: '6M', return: 21.90, benchmark: 14.78 },
    { period: '1Y', return: 28.45, benchmark: 19.33 }
  ]

  const sectorAllocation = [
    { sector: 'Technology', allocation: 35.2, performance: 12.4, color: '#3b82f6' },
    { sector: 'Healthcare', allocation: 18.7, performance: -2.1, color: '#ef4444' },
    { sector: 'Financial', allocation: 15.3, performance: 8.9, color: '#10b981' },
    { sector: 'Consumer', allocation: 12.8, performance: 5.2, color: '#f59e0b' },
    { sector: 'Energy', allocation: 10.1, performance: -5.4, color: '#8b5cf6' },
    { sector: 'Other', allocation: 7.9, performance: 3.1, color: '#6b7280' }
  ]

  const aiInsights = [
    {
      type: 'opportunity',
      title: 'Technology Sector Momentum',
      description: 'SuperNova AI detects strong momentum in semiconductor stocks with 87% confidence',
      confidence: 87,
      action: 'Consider increasing tech allocation'
    },
    {
      type: 'risk',
      title: 'Market Volatility Alert',
      description: 'Elevated VIX levels suggest increased market uncertainty ahead',
      confidence: 72,
      action: 'Implement hedging strategies'
    },
    {
      type: 'optimization',
      title: 'Portfolio Rebalancing',
      description: 'Current allocation deviates 8.3% from target. Rebalancing recommended',
      confidence: 94,
      action: 'Rebalance within 3-5 days'
    }
  ]

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'high': return 'text-bearish-400'
      case 'medium': return 'text-yellow-400'
      default: return 'text-bullish-400'
    }
  }

  const getInsightIcon = (type: string) => {
    switch (type) {
      case 'opportunity': return <TrendingUp className="h-5 w-5 text-bullish-400" />
      case 'risk': return <AlertTriangle className="h-5 w-5 text-bearish-400" />
      default: return <Target className="h-5 w-5 text-primary-400" />
    }
  }

  return (
    <div className="pt-5 pb-5 pl-5 pr-0 space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <h1 className="text-3xl font-bold text-white mb-2">Portfolio Analytics</h1>
        <p className="text-gray-400">Advanced performance analysis and risk metrics</p>
      </motion.div>

      {/* Portfolio Overview */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"
      >
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-primary-600/20 rounded-lg">
              <DollarSign className="h-6 w-6 text-primary-400" />
            </div>
            <span className="text-sm text-gray-400">Portfolio Value</span>
          </div>
          <div className="text-2xl font-bold text-white mb-1">
            ${portfolioMetrics.totalValue.toLocaleString()}
          </div>
          <div className="flex items-center text-sm">
            <TrendingUp className="h-4 w-4 text-bullish-400 mr-1" />
            <span className="text-bullish-400">
              +${portfolioMetrics.dayChange.toLocaleString()} ({portfolioMetrics.dayChangePercent}%)
            </span>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-bullish-600/20 rounded-lg">
              <TrendingUp className="h-6 w-6 text-bullish-400" />
            </div>
            <span className="text-sm text-gray-400">Total Return</span>
          </div>
          <div className="text-2xl font-bold text-bullish-400 mb-1">
            +{portfolioMetrics.totalReturnPercent}%
          </div>
          <div className="text-sm text-gray-400">
            ${portfolioMetrics.totalReturn.toLocaleString()}
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-purple-600/20 rounded-lg">
              <BarChart3 className="h-6 w-6 text-purple-400" />
            </div>
            <span className="text-sm text-gray-400">Sharpe Ratio</span>
          </div>
          <div className="text-2xl font-bold text-white mb-1">
            {portfolioMetrics.sharpeRatio}
          </div>
          <div className="text-sm text-bullish-400">Excellent Risk-Adjusted Return</div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-bearish-600/20 rounded-lg">
              <Shield className="h-6 w-6 text-bearish-400" />
            </div>
            <span className="text-sm text-gray-400">Max Drawdown</span>
          </div>
          <div className="text-2xl font-bold text-bearish-400 mb-1">
            {portfolioMetrics.maxDrawdown}%
          </div>
          <div className="text-sm text-gray-400">Within acceptable limits</div>
        </div>
      </motion.div>

      {/* Risk Metrics */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
        className="grid grid-cols-1 lg:grid-cols-2 gap-6"
      >
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Risk Metrics</h2>
          </div>

          <div className="space-y-4">
            {riskMetrics.map((metric, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
                <div>
                  <span className="text-white font-medium">{metric.name}</span>
                  <div className="text-sm text-gray-400 flex items-center mt-1">
                    Risk Level: <span className={`ml-1 ${getRiskColor(metric.level)}`}>{metric.level}</span>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-white font-semibold">{metric.value}</div>
                  <div className={`text-sm ${metric.change >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>
                    {metric.change >= 0 ? '+' : ''}{metric.change}%
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Performance vs Benchmark */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Performance vs Benchmark</h2>
          </div>

          <div className="space-y-4">
            {performanceData.map((item, index) => (
              <div key={index} className="flex items-center justify-between p-3 bg-dark-700 rounded-lg">
                <div className="text-white font-medium">{item.period}</div>
                <div className="flex space-x-4">
                  <div className="text-right">
                    <div className="text-sm text-gray-400">Portfolio</div>
                    <div className="text-bullish-400 font-semibold">+{item.return}%</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-gray-400">S&P 500</div>
                    <div className="text-white font-semibold">+{item.benchmark}%</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-gray-400">Alpha</div>
                    <div className="text-primary-400 font-semibold">
                      +{(item.return - item.benchmark).toFixed(1)}%
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Sector Allocation & AI Insights */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
        className="grid grid-cols-1 lg:grid-cols-2 gap-6"
      >
        {/* Sector Allocation */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-white">Sector Allocation</h2>
          </div>

          <div className="space-y-4">
            {sectorAllocation.map((sector, index) => (
              <div key={index} className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-white font-medium">{sector.sector}</span>
                  <div className="flex items-center space-x-2">
                    <span className="text-white">{sector.allocation}%</span>
                    <span className={`text-sm ${sector.performance >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>
                      ({sector.performance >= 0 ? '+' : ''}{sector.performance}%)
                    </span>
                  </div>
                </div>
                <div className="w-full bg-dark-600 rounded-full h-2">
                  <div
                    className="h-2 rounded-full"
                    style={{
                      width: `${sector.allocation}%`,
                      backgroundColor: sector.color
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* AI Insights */}
        <div className="card">
          <div className="card-header">
            <div className="flex items-center space-x-2">
              <Brain className="h-5 w-5 text-purple-400" />
              <h2 className="text-lg font-semibold text-white">SuperNova AI Insights</h2>
            </div>
          </div>

          <div className="space-y-4">
            {aiInsights.map((insight, index) => (
              <div key={index} className="p-4 bg-gradient-to-r from-purple-600/10 to-primary-600/10 rounded-lg border border-purple-500/20">
                <div className="flex items-start space-x-3">
                  {getInsightIcon(insight.type)}
                  <div className="flex-1">
                    <h4 className="text-white font-medium mb-1">{insight.title}</h4>
                    <p className="text-gray-300 text-sm mb-2">{insight.description}</p>
                    <div className="flex items-center justify-between">
                      <span className="text-primary-400 text-sm font-medium">{insight.action}</span>
                      <div className="flex items-center space-x-2">
                        <div className="w-16 bg-dark-600 rounded-full h-1.5">
                          <div
                            className="h-1.5 bg-primary-400 rounded-full"
                            style={{ width: `${insight.confidence}%` }}
                          />
                        </div>
                        <span className="text-xs text-gray-400">{insight.confidence}%</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </motion.div>
    </div>
  )
}

export default Analytics