import React, { useState, useEffect } from 'react';
import { useQuery, useMutation } from 'react-query';
import axios from 'axios';
import Plot from 'react-plotly.js';
import {
  TrendingUp,
  Brain,
  BarChart3,
  DollarSign,
  AlertCircle,
  Send,
  Crown,
  Zap
} from 'lucide-react';
import { motion } from 'framer-motion';
import toast from 'react-hot-toast';
import { useAuthStore } from '../stores/authStore';

// Types
interface MarketData {
  symbol: string;
  price: number;
  change: number;
  change_percent: number;
  volume: number;
  chart_data: {
    dates: string[];
    open: number[];
    high: number[];
    low: number[];
    close: number[];
    volume: number[];
  };
}

interface AIInsight {
  type: string;
  confidence: number;
  symbol: string;
  message: string;
  data: any;
  timestamp: string;
}

interface AIAnalysis {
  success: boolean;
  insights: AIInsight[];
  recommendation?: any;
  analysis_time_ms: number;
}

const Dashboard: React.FC = () => {
  const { user, refreshUser } = useAuthStore();
  const [selectedSymbol, setSelectedSymbol] = useState('AAPL');
  const [aiQuery, setAiQuery] = useState('');
  const [marketData, setMarketData] = useState<MarketData | null>(null);
  const [analysis, setAnalysis] = useState<AIAnalysis | null>(null);

  const watchlist = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'NVDA', 'AMZN', 'META', 'BTC-USD'];

  // Fetch market data
  const { data: marketQuotes, isLoading: marketLoading } = useQuery(
    ['market-data', selectedSymbol],
    async () => {
      // For demo, we'll use a mock endpoint that simulates your existing market data
      const response = await axios.get(`/api/market/${selectedSymbol}`);
      return response.data;
    },
    {
      refetchInterval: 30000, // Refresh every 30 seconds
      onSuccess: (data) => {
        setMarketData(data);
      },
      onError: () => {
        // Fallback to mock data for demo
        const mockData = generateMockMarketData(selectedSymbol);
        setMarketData(mockData);
      }
    }
  );

  // AI Analysis mutation
  const aiAnalysisMutation = useMutation(
    async (query: string) => {
      const response = await axios.post('/ai/analyze', {
        query,
        symbol: selectedSymbol,
        timeframe: '1d',
        portfolio_value: 10000,
        analysis_type: 'comprehensive'
      });
      return response.data;
    },
    {
      onSuccess: (data) => {
        setAnalysis(data);
        refreshUser(); // Update usage counters
        toast.success('AI analysis complete!');
      },
      onError: (error: any) => {
        const message = error.response?.data?.detail || 'Analysis failed';
        toast.error(message);
      }
    }
  );

  // Handle AI query submission
  const handleAIQuery = () => {
    if (!aiQuery.trim()) {
      toast.error('Please enter a question for the AI');
      return;
    }

    if (user?.queries_remaining === 0) {
      toast.error('Monthly query limit reached. Please upgrade your plan.');
      return;
    }

    aiAnalysisMutation.mutate(aiQuery);
  };

  // Generate mock market data for demo
  const generateMockMarketData = (symbol: string): MarketData => {
    const basePrice = Math.random() * 500 + 100;
    const change = (Math.random() - 0.5) * 20;
    const changePercent = (change / basePrice) * 100;

    const dates = Array.from({ length: 30 }, (_, i) => {
      const date = new Date();
      date.setDate(date.getDate() - (29 - i));
      return date.toISOString().split('T')[0];
    });

    const prices = dates.map((_, i) => {
      const variance = (Math.random() - 0.5) * 10;
      return basePrice + variance + (i * 0.5);
    });

    return {
      symbol,
      price: basePrice + change,
      change,
      change_percent: changePercent,
      volume: Math.floor(Math.random() * 10000000),
      chart_data: {
        dates,
        open: prices,
        high: prices.map(p => p + Math.random() * 5),
        low: prices.map(p => p - Math.random() * 5),
        close: prices,
        volume: dates.map(() => Math.floor(Math.random() * 1000000))
      }
    };
  };

  // Initialize with mock data
  useEffect(() => {
    if (!marketData) {
      setMarketData(generateMockMarketData(selectedSymbol));
    }
  }, [selectedSymbol, marketData]);

  // Chart data for Plotly
  const chartData = marketData ? [{
    x: marketData.chart_data.dates,
    close: marketData.chart_data.close,
    decreasing: { line: { color: '#ef4444' } },
    high: marketData.chart_data.high,
    increasing: { line: { color: '#22c55e' } },
    low: marketData.chart_data.low,
    open: marketData.chart_data.open,
    type: 'candlestick' as const,
    name: selectedSymbol
  }] : [];

  const tierColors = {
    free: 'text-gray-400',
    web_pro: 'text-blue-400',
    desktop_pro: 'text-purple-400',
    enterprise: 'text-yellow-400'
  };

  const tierIcons = {
    free: <AlertCircle className="w-5 h-5" />,
    web_pro: <Zap className="w-5 h-5" />,
    desktop_pro: <Crown className="w-5 h-5" />,
    enterprise: <Crown className="w-5 h-5" />
  };

  return (
    <div className="dashboard min-h-screen bg-gray-900 pt-20 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2">
                Welcome back, {user?.username}!
              </h1>
              <p className="text-gray-400">
                Your AI-powered trading dashboard
              </p>
            </div>

            <div className="bg-gray-800 p-4 rounded-lg border border-gray-700">
              <div className="flex items-center text-white mb-2">
                {user && tierIcons[user.subscription_tier as keyof typeof tierIcons]}
                <span className={`ml-2 font-semibold ${user && tierColors[user.subscription_tier as keyof typeof tierColors]}`}>
                  {user?.subscription_tier.replace('_', ' ').toUpperCase()}
                </span>
              </div>
              <div className="text-sm text-gray-400">
                {user?.queries_remaining === -1
                  ? 'Unlimited queries'
                  : `${user?.queries_remaining} queries left`
                }
              </div>
            </div>
          </div>
        </div>

        {/* Main Dashboard Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Watchlist */}
          <div className="lg:col-span-1">
            <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <BarChart3 className="w-5 h-5 mr-2 text-blue-400" />
                Watchlist
              </h3>
              <div className="space-y-2">
                {watchlist.map((symbol) => (
                  <button
                    key={symbol}
                    onClick={() => setSelectedSymbol(symbol)}
                    className={`w-full p-3 rounded-lg text-left transition-colors ${
                      selectedSymbol === symbol
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                    }`}
                  >
                    <div className="font-semibold">{symbol}</div>
                    <div className="text-sm opacity-75">
                      {symbol === selectedSymbol && marketData ? (
                        <span className={marketData.change >= 0 ? 'text-green-400' : 'text-red-400'}>
                          ${marketData.price.toFixed(2)} ({marketData.change_percent.toFixed(2)}%)
                        </span>
                      ) : (
                        'Click to view'
                      )}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Main Chart Area */}
          <div className="lg:col-span-2">
            <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
              <div className="flex justify-between items-center mb-6">
                <div>
                  <h2 className="text-2xl font-bold text-white">{selectedSymbol}</h2>
                  {marketData && (
                    <div className="flex items-center mt-2">
                      <span className="text-2xl font-semibold text-white mr-4">
                        ${marketData.price.toFixed(2)}
                      </span>
                      <span className={`text-lg ${marketData.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {marketData.change >= 0 ? '+' : ''}{marketData.change.toFixed(2)}
                        ({marketData.change_percent.toFixed(2)}%)
                      </span>
                    </div>
                  )}
                </div>
                <div className="text-right">
                  <div className="text-sm text-gray-400">Volume</div>
                  <div className="text-white font-semibold">
                    {marketData?.volume.toLocaleString()}
                  </div>
                </div>
              </div>

              {/* Chart */}
              <div className="h-96">
                {marketData ? (
                  <Plot
                    data={chartData}
                    layout={{
                      title: {
                        text: `${selectedSymbol} - Real-time Chart`,
                        font: { color: '#ffffff' }
                      },
                      xaxis: {
                        title: 'Date',
                        gridcolor: '#374151',
                        color: '#9ca3af'
                      },
                      yaxis: {
                        title: 'Price ($)',
                        gridcolor: '#374151',
                        color: '#9ca3af'
                      },
                      paper_bgcolor: '#1f2937',
                      plot_bgcolor: '#1f2937',
                      font: { color: '#ffffff' },
                      margin: { t: 50, r: 20, b: 50, l: 60 }
                    }}
                    style={{ width: '100%', height: '100%' }}
                    config={{ responsive: true, displayModeBar: false }}
                  />
                ) : (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-gray-400">Loading chart data...</div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* AI Analysis Panel */}
          <div className="lg:col-span-1">
            <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <Brain className="w-5 h-5 mr-2 text-purple-400" />
                AI Analysis
              </h3>

              {/* AI Query Input */}
              <div className="mb-6">
                <textarea
                  value={aiQuery}
                  onChange={(e) => setAiQuery(e.target.value)}
                  placeholder={`Ask SuperNova AI about ${selectedSymbol}...`}
                  className="w-full p-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 resize-none"
                  rows={3}
                />
                <button
                  onClick={handleAIQuery}
                  disabled={aiAnalysisMutation.isLoading || user?.queries_remaining === 0}
                  className="w-full mt-3 bg-purple-600 hover:bg-purple-700 disabled:bg-gray-600 text-white py-2 px-4 rounded-lg font-semibold transition-colors flex items-center justify-center"
                >
                  {aiAnalysisMutation.isLoading ? (
                    'Analyzing...'
                  ) : (
                    <>
                      <Send className="w-4 h-4 mr-2" />
                      Analyze with AI
                    </>
                  )}
                </button>
              </div>

              {/* AI Results */}
              {analysis && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="space-y-4"
                >
                  <div className="bg-gray-700 p-4 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm text-gray-400">AI Analysis</span>
                      <span className="text-xs text-gray-500">
                        {analysis.analysis_time_ms}ms
                      </span>
                    </div>

                    {analysis.insights.map((insight, index) => (
                      <div key={index} className="mb-3 last:mb-0">
                        <div className="flex items-center mb-2">
                          <span className="text-sm font-semibold text-white">
                            {insight.type.replace('_', ' ').toUpperCase()}
                          </span>
                          <span className="ml-2 text-xs bg-blue-600 text-white px-2 py-1 rounded">
                            {(insight.confidence * 100).toFixed(0)}% confidence
                          </span>
                        </div>
                        <p className="text-sm text-gray-300">{insight.message}</p>
                      </div>
                    ))}

                    {analysis.recommendation && (
                      <div className="mt-4 p-3 bg-gray-600 rounded border-l-4 border-blue-400">
                        <div className="text-sm font-semibold text-white mb-1">
                          Recommendation: {analysis.recommendation.action}
                        </div>
                        <div className="text-xs text-gray-300">
                          {analysis.recommendation.rationale}
                        </div>
                      </div>
                    )}
                  </div>
                </motion.div>
              )}

              {/* Upgrade CTA for free users */}
              {user?.subscription_tier === 'free' && user?.queries_remaining <= 5 && (
                <div className="mt-6 p-4 bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg">
                  <div className="text-white font-semibold mb-2">
                    Running low on queries?
                  </div>
                  <div className="text-blue-100 text-sm mb-3">
                    Upgrade to Web Pro for unlimited AI analysis
                  </div>
                  <button className="w-full bg-white text-blue-600 py-2 px-4 rounded font-semibold text-sm hover:bg-gray-100 transition-colors">
                    Upgrade Now
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Quick Stats Row */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-8">
          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <div className="flex items-center">
              <TrendingUp className="w-8 h-8 text-green-400 mr-3" />
              <div>
                <div className="text-2xl font-bold text-white">+12.5%</div>
                <div className="text-gray-400 text-sm">Portfolio Return</div>
              </div>
            </div>
          </div>

          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <div className="flex items-center">
              <DollarSign className="w-8 h-8 text-blue-400 mr-3" />
              <div>
                <div className="text-2xl font-bold text-white">$12,450</div>
                <div className="text-gray-400 text-sm">Portfolio Value</div>
              </div>
            </div>
          </div>

          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <div className="flex items-center">
              <Brain className="w-8 h-8 text-purple-400 mr-3" />
              <div>
                <div className="text-2xl font-bold text-white">{user?.monthly_queries_used || 0}</div>
                <div className="text-gray-400 text-sm">AI Queries This Month</div>
              </div>
            </div>
          </div>

          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <div className="flex items-center">
              <BarChart3 className="w-8 h-8 text-yellow-400 mr-3" />
              <div>
                <div className="text-2xl font-bold text-white">8</div>
                <div className="text-gray-400 text-sm">Active Positions</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;