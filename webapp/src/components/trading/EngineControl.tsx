/**
 * Engine Control Panel Component
 *
 * Provides controls for starting/stopping Nova Trader engine and displays
 * real-time status information about all system components.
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
} from 'lucide-react'
import { useTradingStore, useEngineRunning, useEngineHealthy, useConnectionStatus } from '../../stores/tradingStore'
import { formatDistance } from 'date-fns'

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
        return 'text-bullish-400 bg-bullish-400/20'
      case 'stopped':
        return 'text-gray-400 bg-gray-400/20'
      case 'error':
        return 'text-bearish-400 bg-bearish-400/20'
      case 'mock':
        return 'text-yellow-400 bg-yellow-400/20'
      default:
        return 'text-gray-400 bg-gray-400/20'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
      case 'initialized':
        return <CheckCircle className="h-4 w-4" />
      case 'error':
        return <AlertCircle className="h-4 w-4" />
      default:
        return <Activity className="h-4 w-4" />
    }
  }

  const colorClasses = getStatusColor(status)

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="flex items-center justify-between p-3 bg-dark-700 rounded-lg"
    >
      <div className="flex items-center space-x-3">
        <div className={`p-2 rounded-lg ${colorClasses}`}>
          {icon}
        </div>
        <div>
          <div className="text-white font-medium">{name}</div>
          <div className="text-gray-400 text-sm capitalize">{status}</div>
        </div>
      </div>
      <div className={`${colorClasses} p-1 rounded`}>
        {getStatusIcon(status)}
      </div>
    </motion.div>
  )
}

interface StatCardProps {
  label: string
  value: string
  icon: React.ReactNode
  color?: string
}

const StatCard: React.FC<StatCardProps> = ({ label, value, icon, color = 'text-blue-400' }) => (
  <div className="bg-dark-700 rounded-lg p-4">
    <div className="flex items-center justify-between mb-2">
      <span className="text-gray-400 text-sm">{label}</span>
      <div className={`${color}`}>{icon}</div>
    </div>
    <div className="text-white text-lg font-semibold">{value}</div>
  </div>
)

export const EngineControl: React.FC = () => {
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
      return formatDistance(startTime, new Date(), { addSuffix: false })
    } catch {
      return 'Unknown'
    }
  }

  const getTradingModeDisplay = () => {
    if (!engineConfig) return 'Unknown'
    return engineConfig.paper_trading ? 'Paper Trading' : 'Live Trading'
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white mb-2">Nova Trader Engine</h2>
          <p className="text-gray-400">Control and monitor your trading engine</p>
        </div>

        {/* Connection Status */}
        <div className="flex items-center space-x-2">
          <div className={`flex items-center space-x-1 px-3 py-1 rounded-full text-sm ${
            connectionStatus.healthy
              ? 'bg-bullish-400/20 text-bullish-400'
              : 'bg-bearish-400/20 text-bearish-400'
          }`}>
            {connectionStatus.healthy ? <Wifi className="h-4 w-4" /> : <WifiOff className="h-4 w-4" />}
            <span>{connectionStatus.healthy ? 'Connected' : 'Disconnected'}</span>
          </div>
        </div>
      </div>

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

      {/* Engine Controls */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-xl font-semibold text-white">Engine Controls</h3>
        </div>

        <div className="space-y-4">
          {/* Status Overview */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <StatCard
              label="Status"
              value={engineStatus?.engine_status?.toUpperCase() || 'UNKNOWN'}
              icon={isRunning ? <Power className="h-5 w-5" /> : <PowerOff className="h-5 w-5" />}
              color={isRunning ? 'text-bullish-400' : 'text-gray-400'}
            />

            <StatCard
              label="Health"
              value={isHealthy ? 'HEALTHY' : 'UNHEALTHY'}
              icon={<Activity className="h-5 w-5" />}
              color={isHealthy ? 'text-bullish-400' : 'text-bearish-400'}
            />

            <StatCard
              label="Trading Mode"
              value={getTradingModeDisplay()}
              icon={<TrendingUp className="h-5 w-5" />}
              color="text-blue-400"
            />

            <StatCard
              label="Uptime"
              value={getUptimeDisplay()}
              icon={<Clock className="h-5 w-5" />}
              color="text-purple-400"
            />
          </div>

          {/* Control Buttons */}
          <div className="flex items-center space-x-4">
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleStartEngine}
              disabled={isRunning || isLoading || !connectionStatus.healthy}
              className="flex items-center space-x-2 px-6 py-3 bg-bullish-600 hover:bg-bullish-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {isLoading ? (
                <RefreshCw className="h-5 w-5 animate-spin" />
              ) : (
                <Power className="h-5 w-5" />
              )}
              <span>Start Engine</span>
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleStopEngine}
              disabled={!isRunning || isLoading}
              className="flex items-center space-x-2 px-6 py-3 bg-bearish-600 hover:bg-bearish-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-semibold rounded-lg transition-colors"
            >
              {isLoading ? (
                <RefreshCw className="h-5 w-5 animate-spin" />
              ) : (
                <PowerOff className="h-5 w-5" />
              )}
              <span>Stop Engine</span>
            </motion.button>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={refreshStatus}
              disabled={isLoading}
              className="flex items-center space-x-2 px-4 py-3 bg-dark-600 hover:bg-dark-500 text-gray-300 rounded-lg transition-colors"
            >
              <RefreshCw className={`h-5 w-5 ${isLoading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </motion.button>
          </div>
        </div>
      </div>

      {/* Component Status */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-xl font-semibold text-white">System Components</h3>
          <p className="text-gray-400 text-sm">Status of all Nova Trader components</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {engineStatus?.components && Object.entries(engineStatus.components).map(([name, status]) => (
            <ComponentStatus
              key={name}
              name={name.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
              status={status}
              icon={
                name === 'nautilus' ? <Zap className="h-4 w-4" /> :
                name === 'supernova_ai' ? <Activity className="h-4 w-4" /> :
                name === 'data_feeds' ? <TrendingUp className="h-4 w-4" /> :
                <Settings className="h-4 w-4" />
              }
            />
          ))}
        </div>
      </div>

      {/* Configuration */}
      {engineConfig && (
        <div className="card">
          <div className="card-header">
            <h3 className="text-xl font-semibold text-white">Configuration</h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-dark-700 rounded-lg p-4">
              <div className="text-gray-400 text-sm mb-1">Environment</div>
              <div className="text-white font-semibold">{engineConfig.environment}</div>
            </div>

            <div className="bg-dark-700 rounded-lg p-4">
              <div className="text-gray-400 text-sm mb-1">Max Position Size</div>
              <div className="text-white font-semibold">${engineConfig.max_position_size.toLocaleString()}</div>
            </div>

            <div className="bg-dark-700 rounded-lg p-4">
              <div className="text-gray-400 text-sm mb-1">Max Daily Loss</div>
              <div className="text-white font-semibold">${engineConfig.max_daily_loss.toLocaleString()}</div>
            </div>
          </div>
        </div>
      )}
    </motion.div>
  )
}