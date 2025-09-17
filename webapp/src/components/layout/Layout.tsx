import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { useNavigate, useLocation } from 'react-router-dom'
import {
  Home,
  Bot,
  Settings,
  Eye,
  Newspaper,
  Brain,
  Users,
  Briefcase,
  Menu,
  Activity,
  Wifi,
  WifiOff,
  Zap,
  Target,
  TrendingUp,
  AlertCircle,
  BarChart3,
  TrendingDownIcon,
  PieChart
} from 'lucide-react'
import SuperNovaChat from '../ai/SuperNovaChat'
import MLPredictorService from '../../services/MLPredictorService'

interface LayoutProps {
  children: React.ReactNode
}

interface Tab {
  id: string
  name: string
  icon: React.ComponentType<any>
  emoji: string
}

const tabs: Tab[] = [
  { id: '/', name: 'Dashboard', icon: Home, emoji: '🏠' },
  { id: '/trading', name: 'Trading', icon: BarChart3, emoji: '📊' },
  { id: '/nova-trader', name: 'Nova Trader', icon: Zap, emoji: '🌟' },
  { id: '/pytorch', name: 'PyTorch ML', icon: Brain, emoji: '🧠' },
  { id: '/portfolio', name: 'Portfolio', icon: Briefcase, emoji: '💼' },
  { id: '/markets', name: 'Markets', icon: Eye, emoji: '🔍' },
  { id: '/analytics', name: 'Analytics', icon: Activity, emoji: '🔮' },
  { id: '/backtest', name: 'Backtest', icon: Target, emoji: '??' },
  { id: '/settings', name: 'Settings', icon: Settings, emoji: '??' }
]

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [globalMLInsights, setGlobalMLInsights] = useState<any>(null)
  const [systemStatus, setSystemStatus] = useState({
    ai: 'online',
    ml: 'online',
    market: 'connected'
  })

  const navigate = useNavigate()
  const location = useLocation()
  const mlPredictor = MLPredictorService.getInstance()

  const handleAnalysisReceived = (analysis: any) => {
    console.log('SuperNova Analysis:', analysis)
    setGlobalMLInsights(analysis)
  }

  // Real-time ML insights update
  useEffect(() => {
    const updateMLInsights = async () => {
      try {
        const metrics = mlPredictor.getModelMetrics()
        setGlobalMLInsights((prev: any) => ({
          ...prev,
          modelMetrics: metrics,
          lastUpdate: new Date()
        }))
      } catch (error) {
        console.error('ML Insights update error:', error)
      }
    }

    const interval = setInterval(updateMLInsights, 60000)
    updateMLInsights()

    return () => clearInterval(interval)
  }, [mlPredictor])

  return (
    <div className="flex h-screen w-full full-width bg-dark-900 text-white overflow-hidden relative">
      {/* Modern Header Bar */}
      <div className="fixed top-0 left-0 right-0 z-50 h-16 bg-dark-800 border-b border-dark-700">
        <div className="flex items-center justify-between h-full px-4">
          {/* Left: App Title and Sidebar Toggle */}
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 text-gray-400 hover:text-white hover:bg-dark-700 rounded-lg transition-colors"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-gradient-to-r from-primary-600 to-purple-600 rounded-lg flex items-center justify-center">
                <Zap className="h-5 w-5 text-white" />
              </div>
              <h1 className="text-xl font-bold">NovaSuite</h1>
            </div>
          </div>

          {/* Right: Status Indicators & SuperNova */}
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full animate-pulse ${
                systemStatus.ai === 'online' ? 'bg-bullish-400' : 'bg-bearish-400'
              }`} />
              <span className="text-sm text-gray-400">
                {systemStatus.ai === 'online' ? 'AI Online' : 'AI Offline'}
              </span>
            </div>

            {/* SuperNova Chat Button in Header */}
            <SuperNovaChat onAnalysisReceived={handleAnalysisReceived} />
          </div>
        </div>
      </div>

      <div className="flex pt-16 h-screen" style={{ width: '100vw' }}>
        {/* Left Sidebar */}
        <motion.div
          initial={false}
          animate={{ width: sidebarOpen ? 320 : 0 }}
          transition={{ duration: 0.3 }}
          className="bg-dark-900 border-r border-dark-700 overflow-hidden"
        >
          {sidebarOpen && (
            <div className="w-80 h-full overflow-y-auto p-5">
              {/* Navigation */}
              <div className="mb-8">
                <h3 className="text-base font-semibold text-gray-300 mb-4">Navigation</h3>
                <div className="space-y-2">
                  {tabs.map(tab => {
                    const isActive = location.pathname === tab.id ||
                                   (tab.id === '/' && (location.pathname === '/dashboard' || location.pathname === '/'))
                    return (
                      <button
                        key={tab.id}
                        onClick={() => navigate(tab.id)}
                        className={`w-full flex items-center space-x-3 px-3 py-2 rounded-lg transition-colors ${
                          isActive
                            ? 'bg-primary-600/20 text-primary-400 border border-primary-600/30'
                            : 'text-gray-400 hover:text-white hover:bg-dark-700'
                        }`}
                      >
                        <span className="text-lg">{tab.emoji}</span>
                        <span className="font-medium">{tab.name}</span>
                      </button>
                    )
                  })}
                </div>
              </div>

              {/* System Status */}
              <div className="mb-8">
                <h3 className="text-base font-semibold text-gray-300 mb-4">System Status</h3>
                <div className="space-y-3">
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                    <span className="text-sm text-gray-400">SuperNova AI: Online</span>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                    <span className="text-sm text-gray-400">ML Engine: Active</span>
                  </div>
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-bullish-400 rounded-full animate-pulse" />
                    <span className="text-sm text-gray-400">Market Data: Connected</span>
                  </div>
                </div>
              </div>

              {/* Active Agents */}
              <div className="mb-8">
                <h3 className="text-base font-semibold text-gray-300 mb-4">Active Agents</h3>
                <div className="space-y-3">
                  <div className="flex items-center space-x-3 p-3 bg-dark-800 rounded-lg">
                    <div className="w-8 h-8 bg-bullish-600/20 rounded-full flex items-center justify-center">
                      <TrendingUp className="h-4 w-4 text-bullish-400" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-white">Trend Agent</div>
                      <div className="text-xs text-gray-400">Active • 99.2% uptime</div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-dark-800 rounded-lg">
                    <div className="w-8 h-8 bg-purple-600/20 rounded-full flex items-center justify-center">
                      <Brain className="h-4 w-4 text-purple-400" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-white">ML Predictor</div>
                      <div className="text-xs text-gray-400">Learning • 87% confidence</div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3 p-3 bg-dark-800 rounded-lg">
                    <div className="w-8 h-8 bg-yellow-600/20 rounded-full flex items-center justify-center">
                      <AlertCircle className="h-4 w-4 text-yellow-400" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-white">Risk Manager</div>
                      <div className="text-xs text-gray-400">Monitoring • Low risk</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </motion.div>

        {/* Main Content Area */}
        <div className="flex-1 overflow-hidden" style={{ minWidth: '0' }}>
          <main className="h-full w-full overflow-y-auto bg-dark-900">
            {children}
          </main>
        </div>
      </div>
    </div>
  )
}

export default Layout
