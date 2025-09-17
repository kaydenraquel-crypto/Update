import React, { useState, useEffect } from 'react';
import {
  Activity,
  Bot,
  TrendingUp,
  TrendingDown,
  Shield,
  Newspaper,
  BarChart3,
  Zap,
  Clock,
  CheckCircle,
  AlertCircle,
  XCircle,
  Settings,
  Play,
  Pause,
  RotateCcw
} from 'lucide-react';

interface Agent {
  name: string;
  status: 'active' | 'idle' | 'error';
  last_activity: string;
  performance_score: number;
  trades_analyzed: number;
  agent_type: string;
  success_rate?: number;
  avg_confidence?: number;
  last_signal?: {
    type: string;
    symbol: string;
    confidence: number;
    timestamp: string;
  };
}

interface SystemStatus {
  ai_engine: string;
  agents_active: number;
  total_insights: number;
  uptime_hours: number;
  performance_score: number;
}

interface AgentMonitorProps {
  className?: string;
}

const AgentMonitor: React.FC<AgentMonitorProps> = ({ className = '' }) => {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null);

  const API_BASE = process.env.REACT_APP_AI_SERVICE_URL || 'http://localhost:5001';

  useEffect(() => {
    fetchAgentData();
    const interval = setInterval(fetchAgentData, 30000); // Update every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchAgentData = async () => {
    try {
      setError(null);

      // Fetch both agents and system status
      const [agentsResponse, statusResponse] = await Promise.all([
        fetch(`${API_BASE}/ai/agents`),
        fetch(`${API_BASE}/ai/status`)
      ]);

      if (!agentsResponse.ok || !statusResponse.ok) {
        throw new Error('Failed to fetch agent data');
      }

      const agentsData = await agentsResponse.json();
      const statusData = await statusResponse.json();

      // Enhance agent data with mock performance metrics
      const enhancedAgents = agentsData.map((agent: Agent) => ({
        ...agent,
        success_rate: Math.random() * 0.4 + 0.6, // 60-100%
        avg_confidence: Math.random() * 0.3 + 0.7, // 70-100%
        last_signal: Math.random() > 0.5 ? {
          type: ['BUY', 'SELL', 'ALERT'][Math.floor(Math.random() * 3)],
          symbol: ['BTC', 'ETH', 'AAPL', 'TSLA'][Math.floor(Math.random() * 4)],
          confidence: Math.random() * 0.3 + 0.7,
          timestamp: new Date(Date.now() - Math.random() * 3600000).toISOString()
        } : undefined
      }));

      setAgents(enhancedAgents);
      setSystemStatus(statusData);
      setLastUpdate(new Date());

    } catch (err) {
      console.error('Error fetching agent data:', err);
      setError(err instanceof Error ? err.message : 'Unknown error');

      // Show mock data on error for demonstration
      setAgents(generateMockAgents());
      setSystemStatus(generateMockSystemStatus());
      setLastUpdate(new Date());
    } finally {
      setLoading(false);
    }
  };

  const generateMockAgents = (): Agent[] => {
    const agentTypes = [
      { name: 'Technical Analysis Agent', type: 'technical', icon: TrendingUp },
      { name: 'Risk Management Agent', type: 'risk', icon: Shield },
      { name: 'News Sentiment Agent', type: 'sentiment', icon: Newspaper },
      { name: 'Market Making Agent', type: 'market_making', icon: BarChart3 },
      { name: 'Volatility Trading Agent', type: 'volatility', icon: Activity },
      { name: 'Portfolio Optimization Agent', type: 'portfolio', icon: Zap }
    ];

    return agentTypes.map((agentType, index) => ({
      name: agentType.name,
      status: ['active', 'idle', 'error'][Math.floor(Math.random() * 3)] as any,
      last_activity: new Date(Date.now() - Math.random() * 3600000).toISOString(),
      performance_score: Math.random() * 0.4 + 0.6,
      trades_analyzed: Math.floor(Math.random() * 100) + 10,
      agent_type: agentType.type,
      success_rate: Math.random() * 0.4 + 0.6,
      avg_confidence: Math.random() * 0.3 + 0.7,
      last_signal: Math.random() > 0.3 ? {
        type: ['BUY', 'SELL', 'ALERT'][Math.floor(Math.random() * 3)],
        symbol: ['BTC', 'ETH', 'AAPL', 'TSLA'][Math.floor(Math.random() * 4)],
        confidence: Math.random() * 0.3 + 0.7,
        timestamp: new Date(Date.now() - Math.random() * 1800000).toISOString()
      } : undefined
    }));
  };

  const generateMockSystemStatus = (): SystemStatus => ({
    ai_engine: 'enhanced',
    agents_active: 5,
    total_insights: Math.floor(Math.random() * 500) + 100,
    uptime_hours: Math.random() * 100 + 10,
    performance_score: Math.random() * 0.3 + 0.7
  });

  const getAgentIcon = (agentType: string) => {
    const icons = {
      technical: TrendingUp,
      risk: Shield,
      sentiment: Newspaper,
      market_making: BarChart3,
      volatility: Activity,
      portfolio: Zap
    };
    const IconComponent = icons[agentType as keyof typeof icons] || Bot;
    return <IconComponent className="w-5 h-5" />;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'text-green-400';
      case 'idle': return 'text-yellow-400';
      case 'error': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'active': return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'idle': return <Clock className="w-4 h-4 text-yellow-400" />;
      case 'error': return <XCircle className="w-4 h-4 text-red-400" />;
      default: return <AlertCircle className="w-4 h-4 text-gray-400" />;
    }
  };

  const formatTimeAgo = (timestamp: string) => {
    const now = new Date();
    const time = new Date(timestamp);
    const diffMs = now.getTime() - time.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    return `${Math.floor(diffHours / 24)}d ago`;
  };

  const getPerformanceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-400';
    if (score >= 0.6) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getSignalColor = (signalType: string) => {
    switch (signalType) {
      case 'BUY': return 'bg-green-600';
      case 'SELL': return 'bg-red-600';
      case 'ALERT': return 'bg-yellow-600';
      default: return 'bg-blue-600';
    }
  };

  if (loading) {
    return (
      <div className={`bg-gray-900 border border-gray-700 rounded-lg p-6 ${className}`}>
        <div className="flex items-center justify-center h-64">
          <div className="flex items-center gap-3">
            <Bot className="w-6 h-6 text-blue-400 animate-pulse" />
            <span className="text-gray-400">Loading agent monitor...</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`bg-gray-900 border border-gray-700 rounded-lg overflow-hidden ${className}`}>
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Bot className="w-6 h-6 text-white" />
            <div>
              <h3 className="text-white font-semibold">AI Agent Monitor</h3>
              <p className="text-blue-100 text-sm">Multi-Agent Trading System</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={fetchAgentData}
              className="p-2 hover:bg-white/10 rounded-lg transition-colors"
              title="Refresh"
            >
              <RotateCcw className="w-4 h-4 text-white" />
            </button>

            <div className="text-blue-100 text-xs">
              <Clock className="w-3 h-3 inline mr-1" />
              {lastUpdate ? `Updated ${lastUpdate.toLocaleTimeString()}` : 'Never'}
            </div>
          </div>
        </div>
      </div>

      <div className="p-4 space-y-6">
        {/* System Overview */}
        {systemStatus && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Activity className="w-4 h-4 text-blue-400" />
                <span className="text-sm text-gray-400">AI Engine</span>
              </div>
              <div className="text-lg font-semibold text-white capitalize">
                {systemStatus.ai_engine}
              </div>
              <div className="text-xs text-gray-500">
                {systemStatus.uptime_hours.toFixed(1)}h uptime
              </div>
            </div>

            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Bot className="w-4 h-4 text-green-400" />
                <span className="text-sm text-gray-400">Active Agents</span>
              </div>
              <div className="text-lg font-semibold text-white">
                {systemStatus.agents_active}/{agents.length}
              </div>
              <div className="text-xs text-gray-500">
                {((systemStatus.agents_active / agents.length) * 100).toFixed(0)}% active
              </div>
            </div>

            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Zap className="w-4 h-4 text-yellow-400" />
                <span className="text-sm text-gray-400">Total Insights</span>
              </div>
              <div className="text-lg font-semibold text-white">
                {systemStatus.total_insights.toLocaleString()}
              </div>
              <div className="text-xs text-gray-500">
                Generated today
              </div>
            </div>

            <div className="bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <BarChart3 className="w-4 h-4 text-purple-400" />
                <span className="text-sm text-gray-400">Performance</span>
              </div>
              <div className={`text-lg font-semibold ${getPerformanceColor(systemStatus.performance_score)}`}>
                {(systemStatus.performance_score * 100).toFixed(0)}%
              </div>
              <div className="text-xs text-gray-500">
                System score
              </div>
            </div>
          </div>
        )}

        {/* Agent List */}
        <div className="space-y-3">
          <h4 className="text-white font-semibold">Trading Agents</h4>

          {agents.map((agent, index) => (
            <div
              key={index}
              className={`bg-gray-800 border ${
                selectedAgent === agent.name ? 'border-blue-500' : 'border-gray-700'
              } rounded-lg p-4 cursor-pointer hover:border-gray-600 transition-colors`}
              onClick={() => setSelectedAgent(selectedAgent === agent.name ? null : agent.name)}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className={`p-2 rounded-lg bg-gray-700 ${getStatusColor(agent.status)}`}>
                    {getAgentIcon(agent.agent_type)}
                  </div>

                  <div>
                    <h5 className="text-white font-medium">{agent.name}</h5>
                    <div className="flex items-center gap-2 text-sm">
                      {getStatusIcon(agent.status)}
                      <span className={getStatusColor(agent.status)}>
                        {agent.status.charAt(0).toUpperCase() + agent.status.slice(1)}
                      </span>
                      <span className="text-gray-500">•</span>
                      <span className="text-gray-400">
                        {formatTimeAgo(agent.last_activity)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  {/* Performance Score */}
                  <div className="text-center">
                    <div className={`text-sm font-semibold ${getPerformanceColor(agent.performance_score)}`}>
                      {(agent.performance_score * 100).toFixed(0)}%
                    </div>
                    <div className="text-xs text-gray-500">Performance</div>
                  </div>

                  {/* Trades Analyzed */}
                  <div className="text-center">
                    <div className="text-sm font-semibold text-white">
                      {agent.trades_analyzed}
                    </div>
                    <div className="text-xs text-gray-500">Analyzed</div>
                  </div>

                  {/* Last Signal */}
                  {agent.last_signal && (
                    <div className="text-center">
                      <div className={`text-xs px-2 py-1 rounded text-white ${getSignalColor(agent.last_signal.type)}`}>
                        {agent.last_signal.type} {agent.last_signal.symbol}
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {formatTimeAgo(agent.last_signal.timestamp)}
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* Expanded Details */}
              {selectedAgent === agent.name && (
                <div className="mt-4 pt-4 border-t border-gray-700">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="space-y-2">
                      <h6 className="text-gray-400 text-sm font-medium">Agent Details</h6>
                      <div className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Type:</span>
                          <span className="text-white capitalize">{agent.agent_type.replace('_', ' ')}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Status:</span>
                          <span className={getStatusColor(agent.status)}>{agent.status}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Last Activity:</span>
                          <span className="text-white">{formatTimeAgo(agent.last_activity)}</span>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <h6 className="text-gray-400 text-sm font-medium">Performance Metrics</h6>
                      <div className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Success Rate:</span>
                          <span className={getPerformanceColor(agent.success_rate || 0)}>
                            {((agent.success_rate || 0) * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Avg Confidence:</span>
                          <span className="text-white">
                            {((agent.avg_confidence || 0) * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-400">Trades Analyzed:</span>
                          <span className="text-white">{agent.trades_analyzed}</span>
                        </div>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <h6 className="text-gray-400 text-sm font-medium">Latest Signal</h6>
                      {agent.last_signal ? (
                        <div className="space-y-1">
                          <div className="flex justify-between text-sm">
                            <span className="text-gray-400">Action:</span>
                            <span className={`px-2 py-1 rounded text-xs text-white ${getSignalColor(agent.last_signal.type)}`}>
                              {agent.last_signal.type} {agent.last_signal.symbol}
                            </span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span className="text-gray-400">Confidence:</span>
                            <span className="text-white">
                              {(agent.last_signal.confidence * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span className="text-gray-400">Time:</span>
                            <span className="text-white">
                              {formatTimeAgo(agent.last_signal.timestamp)}
                            </span>
                          </div>
                        </div>
                      ) : (
                        <div className="text-sm text-gray-500">No recent signals</div>
                      )}
                    </div>
                  </div>

                  {/* Agent Controls */}
                  <div className="mt-4 flex gap-2">
                    <button className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs transition-colors flex items-center gap-1">
                      <Settings className="w-3 h-3" />
                      Configure
                    </button>

                    {agent.status === 'active' ? (
                      <button className="px-3 py-2 bg-yellow-600 hover:bg-yellow-700 text-white rounded-lg text-xs transition-colors flex items-center gap-1">
                        <Pause className="w-3 h-3" />
                        Pause
                      </button>
                    ) : (
                      <button className="px-3 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg text-xs transition-colors flex items-center gap-1">
                        <Play className="w-3 h-3" />
                        Start
                      </button>
                    )}

                    <button className="px-3 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg text-xs transition-colors flex items-center gap-1">
                      <RotateCcw className="w-3 h-3" />
                      Restart
                    </button>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Error State */}
        {error && (
          <div className="bg-red-900/20 border border-red-700 rounded-lg p-4">
            <div className="flex items-center gap-2 text-red-400">
              <AlertCircle className="w-4 h-4" />
              <span className="font-medium">Connection Error</span>
            </div>
            <p className="text-red-300 text-sm mt-1">
              {error} - Showing demo data
            </p>
          </div>
        )}

        {/* Refresh Button */}
        <div className="text-center">
          <button
            onClick={fetchAgentData}
            disabled={loading}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed
                     text-white rounded-lg transition-colors flex items-center gap-2 mx-auto"
          >
            <RotateCcw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            {loading ? 'Updating...' : 'Refresh Agents'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AgentMonitor;