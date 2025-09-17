/**
 * Nova Trader Page - Replicating Desktop App Nova Trader Tab
 *
 * This page replicates the exact functionality of the desktop app's Nova Trader tab,
 * providing comprehensive control and monitoring of the Nova Trader engine.
 */

import React, { useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Power,
  PowerOff,
  Activity,
  AlertCircle,
  CheckCircle,
  Wifi,
  WifiOff,
  RefreshCw,
  Settings,
  TrendingUp,
  Clock,
  Zap,
  Globe,
  Shield,
  Database,
  Brain,
  Anchor,
  DollarSign,
  Target,
} from 'lucide-react'
import {
  useTradingStore,
  useEngineRunning,
  useEngineHealthy,
  useConnectionStatus,
} from '../stores/tradingStore'
import { formatDistance } from 'date-fns'

interface StatusCardProps {
  title: string
  children: React.ReactNode
}

const StatusCard: React.FC<StatusCardProps> = ({ title, children }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className="bg-dark-800 border border-dark-700 rounded-lg p-6"
  >
    <h3 className="text-lg font-semibold text-white mb-4">{title}</h3>
    {children}
  </motion.div>
)

interface ComponentStatusProps {
  name: string
  status: string
  icon: React.ReactNode
}

const ComponentStatus: React.FC<ComponentStatusProps> = ({ name, status, icon }) => {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running':
      case 'initialized':
        return 'text-bullish-400'
      case 'stopped':
        return 'text-gray-400'
      case 'error':
        return 'text-bearish-400'
      case 'mock':
        return 'text-yellow-400'
      default:
        return 'text-gray-400'
    }
  }

  const getStatusEmoji = (status: string) => {
    switch (status) {
      case 'running':
      case 'initialized':
        return '✅'
      case 'error':
        return '❌'
      case 'mock':
        return '🔄'
      default:
        return '⚪'
    }
  }

  return (
    <div className="flex items-center justify-between py-2">
      <div className="flex items-center space-x-3">
        <span className="text-gray-400">{getStatusEmoji(status)}</span>
        <div className="flex items-center space-x-2">
          {icon}
          <span className="text-gray-300">{name}</span>
        </div>
      </div>
      <span className={`text-sm font-medium ${getStatusColor(status)}`}>
        {status.toUpperCase()}
      </span>
    </div>
  )
}

interface FeatureItemProps {
  text: string
  status: 'completed' | 'pending'
}

const FeatureItem: React.FC<FeatureItemProps> = ({ text, status }) => (
  <div className="flex items-center space-x-2 py-1">
    <span className={status === 'completed' ? 'text-blue-400' : 'text-yellow-400'}>
      {status === 'completed' ? '✅' : '🔄'}
    </span>
    <span className={status === 'completed' ? 'text-blue-400' : 'text-yellow-400'}>
      {text}
    </span>
  </div>
)

interface MetricCardProps {
  label: string
  value: string
  description: string
  color: string
}

const MetricCard: React.FC<MetricCardProps> = ({ label, value, description, color }) => (
  <div className="text-center">
    <div className="text-gray-400 text-sm mb-1">{label}</div>
    <div className={`text-2xl font-bold ${color} mb-1`}>{value}</div>
    <div className="text-gray-500 text-xs">{description}</div>
  </div>
)

const NovaTrader: React.FC = () => {
  const {
    engineStatus,
    engineHealth,
    engineConfig,
    isLoading,
    lastError,
    initializeConnections,
    startEngine,
    stopEngine,
    refreshStatus,
    clearError,
  } = useTradingStore()

  const isRunning = useEngineRunning()
  const isHealthy = useEngineHealthy()
  const connectionStatus = useConnectionStatus()

  // Initialize connections on mount
  useEffect(() => {
    initializeConnections()
  }, [initializeConnections])

  // Auto-refresh status every 30 seconds
  useEffect(() => {
    const interval = setInterval(refreshStatus, 30000)
    return () => clearInterval(interval)
  }, [refreshStatus])

  const handleStartEngine = async () => {
    await startEngine()
  }

  const handleStopEngine = async () => {
    await stopEngine()
  }

  const getUptimeDisplay = () => {
    if (!engineStatus?.start_time) return 'Not started'
    try {
      const startTime = new Date(engineStatus.start_time)
      const uptime = new Date(Date.now() - startTime.getTime())
      return `${uptime.getUTCHours().toString().padStart(2, '0')}:${uptime.getUTCMinutes().toString().padStart(2, '0')}:${uptime.getUTCSeconds().toString().padStart(2, '0')}`
    } catch {
      return 'Unknown'
    }
  }

  const openWebInterface = () => {
    window.open('http://localhost:8001', '_blank')
  }

  return (
    <div className="pt-5 pb-5 pl-5 pr-0 space-y-6 max-w-6xl">
      {/* Header Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <StatusCard title="">
          <div className="text-center">
            <div className="text-3xl font-bold text-white mb-2">🌟 Nova Trader</div>
            <div className="text-lg text-gray-400 mb-2">AI-Powered Algorithmic Trading Platform</div>
            <div className="text-sm text-gray-500">Built on Nautilus Trader Foundation with SuperNova AI Integration</div>
          </div>
        </StatusCard>
      </motion.div>

      {/* Error Display */}
      {lastError && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          className="bg-bearish-400/20 border border-bearish-400/50 rounded-lg p-4 flex items-center justify-between"
        >
          <div className="flex items-center space-x-3">
            <AlertCircle className="h-5 w-5 text-bearish-400" />
            <span className="text-bearish-400">{lastError}</span>
          </div>
          <button
            onClick={clearError}
            className="text-bearish-400 hover:text-bearish-300 transition-colors"
          >
            ×
          </button>
        </motion.div>
      )}

      {/* Status Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.1 }}
      >
        <StatusCard title="System Status">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Left Column - General Status */}
            <div className="space-y-3">
              <div className="flex items-center space-x-2">
                <span className="text-gray-400">🔄</span>
                <span className="text-gray-300">
                  Status: {isRunning ? (isHealthy ? '✅ Nova Trader running' : '🔄 Nova Trader initialized') : '❌ Nova Trader offline'}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-gray-400">🌐</span>
                <span className="text-blue-400">Web Interface: http://localhost:8001</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-gray-400">📊</span>
                <span className="text-purple-400">
                  Mode: {engineConfig?.paper_trading ? 'Paper Trading' : 'Live Trading'}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-gray-400">⏱️</span>
                <span className="text-gray-300">Uptime: {getUptimeDisplay()}</span>
              </div>
            </div>

            {/* Right Column - Components */}
            <div>
              <div className="text-white font-semibold mb-3">Components Status</div>
              <div className="space-y-1">
                {engineStatus?.components && Object.entries(engineStatus.components).map(([name, status]) => (
                  <ComponentStatus
                    key={name}
                    name={name === 'nautilus' ? 'Nautilus Trader' :
                          name === 'supernova_ai' ? 'SuperNova AI' :
                          name === 'novavault' ? 'NovaVault' :
                          name === 'data_feeds' ? 'Data Feeds' :
                          name === 'risk_manager' ? 'Risk Manager' : name}
                    status={status}
                    icon={
                      name === 'nautilus' ? <Anchor className="h-4 w-4 text-blue-400" /> :
                      name === 'supernova_ai' ? <Brain className="h-4 w-4 text-purple-400" /> :
                      name === 'novavault' ? <Shield className="h-4 w-4 text-green-400" /> :
                      name === 'data_feeds' ? <Database className="h-4 w-4 text-yellow-400" /> :
                      name === 'risk_manager' ? <Shield className="h-4 w-4 text-red-400" /> :
                      <Settings className="h-4 w-4 text-gray-400" />
                    }
                  />
                ))}
              </div>
            </div>
          </div>
        </StatusCard>
      </motion.div>

      {/* Control Panel */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.2 }}
      >
        <StatusCard title="Control Panel">
          <div className="flex flex-wrap gap-4">
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleStartEngine}
              disabled={isRunning || isLoading || !connectionStatus.healthy}
              className="flex items-center space-x-2 px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {isLoading ? (
                <RefreshCw className="h-5 w-5 animate-spin" />
              ) : (
                <Power className="h-5 w-5" />
              )}
              <span>▶️ Start Engine</span>
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleStopEngine}
              disabled={!isRunning || isLoading}
              className="flex items-center space-x-2 px-6 py-3 bg-red-600 hover:bg-red-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {isLoading ? (
                <RefreshCw className="h-5 w-5 animate-spin" />
              ) : (
                <PowerOff className="h-5 w-5" />
              )}
              <span>⏸️ Stop Engine</span>
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={openWebInterface}
              className="flex items-center space-x-2 px-6 py-3 bg-gray-700 hover:bg-gray-600 text-white font-semibold rounded-lg transition-colors"
            >
              <Globe className="h-5 w-5" />
              <span>🌐 Open Web UI</span>
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={refreshStatus}
              disabled={isLoading}
              className="flex items-center space-x-2 px-6 py-3 bg-gray-700 hover:bg-gray-600 text-white font-semibold rounded-lg transition-colors"
            >
              <RefreshCw className={`h-5 w-5 ${isLoading ? 'animate-spin' : ''}`} />
              <span>🔄 Refresh Status</span>
            </motion.button>
          </div>
        </StatusCard>
      </motion.div>

      {/* Features Overview */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.3 }}
      >
        <StatusCard title="Platform Features">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Left Column - Completed Features */}
            <div>
              <div className="space-y-2">
                <FeatureItem text="Nautilus Trader Foundation" status="completed" />
                <FeatureItem text="Real-time Web Interface" status="completed" />
                <FeatureItem text="Risk Management System" status="completed" />
                <FeatureItem text="Paper Trading Mode" status="completed" />
                <FeatureItem text="WebSocket Live Updates" status="completed" />
              </div>
            </div>

            {/* Right Column - Pending Features */}
            <div>
              <div className="space-y-2">
                <FeatureItem text="SuperNova AI Integration" status="pending" />
                <FeatureItem text="NovaVault API Management" status="pending" />
                <FeatureItem text="Multi-Exchange Support" status="pending" />
                <FeatureItem text="Custom Strategy Development" status="pending" />
                <FeatureItem text="Live Trading Mode" status="pending" />
              </div>
            </div>
          </div>
        </StatusCard>
      </motion.div>

      {/* Performance Metrics */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.4 }}
      >
        <StatusCard title="Performance Metrics">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <MetricCard
              label="Processing Speed"
              value="5M+"
              description="ticks/second"
              color="text-white"
            />
            <MetricCard
              label="Max Position"
              value={engineConfig ? `$${engineConfig.max_position_size.toLocaleString()}` : '$10,000'}
              description="configurable"
              color="text-purple-400"
            />
            <MetricCard
              label="Daily Loss Limit"
              value={engineConfig ? `$${engineConfig.max_daily_loss.toLocaleString()}` : '$1,000'}
              description="safety first"
              color="text-red-400"
            />
            <MetricCard
              label="Trading Mode"
              value={engineConfig?.paper_trading ? 'PAPER' : 'LIVE'}
              description={engineConfig?.paper_trading ? 'safe testing' : 'real money'}
              color="text-green-400"
            />
          </div>
        </StatusCard>
      </motion.div>
    </div>
  )
}

export default NovaTrader