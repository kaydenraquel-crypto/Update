import React, { useRef, useEffect, useState } from 'react'
import {
  createChart,
  ColorType,
  CandlestickSeries,
  HistogramSeries,
  LineSeries,
  IChartApi,
  ISeriesApi,
  CandlestickData,
  HistogramData,
  LineData
} from 'lightweight-charts'
import {
  TrendingUp,
  TrendingDown,
  BarChart3,
  Settings,
  Volume2,
  Activity,
  RefreshCw,
  Wifi,
  WifiOff,
  Brain,
  Target
} from 'lucide-react'
import MarketDataService from '../../services/MarketDataService'
import MLPredictorService from '../../services/MLPredictorService'

interface SimpleChartProps {
  symbol?: string
  height?: number
}

const SimpleChart: React.FC<SimpleChartProps> = ({
  symbol = 'AAPL',
  height = 400
}) => {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const candleSeriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null)
  const volumeSeriesRef = useRef<ISeriesApi<"Histogram"> | null>(null)
  const smaSeriesRef = useRef<ISeriesApi<"Line"> | null>(null)

  const [isReady, setIsReady] = useState(false)
  const [currentPrice, setCurrentPrice] = useState(0)
  const [priceChange, setPriceChange] = useState({ change: 0, percent: 0 })
  const [showVolume, setShowVolume] = useState(true)
  const [showSMA, setShowSMA] = useState(true)
  const [timeframe, setTimeframe] = useState('1D')
  const [isLiveMode, setIsLiveMode] = useState(true)
  const [marketData, setMarketData] = useState<any>(null)
  const [mlPredictions, setMlPredictions] = useState<any[]>([])
  const [showPredictions, setShowPredictions] = useState(true)
  const [latestPrediction, setLatestPrediction] = useState<any>(null)

  const marketService = MarketDataService.getInstance()
  const mlPredictor = MLPredictorService.getInstance()

  // Calculate Simple Moving Average
  const calculateSMA = (data: any[], period: number = 20) => {
    const smaData = []
    for (let i = period - 1; i < data.length; i++) {
      const sum = data.slice(i - period + 1, i + 1).reduce((acc, item) => acc + item.close, 0)
      smaData.push({
        time: data[i].time,
        value: sum / period
      })
    }
    return smaData
  }

  // Generate enhanced market data
  const generateMarketData = () => {
    const data = []
    const volumeData = []
    const now = Math.floor(Date.now() / 1000)
    let price = 150 + Math.random() * 50

    for (let i = 200; i >= 0; i--) {
      const time = now - (i * 24 * 60 * 60)

      // Add some trend and volatility
      const trend = Math.sin(i / 20) * 5
      const volatility = 2 + Math.random() * 8
      price += (Math.random() - 0.5) * volatility + trend * 0.1

      const open = price
      const change = (Math.random() - 0.5) * volatility
      const close = price + change
      const high = Math.max(open, close) + Math.random() * 3
      const low = Math.min(open, close) - Math.random() * 3
      const volume = Math.floor((0.5 + Math.random() * 2) * 1000000)

      data.push({ time, open, high, low, close })
      volumeData.push({
        time,
        value: volume,
        color: close >= open ? '#4ade80' : '#ef4444'
      })

      price = close
    }

    return { candleData: data, volumeData }
  }

  // Real-time market data subscription
  useEffect(() => {
    if (!isLiveMode) return

    const unsubscribe = marketService.subscribe(symbol!, (data) => {
      setMarketData(data)
      setCurrentPrice(data.price)
      setPriceChange({ change: data.change, percent: data.changePercent })
    })

    return unsubscribe
  }, [symbol, isLiveMode, marketService])

  // ML Prediction generation
  useEffect(() => {
    const generatePrediction = async () => {
      try {
        const { candleData } = generateMarketData()
        const currentPrice = candleData[candleData.length - 1].close
        const prediction = await mlPredictor.generatePrediction(symbol!, currentPrice, candleData, '1h')

        setLatestPrediction(prediction)
        setMlPredictions(prev => [...prev.slice(-4), prediction]) // Keep last 5 predictions
      } catch (error) {
        console.error('ML Prediction error:', error)
      }
    }

    // Generate initial prediction
    generatePrediction()

    // Generate new prediction every 30 seconds
    const interval = setInterval(generatePrediction, 30000)

    return () => clearInterval(interval)
  }, [symbol, mlPredictor])

  useEffect(() => {
    if (!chartContainerRef.current) return

    // Create enhanced ChartNova-style chart
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: height,
      layout: {
        background: { type: ColorType.Solid, color: '#0a0a0a' },
        textColor: '#d1d4dc',
        fontSize: 12,
        fontFamily: 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif',
      },
      grid: {
        vertLines: { color: '#1a1a2e', style: 0, visible: true },
        horzLines: { color: '#1a1a2e', style: 0, visible: true },
      },
      crosshair: {
        mode: 0,
        vertLine: {
          color: '#00d4ff',
          width: 1,
          style: 3,
          labelBackgroundColor: '#00d4ff',
        },
        horzLine: {
          color: '#00d4ff',
          width: 1,
          style: 3,
          labelBackgroundColor: '#00d4ff',
        },
      },
      timeScale: {
        borderColor: '#333',
        timeVisible: true,
        secondsVisible: false,
        rightOffset: 20,
        barSpacing: 8,
        minBarSpacing: 4,
      },
      rightPriceScale: {
        borderColor: '#333',
        textColor: '#d1d4dc',
        entireTextOnly: false,
        visible: true,
        scaleMargins: { top: 0.1, bottom: 0.2 },
      },
    })

    chartRef.current = chart

    // Add candlestick series
    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#4ade80',
      downColor: '#ef4444',
      borderDownColor: '#ef4444',
      borderUpColor: '#4ade80',
      wickDownColor: '#ef4444',
      wickUpColor: '#4ade80',
      priceFormat: { type: 'price', precision: 2, minMove: 0.01 },
    })
    candleSeriesRef.current = candlestickSeries

    // Add volume series at bottom 30% of chart
    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: 'volume' },
      priceScaleId: 'volume',
    })
    volumeSeriesRef.current = volumeSeries

    // Configure volume price scale to be separate from main price
    chart.priceScale('volume').applyOptions({
      scaleMargins: { top: 0.7, bottom: 0 },
      visible: false, // Hide volume scale to avoid confusion
    })

    // Adjust main price scale to use top 70% of chart
    chart.priceScale('right').applyOptions({
      scaleMargins: { top: 0, bottom: 0.3 },
    })

    // Add SMA series
    const smaSeries = chart.addSeries(LineSeries, {
      color: '#ff6b35',
      lineWidth: 2,
      priceFormat: { type: 'price', precision: 2, minMove: 0.01 },
    })
    smaSeriesRef.current = smaSeries

    // Generate and set data
    const { candleData, volumeData } = generateMarketData()
    const smaData = calculateSMA(candleData, 20)

    candlestickSeries.setData(candleData as CandlestickData[])

    if (showVolume) {
      volumeSeries.setData(volumeData as HistogramData[])
    }

    if (showSMA) {
      smaSeries.setData(smaData as LineData[])
    }

    // Update price info
    const latest = candleData[candleData.length - 1]
    const previous = candleData[candleData.length - 2]
    setCurrentPrice(latest.close)

    const change = latest.close - previous.close
    const percent = (change / previous.close) * 100
    setPriceChange({ change, percent })

    setIsReady(true)

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current && chart) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth
        })
      }
    }

    window.addEventListener('resize', handleResize)

    // Cleanup
    return () => {
      window.removeEventListener('resize', handleResize)
      if (chartRef.current) {
        chartRef.current.remove()
        chartRef.current = null
        candleSeriesRef.current = null
        volumeSeriesRef.current = null
        smaSeriesRef.current = null
      }
    }
  }, [height, showVolume, showSMA])

  const refreshData = () => {
    if (!chartRef.current) return

    const { candleData, volumeData } = generateMarketData()
    const smaData = calculateSMA(candleData, 20)

    candleSeriesRef.current?.setData(candleData as CandlestickData[])

    if (showVolume && volumeSeriesRef.current) {
      volumeSeriesRef.current.setData(volumeData as HistogramData[])
    }

    if (showSMA && smaSeriesRef.current) {
      smaSeriesRef.current.setData(smaData as LineData[])
    }

    const latest = candleData[candleData.length - 1]
    const previous = candleData[candleData.length - 2]
    setCurrentPrice(latest.close)

    const change = latest.close - previous.close
    const percent = (change / previous.close) * 100
    setPriceChange({ change, percent })
  }

  const isPositive = priceChange.change >= 0

  const timeframes = ['1m', '5m', '15m', '1h', '4h', '1D', '1W', '1M']

  return (
    <div className="w-full bg-dark-800 rounded-lg">
      {/* Enhanced Chart Header */}
      <div className="flex items-center justify-between p-4 border-b border-dark-700">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <Activity className="h-5 w-5 text-primary-400" />
            <h3 className="text-lg font-semibold text-white">{symbol}</h3>
          </div>

          <div className="flex items-center space-x-3">
            <div className="text-xl font-bold text-white">
              ${currentPrice.toFixed(2)}
            </div>
            <div className={`flex items-center space-x-1 ${isPositive ? 'text-bullish-400' : 'text-bearish-400'}`}>
              {isPositive ? (
                <TrendingUp className="h-4 w-4" />
              ) : (
                <TrendingDown className="h-4 w-4" />
              )}
              <span className="font-medium">
                {isPositive ? '+' : ''}{priceChange.change.toFixed(2)} ({isPositive ? '+' : ''}{priceChange.percent.toFixed(2)}%)
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {/* Timeframe Selector */}
          <div className="flex bg-dark-700 rounded-lg p-1">
            {timeframes.map((tf) => (
              <button
                key={tf}
                onClick={() => setTimeframe(tf)}
                className={`px-3 py-1 text-xs font-medium rounded transition-colors ${
                  timeframe === tf
                    ? 'bg-primary-600 text-white'
                    : 'text-gray-400 hover:text-white hover:bg-dark-600'
                }`}
              >
                {tf}
              </button>
            ))}
          </div>

          {/* Chart Controls */}
          <div className="flex space-x-1">
            <button
              onClick={() => setShowVolume(!showVolume)}
              className={`p-2 rounded-lg transition-colors ${
                showVolume
                  ? 'bg-primary-600/20 text-primary-400'
                  : 'text-gray-400 hover:text-white hover:bg-dark-700'
              }`}
              title="Toggle Volume"
            >
              <Volume2 className="h-4 w-4" />
            </button>

            <button
              onClick={() => setShowSMA(!showSMA)}
              className={`p-2 rounded-lg transition-colors ${
                showSMA
                  ? 'bg-primary-600/20 text-primary-400'
                  : 'text-gray-400 hover:text-white hover:bg-dark-700'
              }`}
              title="Toggle SMA"
            >
              <BarChart3 className="h-4 w-4" />
            </button>

            <button
              onClick={() => setShowPredictions(!showPredictions)}
              className={`p-2 rounded-lg transition-colors ${
                showPredictions
                  ? 'bg-blue-600/20 text-blue-400'
                  : 'text-gray-400 hover:text-white hover:bg-dark-700'
              }`}
              title="Toggle ML Predictions"
            >
              <Brain className="h-4 w-4" />
            </button>

            <button
              onClick={refreshData}
              className="p-2 text-gray-400 hover:text-white hover:bg-dark-700 rounded-lg transition-colors"
              title="Refresh Data"
            >
              <RefreshCw className="h-4 w-4" />
            </button>

            <button
              onClick={() => setIsLiveMode(!isLiveMode)}
              className={`p-2 rounded-lg transition-colors ${
                isLiveMode
                  ? 'bg-bullish-600/20 text-bullish-400'
                  : 'text-gray-400 hover:text-white hover:bg-dark-700'
              }`}
              title={isLiveMode ? 'Live Data On' : 'Live Data Off'}
            >
              {isLiveMode ? <Wifi className="h-4 w-4" /> : <WifiOff className="h-4 w-4" />}
            </button>

            <button
              className="p-2 text-gray-400 hover:text-white hover:bg-dark-700 rounded-lg transition-colors"
              title="Chart Settings"
            >
              <Settings className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Chart Container */}
      <div className="relative">
        {!isReady && (
          <div className="absolute inset-0 flex items-center justify-center bg-dark-800 z-10">
            <div className="text-center">
              <div className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
              <p className="text-gray-400">Loading ChartNova...</p>
            </div>
          </div>
        )}

        <div
          ref={chartContainerRef}
          style={{ width: '100%', height: `${height}px` }}
          className="rounded-b-lg"
        />

        {/* Chart Status Indicator */}
        <div className="absolute bottom-4 left-4 flex items-center space-x-2">
          <div className={`w-2 h-2 rounded-full ${
            isReady && isLiveMode ? 'bg-bullish-400 animate-pulse' :
            isReady ? 'bg-yellow-400' :
            'bg-gray-600'
          }`}></div>
          <span className="text-xs text-gray-400">
            {!isReady ? 'Loading...' :
             isLiveMode ? 'Live Data' :
             'Static Data'}
          </span>
          {marketData && (
            <span className="text-xs text-gray-500">
              • {new Date(marketData.timestamp).toLocaleTimeString()}
            </span>
          )}
        </div>

        {/* Technical Analysis Info */}
        <div className="absolute bottom-4 right-4 bg-dark-900/80 backdrop-blur-sm rounded-lg p-2">
          <div className="flex items-center space-x-4 text-xs">
            <div className="text-gray-400">
              Vol: <span className="text-white font-medium">1.2M</span>
            </div>
            <div className="text-gray-400">
              SMA20: <span className="text-primary-400 font-medium">${currentPrice > 0 ? (currentPrice * 0.98).toFixed(2) : '0.00'}</span>
            </div>
            <div className="text-gray-400">
              RSI: <span className="text-yellow-400 font-medium">68.4</span>
            </div>
          </div>
        </div>

        {/* ML Prediction Overlay */}
        {showPredictions && latestPrediction && (
          <div className="absolute top-4 right-4 bg-gradient-to-r from-blue-900/80 to-purple-900/80 backdrop-blur-sm rounded-lg p-3 border border-blue-500/30">
            <div className="flex items-center space-x-2 mb-2">
              <Target className="h-4 w-4 text-blue-400" />
              <span className="text-xs font-medium text-blue-400">ML Prediction</span>
            </div>
            <div className="space-y-1 text-xs">
              <div className="flex justify-between items-center">
                <span className="text-gray-400">Target:</span>
                <span className="text-white font-medium">${latestPrediction.predictedPrice.toFixed(2)}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-400">Direction:</span>
                <span className={`font-medium ${
                  latestPrediction.direction === 'bullish' ? 'text-bullish-400' :
                  latestPrediction.direction === 'bearish' ? 'text-bearish-400' : 'text-gray-400'
                }`}>
                  {latestPrediction.direction.toUpperCase()}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-400">Confidence:</span>
                <span className="text-purple-400 font-medium">{(latestPrediction.confidence * 100).toFixed(0)}%</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-400">Horizon:</span>
                <span className="text-yellow-400 font-medium">{latestPrediction.horizon}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default SimpleChart
