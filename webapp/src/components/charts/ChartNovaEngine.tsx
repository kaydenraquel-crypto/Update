import React, { useRef, useEffect, useCallback, useState } from 'react'
import {
  createChart,
  ColorType,
  CandlestickSeries,
  HistogramSeries,
  IChartApi,
  ISeriesApi,
  CandlestickData,
  HistogramData
} from 'lightweight-charts'
import { Activity, TrendingUp, BarChart3, Settings } from 'lucide-react'

// Mock data generator matching ChartNova structure
const generateMockData = (symbol: string, days: number = 30) => {
  const data = []
  let price = 100 + Math.random() * 100
  // Always use integer Unix seconds for Lightweight Charts
  const nowSec = Math.floor(Date.now() / 1000)

  for (let i = days; i >= 0; i--) {
    const timestampSec = nowSec - (i * 24 * 60 * 60)
    const change = (Math.random() - 0.5) * 10
    price = Math.max(10, price + change)

    const open = price
    const high = price + Math.random() * 5
    const low = price - Math.random() * 5
    const close = price + (Math.random() - 0.5) * 3

    data.push({
      time: timestampSec as any,
      open,
      high: Math.max(open, close, high),
      low: Math.min(open, close, low),
      close,
      volume: Math.floor(Math.random() * 1000000)
    })
  }

  return data
}

interface ChartNovaEngineProps {
  symbol?: string
  timeframe?: string
  height?: string | number
  className?: string
  theme?: 'light' | 'dark'
  enableIndicators?: boolean
  enableDrawingTools?: boolean
  onDataLoaded?: (data: any) => void
  onError?: (error: any) => void
}

const ChartNovaEngine: React.FC<ChartNovaEngineProps> = ({
  symbol = 'AAPL',
  timeframe = '1d',
  height = 500,
  className = '',
  theme = 'dark',
  enableIndicators = true,
  enableDrawingTools = true,
  onDataLoaded,
  onError
}) => {
  const containerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const candlestickSeriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null)
  const volumeSeriesRef = useRef<ISeriesApi<"Histogram"> | null>(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [data, setData] = useState<any[]>([])
  const [currentPrice, setCurrentPrice] = useState(0)
  const [priceChange, setPriceChange] = useState({ change: 0, changePercent: 0 })

  // Initialize chart with ChartNova configuration
  const initChart = useCallback(() => {
    if (!containerRef.current) return

    try {
      // Destroy existing chart if it exists
      if (chartRef.current) {
        try {
          chartRef.current.remove()
        } catch (e) {
          console.log('Chart already disposed')
        }
        chartRef.current = null
        candlestickSeriesRef.current = null
        volumeSeriesRef.current = null
      }

      // Create chart with ChartNova styling
      const chart = createChart(containerRef.current, {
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
        rightPriceScale: {
          borderColor: '#333',
          textColor: '#d1d4dc',
          entireTextOnly: false,
          visible: true,
          scaleMargins: {
            top: 0.1,
            bottom: 0.2,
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
        width: containerRef.current.clientWidth,
        height: typeof height === 'number' ? height - 60 : 440, // Account for header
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
        priceFormat: {
          type: 'price',
          precision: 2,
          minMove: 0.01,
        },
      })

      candlestickSeriesRef.current = candlestickSeries

      // Add volume series
      const volumeSeries = chart.addSeries(HistogramSeries, {
        color: '#26a69a',
        priceFormat: {
          type: 'volume',
        },
        priceScaleId: 'volume',
      })

      volumeSeriesRef.current = volumeSeries

      // Configure volume price scale margins on the scale itself
      chart.priceScale('volume').applyOptions({
        scaleMargins: {
          top: 0.8,
          bottom: 0,
        },
        visible: false,
      })

      // Handle resize
      const handleResize = () => {
        if (containerRef.current && chartRef.current) {
          chartRef.current.applyOptions({
            width: containerRef.current.clientWidth
          })
        }
      }

      window.addEventListener('resize', handleResize)

      return () => {
        window.removeEventListener('resize', handleResize)
        try {
          if (chartRef.current) {
            chartRef.current.remove()
            chartRef.current = null
          }
        } catch (e) {
          console.log('Chart cleanup already done')
        }
      }
    } catch (err) {
      console.error('Error initializing chart:', err)
      setError('Failed to initialize chart')
      if (onError) {
        onError(err)
      }
    }
  }, [height, onError])

  // Load chart data
  const loadChartData = useCallback(async () => {
    setLoading(true)
    setError(null)

    try {
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 800))

      // Generate mock data
      const mockData = generateMockData(symbol, 100)
      setData(mockData)

      // Update chart series with safety checks
      if (candlestickSeriesRef.current && volumeSeriesRef.current && chartRef.current) {
        try {
          // Prepare candlestick data
          const candleData = mockData.map(d => ({
            time: d.time,
            open: d.open,
            high: d.high,
            low: d.low,
            close: d.close,
          }))

          // Prepare volume data
          const volumeData = mockData.map(d => ({
            time: d.time,
            value: d.volume,
            color: d.close >= d.open ? '#4ade80' : '#ef4444'
          }))

          candlestickSeriesRef.current.setData(candleData as CandlestickData[])
          volumeSeriesRef.current.setData(volumeData as HistogramData[])
        } catch (chartError) {
          console.error('Error updating chart data:', chartError)
          // Chart might be disposed, reinitialize
          setTimeout(() => {
            initChart()
            setTimeout(() => loadChartData(), 100)
          }, 100)
          return
        }

        // Update price info
        const latest = mockData[mockData.length - 1]
        const previous = mockData[mockData.length - 2] || latest

        setCurrentPrice(latest.close)
        const change = latest.close - previous.close
        const changePercent = (change / previous.close) * 100
        setPriceChange({ change, changePercent })
      }

      if (onDataLoaded) {
        onDataLoaded(mockData)
      }
    } catch (err) {
      const errorMsg = 'Failed to load chart data'
      console.error(errorMsg, err)
      setError(errorMsg)
      if (onError) {
        onError(err)
      }
    } finally {
      setLoading(false)
    }
  }, [symbol, timeframe, onDataLoaded, onError])

  // Initialize chart on mount with delay
  useEffect(() => {
    let mounted = true
    const timer = setTimeout(() => {
      if (mounted) {
        const cleanup = initChart()
        return cleanup
      }
    }, 50)

    return () => {
      mounted = false
      clearTimeout(timer)
    }
  }, [initChart])

  // Load data when symbol or timeframe changes
  useEffect(() => {
    const timer = setTimeout(() => {
      if (chartRef.current && !loading) {
        loadChartData()
      }
    }, 100)

    return () => clearTimeout(timer)
  }, [symbol, timeframe])

  const isPositive = priceChange.change >= 0

  if (error) {
    return (
      <div
        className={`chart-container flex items-center justify-center bg-dark-800 rounded-lg ${className}`}
        style={{ height }}
      >
        <div className="text-center text-bearish-400">
          <Activity className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p className="text-lg font-medium">Chart Error</p>
          <p className="text-sm text-gray-500 mt-2">{error}</p>
          <button
            onClick={() => {
              initChart()
              loadChartData()
            }}
            className="btn-primary mt-4"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className={`chart-container bg-dark-800 rounded-lg ${className}`} style={{ height }}>
      {/* Chart Header */}
      <div className="flex items-center justify-between p-4 border-b border-dark-700">
        <div className="flex items-center space-x-4">
          <h3 className="text-lg font-semibold text-white">{symbol}</h3>
          <div className="flex items-center space-x-2">
            <span className="text-xl font-bold text-white">
              ${currentPrice.toFixed(2)}
            </span>
            <span className={`text-sm flex items-center ${isPositive ? 'text-bullish-400' : 'text-bearish-400'}`}>
              <TrendingUp className={`h-4 w-4 mr-1 ${!isPositive ? 'rotate-180' : ''}`} />
              {isPositive ? '+' : ''}{priceChange.change.toFixed(2)} ({isPositive ? '+' : ''}{priceChange.changePercent.toFixed(2)}%)
            </span>
          </div>
        </div>

        <div className="flex items-center space-x-2">
          {enableIndicators && (
            <button
              className="p-2 text-gray-400 hover:text-white transition-colors"
              title="Technical Indicators"
            >
              <BarChart3 className="h-5 w-5" />
            </button>
          )}
          {enableDrawingTools && (
            <button
              className="p-2 text-gray-400 hover:text-white transition-colors"
              title="Drawing Tools"
            >
              <Settings className="h-5 w-5" />
            </button>
          )}
        </div>
      </div>

      {/* Chart Area */}
      <div className="relative" style={{ height: typeof height === 'number' ? height - 60 : 'calc(100% - 60px)' }}>
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center bg-dark-800 z-10">
            <div className="text-center">
              <div className="w-12 h-12 border-4 border-primary-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
              <p className="text-gray-400">Loading {symbol} chart...</p>
              <p className="text-gray-500 text-sm mt-2">Timeframe: {timeframe}</p>
            </div>
          </div>
        )}
        <div ref={containerRef} className="w-full h-full" />
      </div>
    </div>
  )
}

export default ChartNovaEngine
