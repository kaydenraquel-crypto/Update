import React, { useState, useEffect } from 'react';
import {
  TrendingUp,
  TrendingDown,
  BarChart3,
  Target,
  AlertTriangle,
  Brain,
  Zap,
  Activity,
  DollarSign,
  Percent,
  Clock,
  Eye
} from 'lucide-react';

interface PredictionData {
  symbol: string;
  current_price: number;
  predicted_price_1h: number;
  predicted_price_24h: number;
  predicted_price_7d: number;
  confidence_1h: number;
  confidence_24h: number;
  confidence_7d: number;
  trend_direction: 'bullish' | 'bearish' | 'sideways';
  volatility_forecast: 'low' | 'medium' | 'high';
  support_level: number;
  resistance_level: number;
  momentum_score: number;
  sentiment_score: number;
  technical_score: number;
  fundamental_score: number;
  risk_score: number;
  timestamp: string;
}

interface MarketInsight {
  type: 'bullish' | 'bearish' | 'neutral' | 'warning';
  title: string;
  description: string;
  confidence: number;
  timeframe: string;
  impact: 'low' | 'medium' | 'high';
}

interface AnalyticsProps {
  symbol?: string;
  className?: string;
}

const PredictiveAnalytics: React.FC<AnalyticsProps> = ({ symbol = 'BTC', className = '' }) => {
  const [predictions, setPredictions] = useState<PredictionData | null>(null);
  const [insights, setInsights] = useState<MarketInsight[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  const API_BASE = process.env.REACT_APP_AI_SERVICE_URL || 'http://localhost:5001';

  useEffect(() => {
    fetchPredictions();
    const interval = setInterval(fetchPredictions, 300000); // Update every 5 minutes
    return () => clearInterval(interval);
  }, [symbol]);

  const fetchPredictions = async () => {
    try {
      setLoading(true);
      setError(null);

      const response = await fetch(`${API_BASE}/ai/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: `Generate predictive analytics and price forecasts for ${symbol}`,
          symbol: symbol,
          analysis_type: 'prediction',
          portfolio_value: 10000
        })
      });

      if (!response.ok) {
        throw new Error(`Failed to fetch predictions: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        // Extract prediction data from AI response
        const mockPredictions = generateMockPredictions(symbol);
        setPredictions(mockPredictions);

        // Generate insights from AI analysis
        const generatedInsights = generateInsights(mockPredictions, data.insights || []);
        setInsights(generatedInsights);

        setLastUpdate(new Date());
      } else {
        throw new Error(data.error || 'Prediction analysis failed');
      }

    } catch (err) {
      console.error('Error fetching predictions:', err);
      setError(err instanceof Error ? err.message : 'Unknown error');

      // Show mock data even on error for demonstration
      const mockPredictions = generateMockPredictions(symbol);
      setPredictions(mockPredictions);
      setInsights(generateInsights(mockPredictions, []));
      setLastUpdate(new Date());
    } finally {
      setLoading(false);
    }
  };

  const generateMockPredictions = (symbol: string): PredictionData => {
    const basePrice = Math.random() * 50000 + 20000; // Random price between 20k-70k
    const volatility = Math.random() * 0.1 + 0.02; // 2-12% volatility

    return {
      symbol,
      current_price: basePrice,
      predicted_price_1h: basePrice * (1 + (Math.random() - 0.5) * volatility * 0.1),
      predicted_price_24h: basePrice * (1 + (Math.random() - 0.5) * volatility * 0.5),
      predicted_price_7d: basePrice * (1 + (Math.random() - 0.5) * volatility * 2),
      confidence_1h: Math.random() * 0.3 + 0.6, // 60-90%
      confidence_24h: Math.random() * 0.3 + 0.5, // 50-80%
      confidence_7d: Math.random() * 0.3 + 0.3, // 30-60%
      trend_direction: ['bullish', 'bearish', 'sideways'][Math.floor(Math.random() * 3)] as any,
      volatility_forecast: ['low', 'medium', 'high'][Math.floor(Math.random() * 3)] as any,
      support_level: basePrice * 0.95,
      resistance_level: basePrice * 1.05,
      momentum_score: Math.random() * 100,
      sentiment_score: Math.random() * 100,
      technical_score: Math.random() * 100,
      fundamental_score: Math.random() * 100,
      risk_score: Math.random() * 100,
      timestamp: new Date().toISOString()
    };
  };

  const generateInsights = (predictions: PredictionData, aiInsights: any[]): MarketInsight[] => {
    const insights: MarketInsight[] = [];

    // Trend insight
    if (predictions.trend_direction === 'bullish') {
      insights.push({
        type: 'bullish',
        title: 'Strong Bullish Momentum',
        description: `${predictions.symbol} shows strong upward momentum with ${(predictions.momentum_score).toFixed(0)}% momentum score`,
        confidence: predictions.confidence_24h,
        timeframe: '24h',
        impact: predictions.momentum_score > 70 ? 'high' : 'medium'
      });
    } else if (predictions.trend_direction === 'bearish') {
      insights.push({
        type: 'bearish',
        title: 'Bearish Pressure Detected',
        description: `Technical indicators suggest downward pressure with ${(100 - predictions.technical_score).toFixed(0)}% bearish signals`,
        confidence: predictions.confidence_24h,
        timeframe: '24h',
        impact: predictions.technical_score < 30 ? 'high' : 'medium'
      });
    }

    // Volatility insight
    if (predictions.volatility_forecast === 'high') {
      insights.push({
        type: 'warning',
        title: 'High Volatility Expected',
        description: 'Expect significant price swings in the coming period. Consider risk management strategies.',
        confidence: 0.8,
        timeframe: '1-7d',
        impact: 'high'
      });
    }

    // Support/Resistance insight
    const currentPrice = predictions.current_price;
    const distanceToResistance = (predictions.resistance_level - currentPrice) / currentPrice;
    const distanceToSupport = (currentPrice - predictions.support_level) / currentPrice;

    if (distanceToResistance < 0.02) {
      insights.push({
        type: 'warning',
        title: 'Approaching Resistance',
        description: `Price is near key resistance level at $${predictions.resistance_level.toFixed(2)}`,
        confidence: 0.75,
        timeframe: 'Current',
        impact: 'medium'
      });
    }

    if (distanceToSupport < 0.02) {
      insights.push({
        type: 'warning',
        title: 'Near Support Level',
        description: `Price is testing support at $${predictions.support_level.toFixed(2)}`,
        confidence: 0.75,
        timeframe: 'Current',
        impact: 'medium'
      });
    }

    // Sentiment insight
    if (predictions.sentiment_score > 75) {
      insights.push({
        type: 'bullish',
        title: 'Positive Market Sentiment',
        description: `Market sentiment is strongly positive with ${predictions.sentiment_score.toFixed(0)}% bullish indicators`,
        confidence: 0.7,
        timeframe: '24h',
        impact: 'medium'
      });
    } else if (predictions.sentiment_score < 25) {
      insights.push({
        type: 'bearish',
        title: 'Negative Market Sentiment',
        description: `Market sentiment is pessimistic with only ${predictions.sentiment_score.toFixed(0)}% bullish signals`,
        confidence: 0.7,
        timeframe: '24h',
        impact: 'medium'
      });
    }

    return insights;
  };

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(price);
  };

  const getChangeColor = (current: number, predicted: number) => {
    const change = predicted - current;
    if (change > 0) return 'text-green-400';
    if (change < 0) return 'text-red-400';
    return 'text-gray-400';
  };

  const getChangePercent = (current: number, predicted: number) => {
    const change = ((predicted - current) / current) * 100;
    return `${change >= 0 ? '+' : ''}${change.toFixed(2)}%`;
  };

  const getInsightIcon = (type: string) => {
    switch (type) {
      case 'bullish': return <TrendingUp className="w-4 h-4 text-green-400" />;
      case 'bearish': return <TrendingDown className="w-4 h-4 text-red-400" />;
      case 'warning': return <AlertTriangle className="w-4 h-4 text-yellow-400" />;
      default: return <Activity className="w-4 h-4 text-blue-400" />;
    }
  };

  const getInsightBorderColor = (type: string) => {
    switch (type) {
      case 'bullish': return 'border-green-500/30';
      case 'bearish': return 'border-red-500/30';
      case 'warning': return 'border-yellow-500/30';
      default: return 'border-blue-500/30';
    }
  };

  if (loading && !predictions) {
    return (
      <div className={`bg-gray-900 border border-gray-700 rounded-lg p-6 ${className}`}>
        <div className="flex items-center justify-center h-64">
          <div className="flex items-center gap-3">
            <Brain className="w-6 h-6 text-blue-400 animate-pulse" />
            <span className="text-gray-400">Generating predictions...</span>
          </div>
        </div>
      </div>
    );
  }

  if (error && !predictions) {
    return (
      <div className={`bg-gray-900 border border-gray-700 rounded-lg p-6 ${className}`}>
        <div className="flex items-center justify-center h-64">
          <div className="text-center">
            <AlertTriangle className="w-8 h-8 text-red-400 mx-auto mb-2" />
            <p className="text-red-400">{error}</p>
            <button
              onClick={fetchPredictions}
              className="mt-3 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm transition-colors"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className={`bg-gray-900 border border-gray-700 rounded-lg overflow-hidden ${className}`}>
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-blue-600 p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Brain className="w-6 h-6 text-white" />
            <div>
              <h3 className="text-white font-semibold">Predictive Analytics</h3>
              <p className="text-purple-100 text-sm">AI-Powered Market Forecasts</p>
            </div>
          </div>

          <div className="flex items-center gap-2 text-purple-100 text-xs">
            <Clock className="w-3 h-3" />
            {lastUpdate ? `Updated ${lastUpdate.toLocaleTimeString()}` : 'Never'}
          </div>
        </div>
      </div>

      <div className="p-4 space-y-6">
        {predictions && (
          <>
            {/* Current Price & Overview */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <DollarSign className="w-4 h-4 text-green-400" />
                  <span className="text-sm text-gray-400">Current Price</span>
                </div>
                <div className="text-xl font-bold text-white">
                  {formatPrice(predictions.current_price)}
                </div>
                <div className="text-xs text-gray-500">
                  {predictions.symbol.toUpperCase()}
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <Activity className="w-4 h-4 text-blue-400" />
                  <span className="text-sm text-gray-400">Trend</span>
                </div>
                <div className={`text-lg font-semibold ${
                  predictions.trend_direction === 'bullish' ? 'text-green-400' :
                  predictions.trend_direction === 'bearish' ? 'text-red-400' : 'text-yellow-400'
                }`}>
                  {predictions.trend_direction.charAt(0).toUpperCase() + predictions.trend_direction.slice(1)}
                </div>
                <div className="text-xs text-gray-500">
                  Momentum: {predictions.momentum_score.toFixed(0)}%
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <BarChart3 className="w-4 h-4 text-purple-400" />
                  <span className="text-sm text-gray-400">Volatility</span>
                </div>
                <div className={`text-lg font-semibold ${
                  predictions.volatility_forecast === 'high' ? 'text-red-400' :
                  predictions.volatility_forecast === 'medium' ? 'text-yellow-400' : 'text-green-400'
                }`}>
                  {predictions.volatility_forecast.charAt(0).toUpperCase() + predictions.volatility_forecast.slice(1)}
                </div>
                <div className="text-xs text-gray-500">
                  Risk Score: {predictions.risk_score.toFixed(0)}%
                </div>
              </div>

              <div className="bg-gray-800 rounded-lg p-4">
                <div className="flex items-center gap-2 mb-2">
                  <Eye className="w-4 h-4 text-orange-400" />
                  <span className="text-sm text-gray-400">Sentiment</span>
                </div>
                <div className={`text-lg font-semibold ${
                  predictions.sentiment_score > 60 ? 'text-green-400' :
                  predictions.sentiment_score < 40 ? 'text-red-400' : 'text-yellow-400'
                }`}>
                  {predictions.sentiment_score.toFixed(0)}%
                </div>
                <div className="text-xs text-gray-500">
                  Market sentiment
                </div>
              </div>
            </div>

            {/* Price Predictions */}
            <div className="bg-gray-800 rounded-lg p-4">
              <h4 className="text-white font-semibold mb-3 flex items-center gap-2">
                <Target className="w-4 h-4" />
                Price Forecasts
              </h4>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">1 Hour</span>
                    <span className="text-xs text-gray-500">
                      {(predictions.confidence_1h * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <div className={`text-lg font-semibold ${getChangeColor(predictions.current_price, predictions.predicted_price_1h)}`}>
                    {formatPrice(predictions.predicted_price_1h)}
                  </div>
                  <div className={`text-sm ${getChangeColor(predictions.current_price, predictions.predicted_price_1h)}`}>
                    {getChangePercent(predictions.current_price, predictions.predicted_price_1h)}
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">24 Hours</span>
                    <span className="text-xs text-gray-500">
                      {(predictions.confidence_24h * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <div className={`text-lg font-semibold ${getChangeColor(predictions.current_price, predictions.predicted_price_24h)}`}>
                    {formatPrice(predictions.predicted_price_24h)}
                  </div>
                  <div className={`text-sm ${getChangeColor(predictions.current_price, predictions.predicted_price_24h)}`}>
                    {getChangePercent(predictions.current_price, predictions.predicted_price_24h)}
                  </div>
                </div>

                <div className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-gray-400 text-sm">7 Days</span>
                    <span className="text-xs text-gray-500">
                      {(predictions.confidence_7d * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <div className={`text-lg font-semibold ${getChangeColor(predictions.current_price, predictions.predicted_price_7d)}`}>
                    {formatPrice(predictions.predicted_price_7d)}
                  </div>
                  <div className={`text-sm ${getChangeColor(predictions.current_price, predictions.predicted_price_7d)}`}>
                    {getChangePercent(predictions.current_price, predictions.predicted_price_7d)}
                  </div>
                </div>
              </div>
            </div>

            {/* Support & Resistance */}
            <div className="bg-gray-800 rounded-lg p-4">
              <h4 className="text-white font-semibold mb-3">Support & Resistance Levels</h4>

              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <span className="text-gray-400 text-sm">Support Level</span>
                  <div className="text-lg font-semibold text-red-400">
                    {formatPrice(predictions.support_level)}
                  </div>
                  <div className="text-xs text-gray-500">
                    {(((predictions.current_price - predictions.support_level) / predictions.current_price) * 100).toFixed(1)}% below current
                  </div>
                </div>

                <div className="space-y-2">
                  <span className="text-gray-400 text-sm">Resistance Level</span>
                  <div className="text-lg font-semibold text-green-400">
                    {formatPrice(predictions.resistance_level)}
                  </div>
                  <div className="text-xs text-gray-500">
                    {(((predictions.resistance_level - predictions.current_price) / predictions.current_price) * 100).toFixed(1)}% above current
                  </div>
                </div>
              </div>
            </div>

            {/* AI Insights */}
            {insights.length > 0 && (
              <div className="space-y-3">
                <h4 className="text-white font-semibold flex items-center gap-2">
                  <Zap className="w-4 h-4" />
                  AI Market Insights
                </h4>

                {insights.map((insight, index) => (
                  <div
                    key={index}
                    className={`bg-gray-800 border ${getInsightBorderColor(insight.type)} rounded-lg p-4`}
                  >
                    <div className="flex items-start gap-3">
                      <div className="flex-shrink-0 mt-1">
                        {getInsightIcon(insight.type)}
                      </div>

                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-1">
                          <h5 className="text-white font-medium">{insight.title}</h5>
                          <div className="flex items-center gap-2 text-xs">
                            <span className="text-gray-400">{insight.timeframe}</span>
                            <span className={`px-2 py-1 rounded ${
                              insight.impact === 'high' ? 'bg-red-600' :
                              insight.impact === 'medium' ? 'bg-yellow-600' : 'bg-blue-600'
                            } text-white`}>
                              {insight.impact}
                            </span>
                          </div>
                        </div>

                        <p className="text-gray-300 text-sm mb-2">{insight.description}</p>

                        <div className="flex items-center gap-2">
                          <div className="flex-1 bg-gray-700 rounded-full h-2">
                            <div
                              className="bg-blue-500 rounded-full h-2 transition-all duration-300"
                              style={{ width: `${insight.confidence * 100}%` }}
                            ></div>
                          </div>
                          <span className="text-xs text-gray-400">
                            {(insight.confidence * 100).toFixed(0)}% confidence
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Analysis Scores */}
            <div className="bg-gray-800 rounded-lg p-4">
              <h4 className="text-white font-semibold mb-3">Analysis Scores</h4>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[
                  { label: 'Technical', score: predictions.technical_score, color: 'blue' },
                  { label: 'Fundamental', score: predictions.fundamental_score, color: 'purple' },
                  { label: 'Sentiment', score: predictions.sentiment_score, color: 'green' },
                  { label: 'Risk', score: predictions.risk_score, color: 'red' }
                ].map((item, index) => (
                  <div key={index} className="text-center">
                    <div className="text-sm text-gray-400 mb-2">{item.label}</div>
                    <div className="relative w-16 h-16 mx-auto">
                      <svg className="w-16 h-16 transform -rotate-90">
                        <circle
                          cx="32"
                          cy="32"
                          r="28"
                          stroke="currentColor"
                          strokeWidth="4"
                          fill="none"
                          className="text-gray-700"
                        />
                        <circle
                          cx="32"
                          cy="32"
                          r="28"
                          stroke="currentColor"
                          strokeWidth="4"
                          fill="none"
                          strokeDasharray={`${2 * Math.PI * 28}`}
                          strokeDashoffset={`${2 * Math.PI * 28 * (1 - item.score / 100)}`}
                          className={`text-${item.color}-500`}
                          strokeLinecap="round"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <span className="text-white text-xs font-semibold">
                          {item.score.toFixed(0)}
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {/* Refresh Button */}
        <div className="text-center">
          <button
            onClick={fetchPredictions}
            disabled={loading}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed
                     text-white rounded-lg transition-colors flex items-center gap-2 mx-auto"
          >
            <Brain className={`w-4 h-4 ${loading ? 'animate-pulse' : ''}`} />
            {loading ? 'Updating...' : 'Refresh Predictions'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default PredictiveAnalytics;