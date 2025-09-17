import React, { useRef, useEffect, useCallback, useState, forwardRef, useImperativeHandle } from 'react'
import {
  createChart,
  ColorType,
  CandlestickSeries,
  LineSeries,
  HistogramSeries,
  IChartApi,
  ISeriesApi,
  CandlestickData,
  LineData,
  CrosshairMode,
  PriceScaleMode
} from 'lightweight-charts'
import { Activity, TrendingUp, BarChart3, Settings, Plus, X, Wifi, WifiOff } from 'lucide-react'
import { MACD as MACDLib, RSI as RSILib } from 'technicalindicators'
import MarketDataService from '../../services/MarketDataService'
import { fetchCandles } from '../../services/CandleService'
import IndicatorEngine, { IndicatorType } from '../../indicators/IndicatorEngine'

// ChartNova Integration Types
interface MLPrediction {
  time: number
  predictedPrice: number
  confidence: number
  signal: 'BUY' | 'SELL' | 'HOLD'
  direction: 'UP' | 'DOWN' | 'NEUTRAL'
}

interface ChartNovaProps {
  symbol?: string
  timeframe?: string
  height?: string | number
  className?: string
  theme?: 'light' | 'dark'
  enableIndicators?: boolean
  enableDrawingTools?: boolean
  enableRealTimeData?: boolean
  onDataLoaded?: (data: any) => void
  onError?: (error: any) => void
  onPriceUpdate?: (price: number, change: number) => void
  data?: CandlestickData[]
  mlPredictions?: MLPrediction[]
  showPredictionOverlay?: boolean
  showControls?: boolean
}
export interface EnhancedChartNovaHandle {
  toggleVolume: () => void
  toggleSignals: () => void
  openSignalSettings: () => void
  exportPNG: () => void
  openIndicatorPanel: () => void
  savePreset: () => void
  openPresets: () => void
  openCompare: () => void
  reload: () => void
  setProviderPref: (p: 'auto' | 'polygon' | 'alpha' | 'mock') => void
}

interface IndicatorConfig {
  id: string
  type: IndicatorType
  options: any
  visible: boolean
}

// Timeframe configurations
const TIMEFRAMES = {
  '1m': { interval: 60, periods: 200, label: '1m' },
  '5m': { interval: 300, periods: 200, label: '5m' },
  '15m': { interval: 900, periods: 200, label: '15m' },
  '1h': { interval: 3600, periods: 168, label: '1h' },
  '4h': { interval: 14400, periods: 180, label: '4h' },
  '1D': { interval: 86400, periods: 100, label: '1D' },
  '1W': { interval: 604800, periods: 52, label: '1W' }
}

// Enhanced mock data generator with timeframe support
const generateMockData = (symbol: string, timeframe: string = '1D'): CandlestickData[] => {
  const config = TIMEFRAMES[timeframe as keyof typeof TIMEFRAMES] || TIMEFRAMES['1D']
  const data: CandlestickData[] = []
  let price = 150 + Math.random() * 50 // Start with higher base price
  // Use integer Unix seconds for Lightweight Charts compatibility
  const nowSec = Math.floor(Date.now() / 1000)

  // Adjust volatility based on timeframe
  const getVolatility = (tf: string) => {
    switch (tf) {
      case '1m': return 0.3
      case '5m': return 0.8
      case '15m': return 1.2
      case '1h': return 2.0
      case '4h': return 3.5
      case '1D': return 5.0
      case '1W': return 8.0
      default: return 2.0
    }
  }

  const volatility = getVolatility(timeframe)
  let trend = (Math.random() - 0.5) * 0.02 // Small trend component

  for (let i = config.periods; i >= 0; i--) {
    const timestampSec = nowSec - (i * config.interval)

    // Add some trend and noise
    const trendChange = trend * volatility
    const randomChange = (Math.random() - 0.5) * volatility
    const totalChange = trendChange + randomChange

    price = Math.max(10, price + totalChange)

    // Generate OHLC with realistic relationships
    const open = price
    const wickRange = volatility * 0.8
    const high = open + Math.random() * wickRange
    const low = Math.max(0.1, open - Math.random() * wickRange)

    // Close should trend in the direction of the move
    const closeDirection = (Math.random() - 0.5) * volatility * 0.7
    const close = Math.max(low, Math.min(high, open + closeDirection))

    data.push({
      time: timestampSec as any,
      open,
      high: Math.max(open, close, high),
      low: Math.min(open, close, low),
      close
    })

    price = close

    // Occasionally change trend direction
    if (Math.random() < 0.05) {
      trend = (Math.random() - 0.5) * 0.02
    }
  }

  return data.sort((a, b) => (a.time as number) - (b.time as number))
}

// Simple Moving Average calculation
const calculateSMA = (data: CandlestickData[], period: number): LineData[] => {
  const result: LineData[] = []

  for (let i = period - 1; i < data.length; i++) {
    let sum = 0
    for (let j = 0; j < period; j++) {
      sum += data[i - j].close
    }
    const average = sum / period

    result.push({
      time: data[i].time,
      value: average
    })
  }

  return result
}

// Relative Strength Index (RSI) calculation
const calculateRSI = (data: CandlestickData[], period: number = 14): LineData[] => {
  if (data.length < period + 1) return []

  const closes = data.map(d => d.close)
  const gains: number[] = []
  const losses: number[] = []

  for (let i = 1; i < closes.length; i++) {
    const change = closes[i] - closes[i - 1]
    gains.push(change > 0 ? change : 0)
    losses.push(change < 0 ? -change : 0)
  }

  const rsi: LineData[] = []
  let avgGain = gains.slice(0, period).reduce((a, b) => a + b, 0) / period
  let avgLoss = losses.slice(0, period).reduce((a, b) => a + b, 0) / period

  // First RSI value
  const rs0 = avgLoss === 0 ? 0 : avgGain / avgLoss
  rsi.push({ time: data[period].time, value: 100 - 100 / (1 + rs0) })

  for (let i = period + 1; i < data.length; i++) {
    const gain = gains[i - 1]
    const loss = losses[i - 1]
    avgGain = (avgGain * (period - 1) + gain) / period
    avgLoss = (avgLoss * (period - 1) + loss) / period
    const rs = avgLoss === 0 ? 0 : avgGain / avgLoss
    const value = 100 - 100 / (1 + rs)
    rsi.push({ time: data[i].time, value })
  }

  return rsi
}

// MACD line calculation (12,26 EMA difference)
const calculateMACDLine = (data: CandlestickData[], fast: number = 12, slow: number = 26): LineData[] => {
  if (data.length < slow) return []
  const closes = data.map(d => d.close)

  const ema = (values: number[], period: number) => {
    const k = 2 / (period + 1)
    const out: number[] = []
    let e = values[0]
    out.push(e)
    for (let i = 1; i < values.length; i++) {
      e = values[i] * k + e * (1 - k)
      out.push(e)
    }
    return out
  }

  const emaFast = ema(closes, fast)
  const emaSlow = ema(closes, slow)

  const macd: LineData[] = []
  for (let i = 0; i < data.length; i++) {
    macd.push({ time: data[i].time, value: emaFast[i] - emaSlow[i] })
  }
  // Trim leading unstable part until slow period
  return macd.slice(slow - 1)
}

// Exponential Moving Average calculation
const calculateEMA = (data: CandlestickData[], period: number): LineData[] => {
  const result: LineData[] = []
  const multiplier = 2 / (period + 1)

  // Start with SMA for first value
  let ema = data.slice(0, period).reduce((sum, candle) => sum + candle.close, 0) / period
  result.push({
    time: data[period - 1].time,
    value: ema
  })

  // Calculate EMA for remaining values
  for (let i = period; i < data.length; i++) {
    ema = (data[i].close * multiplier) + (ema * (1 - multiplier))
    result.push({
      time: data[i].time,
      value: ema
    })
  }

  return result
}

// Bollinger Bands (returns 3 lines: middle, upper, lower)
const calculateBollingerBands = (data: CandlestickData[], period: number = 20, stdDev: number = 2) => {
  if (data.length < period) return { middle: [] as LineData[], upper: [] as LineData[], lower: [] as LineData[] }

  const middle: LineData[] = []
  const upper: LineData[] = []
  const lower: LineData[] = []

  for (let i = period - 1; i < data.length; i++) {
    const slice = data.slice(i - period + 1, i + 1)
    const closes = slice.map(d => d.close)
    const mean = closes.reduce((a, b) => a + b, 0) / period
    const variance = closes.reduce((acc, v) => acc + Math.pow(v - mean, 2), 0) / period
    const sd = Math.sqrt(variance)
    const time = data[i].time
    middle.push({ time, value: mean })
    upper.push({ time, value: mean + stdDev * sd })
    lower.push({ time, value: mean - stdDev * sd })
  }

  return { middle, upper, lower }
}

const EnhancedChartNova = forwardRef<EnhancedChartNovaHandle, ChartNovaProps>(({ 
  symbol = 'AAPL',
  timeframe = '1D',
  height = 500,
  className = '',
  theme = 'dark',
  enableIndicators = true,
  enableDrawingTools = true,
  enableRealTimeData = false,
  onDataLoaded,
  onError,
  onPriceUpdate,
  data: externalData,
  mlPredictions = [],
  showPredictionOverlay = true,
  showControls = true
}, ref) => {
  const chartContainerRef = useRef<HTMLDivElement>(null)
  const chartRef = useRef<IChartApi | null>(null)
  const candlestickSeriesRef = useRef<ISeriesApi<'Candlestick'> | null>(null)
  const volumeSeriesRef = useRef<ISeriesApi<'Histogram'> | null>(null)
  const indicatorSeriesRef = useRef<Map<string, any>>(new Map())
  const predictionSeriesRef = useRef<ISeriesApi<'Line'> | null>(null)
  const overlayCanvasRef = useRef<HTMLCanvasElement | null>(null)
  const bbFillRef = useRef<{ upper: LineData[]; lower: LineData[] } | null>(null)
  const ichiFillRef = useRef<{ spanA: LineData[]; spanB: LineData[] } | null>(null)
  const compareSeriesRef = useRef<Map<string, ISeriesApi<'Line'>>>(new Map())

  const [indicators, setIndicators] = useState<IndicatorConfig[]>([])
  const [showIndicatorPanel, setShowIndicatorPanel] = useState(false)
  const [indicatorQuery, setIndicatorQuery] = useState('')
  const [chartData, setChartData] = useState<CandlestickData[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedTimeframe, setSelectedTimeframe] = useState(timeframe)
  const [isRealTimeConnected, setIsRealTimeConnected] = useState(false)
  const [currentPrice, setCurrentPrice] = useState<number>(0)
  const [priceChange, setPriceChange] = useState<{ change: number; changePercent: number }>({ change: 0, changePercent: 0 })
  const [lastUpdateTime, setLastUpdateTime] = useState<string>('')
  const [enableSignals, setEnableSignals] = useState<boolean>(false)
  const [showSignalsPanel, setShowSignalsPanel] = useState<boolean>(false)
  const [signalsConfig, setSignalsConfig] = useState({
    maCross: { enabled: true, fast: 20, slow: 50 },
    macdCross: { enabled: true, fast: 12, slow: 26, signal: 9 },
    rsi: { enabled: true, ob: 70, os: 30, period: 14 },
    supertrend: { enabled: true, period: 10, multiplier: 3 },
  })
  const [showVolume, setShowVolume] = useState<boolean>(true)
  const [legend, setLegend] = useState<{ time?: number; items: { label: string; value: number | string }[] }>({ items: [] })
  const [editingIndicator, setEditingIndicator] = useState<IndicatorConfig | null>(null)
  const [presetsOpen, setPresetsOpen] = useState(false)
  const [compareOpen, setCompareOpen] = useState(false)
  const [compareInput, setCompareInput] = useState('')
  const [compareSymbols, setCompareSymbols] = useState<string[]>([])
  const [dataSource, setDataSource] = useState<string>('')
  const [providerPref, setProviderPref] = useState<'auto' | 'polygon' | 'alpha' | 'mock'>(() => (localStorage.getItem('ns_provider_pref') as any) || 'auto')
  const [reloadToken, setReloadToken] = useState<number>(0)

  // Persist/load indicators and signals
  useEffect(() => {
    const key = `ns_indicators_${symbol}_${selectedTimeframe}`
    const saved = localStorage.getItem(key)
    if (saved) {
      try { setIndicators(JSON.parse(saved)) } catch {}
    }
    const sc = localStorage.getItem('ns_signals_config')
    if (sc) { try { setSignalsConfig(JSON.parse(sc)) } catch {} }
  }, [symbol, selectedTimeframe])

  useEffect(() => {
    const key = `ns_indicators_${symbol}_${selectedTimeframe}`
    localStorage.setItem(key, JSON.stringify(indicators))
  }, [indicators, symbol, selectedTimeframe])

  useEffect(() => {
    localStorage.setItem('ns_signals_config', JSON.stringify(signalsConfig))
  }, [signalsConfig])

  const drawOverlayFills = useCallback(() => {
    const canvas = overlayCanvasRef.current
    if (!canvas || !chartRef.current || !candlestickSeriesRef.current) return
    const ctx = canvas.getContext('2d')!
    const rect = canvas.getBoundingClientRect()
    canvas.width = Math.floor(rect.width * (window.devicePixelRatio || 1))
    canvas.height = Math.floor(rect.height * (window.devicePixelRatio || 1))
    ctx.scale(window.devicePixelRatio || 1, window.devicePixelRatio || 1)
    ctx.clearRect(0, 0, rect.width, rect.height)

    const timeScale = (chartRef.current as any).timeScale()
    const toX = (t: any) => timeScale.timeToCoordinate(t)
    const toY = (p: number) => (candlestickSeriesRef.current as any).priceToCoordinate(p)

    const drawBand = (upper: LineData[], lower: LineData[], color: string) => {
      const upPts = upper.map(d => ({ x: toX(d.time as any), y: toY(d.value) })).filter(p => p.x != null && p.y != null) as any[]
      const loPts = lower.map(d => ({ x: toX(d.time as any), y: toY(d.value) })).filter(p => p.x != null && p.y != null) as any[]
      if (upPts.length < 2 || loPts.length < 2) return
      // align by x
      const mapLo = new Map(loPts.map(p => [Math.round(p.x), p.y]))
      const pathUp = upPts.filter(p => mapLo.has(Math.round(p.x)))
      if (pathUp.length < 2) return
      ctx.beginPath()
      ctx.moveTo(pathUp[0].x, pathUp[0].y)
      for (let i = 1; i < pathUp.length; i++) ctx.lineTo(pathUp[i].x, pathUp[i].y)
      const revLo = [...pathUp].reverse().map(p => ({ x: p.x, y: mapLo.get(Math.round(p.x)) }))
      for (const p of revLo) ctx.lineTo(p.x, p.y)
      ctx.closePath()
      ctx.fillStyle = color
      ctx.globalAlpha = 0.12
      ctx.fill()
      ctx.globalAlpha = 1
    }

    if (bbFillRef.current) {
      drawBand(bbFillRef.current.upper, bbFillRef.current.lower, '#60a5fa')
    }
    if (ichiFillRef.current) {
      // Cloud between SpanA and SpanB; use different color depending on which is on top is not trivial; single color for now
      drawBand(ichiFillRef.current.spanA, ichiFillRef.current.spanB, '#16a34a')
    }
  }, [])

  const exportPNG = useCallback(() => {
    if (!chartContainerRef.current) return
    const container = chartContainerRef.current
    const canvases = container.querySelectorAll('canvas')
    if (canvases.length === 0) return
    const base = canvases[0] as HTMLCanvasElement
    const overlay = overlayCanvasRef.current
    const width = base.width
    const height = base.height
    const out = document.createElement('canvas')
    out.width = width
    out.height = height
    const ctx = out.getContext('2d')!
    ctx.drawImage(base, 0, 0)
    if (overlay) ctx.drawImage(overlay, 0, 0, overlay.width, overlay.height, 0, 0, width, height)
    out.toBlob((blob) => {
      if (!blob) return
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${symbol}_${selectedTimeframe}.png`
      a.click()
      URL.revokeObjectURL(url)
    })
  }, [symbol, selectedTimeframe])

  useImperativeHandle(ref, () => ({
    toggleVolume: () => setShowVolume(v => !v),
    toggleSignals: () => setEnableSignals(v => !v),
    openSignalSettings: () => setShowSignalsPanel(true),
    exportPNG: () => exportPNG(),
    openIndicatorPanel: () => setShowIndicatorPanel(true),
    savePreset: () => {
      const name = prompt('Preset name')
      if (!name) return
      const presets = JSON.parse(localStorage.getItem('ns_presets') || '[]')
      const key = `ns_indicators_${symbol}_${selectedTimeframe}`
      const layout = JSON.parse(localStorage.getItem(key) || '[]')
      presets.push({ name, indicators: layout, signals: signalsConfig })
      localStorage.setItem('ns_presets', JSON.stringify(presets))
      alert('Preset saved')
    },
    openPresets: () => setPresetsOpen(true),
    openCompare: () => setCompareOpen(true),
    reload: () => setReloadToken(t => t + 1),
    setProviderPref: (p: 'auto' | 'polygon' | 'alpha' | 'mock') => setProviderPref(p)
  }))

  // Compare symbols: add/remove and render as normalized lines
  const addCompareSymbol = useCallback(async (sym: string) => {
    if (!chartRef.current || !sym) return
    const key = sym.toUpperCase()
    if (compareSeriesRef.current.has(key)) return
    const s = chartRef.current.addSeries(LineSeries, { color: '#f43f5e', lineWidth: 2, priceScaleId: 'right', title: `Compare ${key}` })
    compareSeriesRef.current.set(key, s)
    // load mock historical data aligned to current timeframe
    try {
      const mds = MarketDataService.getInstance()
      const tfDays: Record<string, number> = { '1m': 2, '5m': 5, '15m': 10, '1h': 30, '4h': 90, '1D': 180, '1W': 365 }
      const days = tfDays[selectedTimeframe] ?? 100
      const cmp = mds.generateHistoricalData(key, days) as any[]
      if (chartData.length > 0 && cmp.length > 0) {
        const base = cmp[0].close || 1
        // align to primary times by index
        const minLen = Math.min(chartData.length, cmp.length)
        const series = chartData.slice(-minLen).map((d, i) => ({ time: d.time as any, value: (cmp[cmp.length - minLen + i].close / base) * 100 }))
        s.setData(series as any)
      }
    } catch {}
  }, [chartData, selectedTimeframe])

  const removeCompareSymbol = useCallback((sym: string) => {
    const s = compareSeriesRef.current.get(sym.toUpperCase())
    if (s && chartRef.current) {
      try { chartRef.current.removeSeries(s) } catch {}
      compareSeriesRef.current.delete(sym.toUpperCase())
    }
  }, [])

  // Available indicators
  const availableIndicators = [
    { type: 'SMA' as const, name: 'Simple Moving Average', category: 'Moving Averages' },
    { type: 'EMA' as const, name: 'Exponential Moving Average', category: 'Moving Averages' },
    { type: 'WMA' as const, name: 'Weighted MA', category: 'Moving Averages' },
    { type: 'WEMA' as const, name: 'Wilder EMA', category: 'Moving Averages' },
    { type: 'VWAP' as const, name: 'VWAP', category: 'Volume' },
    { type: 'BollingerBands' as const, name: 'Bollinger Bands', category: 'Volatility' },
    { type: 'RSI' as const, name: 'Relative Strength Index', category: 'Oscillators' },
    { type: 'Stochastic' as const, name: 'Stochastic', category: 'Oscillators' },
    { type: 'StochasticRSI' as const, name: 'Stochastic RSI', category: 'Oscillators' },
    { type: 'MACD' as const, name: 'MACD', category: 'Momentum' },
    { type: 'ADX' as const, name: 'ADX', category: 'Trend' },
    { type: 'ATR' as const, name: 'ATR', category: 'Volatility' },
    { type: 'OBV' as const, name: 'On-Balance Volume', category: 'Volume' },
    { type: 'MFI' as const, name: 'Money Flow Index', category: 'Volume' },
    { type: 'Ichimoku' as const, name: 'Ichimoku Cloud', category: 'Trend' },
  ]

  // Initialize chart
  const initChart = useCallback(() => {
    if (!chartContainerRef.current) return

    // Dispose any existing chart to avoid duplicates (StrictMode mounts, resizes, route changes)
    if (chartRef.current) {
      try {
        chartRef.current.remove()
      } catch (e) {
        // ignore if already disposed
      }
      chartRef.current = null
      candlestickSeriesRef.current = null
      indicatorSeriesRef.current.clear()
      predictionSeriesRef.current = null
    }

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: theme === 'dark' ? '#111827' : '#ffffff' },
        textColor: theme === 'dark' ? '#E5E7EB' : '#374151',
        fontSize: 12,
        fontFamily: 'Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif',
      },
      grid: {
        vertLines: {
          color: theme === 'dark' ? '#1F2937' : '#e5e7eb',
          style: 1,
        },
        horzLines: {
          color: theme === 'dark' ? '#1F2937' : '#e5e7eb',
          style: 1,
        },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: {
          color: '#6B7280',
          width: 1,
          style: 3,
          labelBackgroundColor: '#374151',
        },
        horzLine: {
          color: '#6B7280',
          width: 1,
          style: 3,
          labelBackgroundColor: '#374151',
        },
      },
      leftPriceScale: {
        visible: false,
        borderColor: theme === 'dark' ? '#374151' : '#e5e7eb',
        scaleMargins: { top: 0.58, bottom: 0.02 }
      },
      rightPriceScale: {
        borderColor: theme === 'dark' ? '#374151' : '#e5e7eb',
        textColor: theme === 'dark' ? '#E5E7EB' : '#374151',
        scaleMargins: { top: 0.02, bottom: 0.42 },
        entireTextOnly: true,
      },
      timeScale: {
        borderColor: theme === 'dark' ? '#374151' : '#e5e7eb',
        timeVisible: true,
        secondsVisible: false,
        rightOffset: 20,
        barSpacing: 14,
        minBarSpacing: 8,
        fixLeftEdge: false,
        fixRightEdge: false,
        tickMarkFormatter: (time: any) => {
          const t = (typeof time === 'number' ? time : (time?.time ?? time)) as number
          const d = new Date(t * 1000)
          const isIntraday = ['1m','5m','15m','1h','4h'].includes(selectedTimeframe)
          if (isIntraday) {
            return d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })
          }
          return d.toLocaleDateString(undefined, { month: 'short', day: '2-digit' })
        },
      },
      width: chartContainerRef.current.clientWidth,
      height: typeof height === 'number' ? height : 500,
      handleScroll: {
        mouseWheel: true,
        pressedMouseMove: true,
        horzTouchDrag: true,
        vertTouchDrag: true,
      },
      handleScale: {
        axisPressedMouseMove: {
          time: true,
          price: true,
        },
        axisDoubleClickReset: {
          time: true,
          price: true,
        },
        mouseWheel: true,
        pinch: true,
      },
    })

    console.log('🚀 Creating candlestick series...')
    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#10B981',
      downColor: '#EF4444',
      borderDownColor: '#DC2626',
      borderUpColor: '#059669',
      wickDownColor: '#DC2626',
      wickUpColor: '#059669',
      borderVisible: true,
      priceLineVisible: true,
      lastValueVisible: true,
      priceLineColor: '#6B7280',
      priceLineWidth: 1,
      priceFormat: { type: 'price', precision: 2, minMove: 0.01 },
    })
    // Volume series bottom pane
    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: 'volume' },
      priceScaleId: 'volume',
      color: '#6B7280',
    })
    chart.priceScale('volume').applyOptions({
      scaleMargins: { top: 0.88, bottom: 0.02 },
      visible: false,
      borderColor: theme === 'dark' ? '#374151' : '#e5e7eb'
    })

    console.log('✅ Candlestick series created successfully:', !!candlestickSeries)

    chartRef.current = chart
    candlestickSeriesRef.current = candlestickSeries
    volumeSeriesRef.current = volumeSeries
    console.log('📊 Chart refs set - Chart:', !!chartRef.current, 'Candlestick:', !!candlestickSeriesRef.current)

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current && chart) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
        })
      }
    }

    window.addEventListener('resize', handleResize)
    const unsubTime = (chart as any).timeScale()?.subscribeVisibleTimeRangeChange?.(drawOverlayFills)
    const unsubCross = (chart as any).subscribeCrosshairMove?.((param: any) => {
      if (!param?.time) { setLegend({ items: [] }); return }
      const items: { label: string; value: number | string }[] = []
      // Price
      if (candlestickSeriesRef.current) {
        const price = param.seriesPrices?.get?.(candlestickSeriesRef.current)
        if (price) items.push({ label: symbol, value: typeof price === 'object' ? price.close ?? '' : price })
      }
      // A few indicator values
      let count = 0
      indicatorSeriesRef.current.forEach((seriesOrArray, id) => {
        if (count >= 4) return
        const pick = Array.isArray(seriesOrArray) ? seriesOrArray[0] : seriesOrArray
        try {
          const v = param.seriesPrices?.get?.(pick)
          if (v != null) {
            items.push({ label: String(id).split(':')[0], value: typeof v === 'number' ? Number(v.toFixed(2)) : v })
            count++
          }
        } catch {}
      })
      setLegend({ time: (param.time as any) as number, items })
    })
    return () => {
      window.removeEventListener('resize', handleResize)
      try { (chart as any).timeScale()?.unsubscribeVisibleTimeRangeChange?.(drawOverlayFills) } catch {}
      try { (chart as any).unsubscribeCrosshairMove?.(unsubCross) } catch {}
    }
  }, [theme, height, drawOverlayFills, symbol])

  // Initialize chart on mount
  useEffect(() => {
    if (!chartContainerRef.current) return
    const cleanup = initChart()
    return cleanup
  }, [initChart])

  // Apply timeframe-specific spacing dynamically
  useEffect(() => {
    if (!chartRef.current) return
    const spacingByTf: Record<string, { rightOffset: number; barSpacing: number }> = {
      '1m': { rightOffset: 40, barSpacing: 14 },
      '5m': { rightOffset: 36, barSpacing: 13 },
      '15m': { rightOffset: 32, barSpacing: 12 },
      '1h': { rightOffset: 28, barSpacing: 12 },
      '4h': { rightOffset: 22, barSpacing: 12 },
      '1D': { rightOffset: 16, barSpacing: 12 },
      '1W': { rightOffset: 14, barSpacing: 14 },
    }
    const opts = spacingByTf[selectedTimeframe] || spacingByTf['1D']
    chartRef.current.applyOptions({ timeScale: { rightOffset: opts.rightOffset, barSpacing: opts.barSpacing } })
  }, [selectedTimeframe])

  // Load chart data with improved timeframe handling
  useEffect(() => {
    let isMounted = true

    const loadData = async () => {
      if (!isMounted) return

      setLoading(true)

      try {
        // Add slight delay for smooth transitions
        await new Promise(resolve => setTimeout(resolve, 50))

        if (!isMounted) return

        // Use external data if provided; otherwise try backend candles; fallback to generator
        let data: any = externalData
        if (!data) {
          const serverCandles = await fetchCandles(
            symbol,
            selectedTimeframe.toLowerCase() === '1d' ? '1d' : selectedTimeframe,
            { provider: providerPref, nocache: reloadToken > 0 }
          )
          if (serverCandles && serverCandles.candles && serverCandles.candles.length) {
            setDataSource(serverCandles.source || '')
            data = serverCandles.candles.map(c => ({ time: c.time as any, open: c.open, high: c.high, low: c.low, close: c.close, volume: c.volume }))
          } else {
            setDataSource('')
            try {
              const mds = MarketDataService.getInstance()
              const tfDays: Record<string, number> = { '1m': 2, '5m': 5, '15m': 10, '1h': 30, '4h': 90, '1D': 180, '1W': 365 }
              const days = tfDays[selectedTimeframe] ?? 100
              data = mds.generateHistoricalData(symbol, days)
            } catch {
              data = generateMockData(symbol, selectedTimeframe)
            }
          }
        }
        localStorage.setItem('ns_provider_pref', providerPref)

        console.log('🔥 WEBAPP CHART - Loading chart data:', { symbol, timeframe: selectedTimeframe, dataLength: data.length })

        if (isMounted) {
          setChartData(data)
          onDataLoaded?.(data)
        }

        if (isMounted) {
          setLoading(false)
        }
      } catch (error) {
        if (isMounted) {
          console.error('Error loading chart data:', error)
          onError?.(error)
          setLoading(false)
        }
      }
    }

    loadData()

    return () => {
      isMounted = false
    }
  }, [symbol, selectedTimeframe, externalData, onDataLoaded, onError, providerPref, reloadToken])

  // Update chart series when data changes
  useEffect(() => {
    if (chartData.length === 0 || !candlestickSeriesRef.current || loading) return

    try {
      console.log('🔥 Setting candlestick data:', chartData.length, 'candles')
      console.log('📊 Sample candle data:', chartData.slice(0, 3))
      console.log('📈 Candlestick series ref exists:', !!candlestickSeriesRef.current)
      candlestickSeriesRef.current.setData(chartData)
      // Generate realistic synthetic volume if none present
      if (volumeSeriesRef.current) {
        const volumeData = (chartData as any[]).map(c => {
          const priceRange = Math.abs(c.high - c.low)
          const bodySize = Math.abs(c.close - c.open)
          const volatility = priceRange / c.close

          // More realistic volume calculation based on price action
          const baseVolume = Math.random() * 100000 + 50000
          const volatilityMultiplier = 1 + (volatility * 3)
          const bodySizeMultiplier = 1 + (bodySize / c.close * 2)

          const volume = c.volume != null ? c.volume :
            Math.floor(baseVolume * volatilityMultiplier * bodySizeMultiplier)

          return {
            time: c.time as any,
            value: volume,
            color: c.close >= c.open ? '#10B981' : '#EF4444'
          }
        })
        if (showVolume) volumeSeriesRef.current.setData(volumeData)
        else volumeSeriesRef.current.setData([] as any)
      }
      console.log('✅ Candlestick data set successfully')
    } catch (error) {
      console.error('❌ Chart data update error:', error)
    }
  }, [chartData, loading, showVolume])

  // Strategy signals: MA cross, MACD cross, RSI OB/OS, Supertrend flips
  useEffect(() => {
    if (!enableSignals || chartData.length === 0 || !candlestickSeriesRef.current) return

    const markers: any[] = []
    try {
      // MA cross (20/50)
      const maFast = calculateSMA(chartData, 20)
      const maSlow = calculateSMA(chartData, 50)
      const slowMap = new Map(maSlow.map(d => [d.time as number, d.value]))
      for (let i = 1; i < maFast.length; i++) {
        const t = maFast[i].time as number
        const prevT = maFast[i - 1].time as number
        const f = maFast[i].value
        const pF = maFast[i - 1].value
        const s = slowMap.get(t)
        const pS = slowMap.get(prevT)
        if (s !== undefined && pS !== undefined) {
          if (pF <= pS && f > s) {
            markers.push({ time: t as any, position: 'belowBar', color: '#22c55e', shape: 'arrowUp', text: 'MA Cross' })
          } else if (pF >= pS && f < s) {
            markers.push({ time: t as any, position: 'aboveBar', color: '#ef4444', shape: 'arrowDown', text: 'MA Cross' })
          }
        }
      }

      // MACD cross
      const closes = chartData.map(c => c.close)
      const macdVals = MACDLib.calculate({ fastPeriod: 12, slowPeriod: 26, signalPeriod: 9, values: closes, SimpleMAOscillator: false, SimpleMASignal: false })
      const macdOffset = chartData.length - macdVals.length
      for (let i = 1; i < macdVals.length; i++) {
        const prev = macdVals[i - 1]
        const curr = macdVals[i]
        const t = chartData[macdOffset + i].time
        if (prev.MACD !== undefined && prev.signal !== undefined && curr.MACD !== undefined && curr.signal !== undefined) {
          if (prev.MACD <= prev.signal && curr.MACD > curr.signal) {
            markers.push({ time: t as any, position: 'belowBar', color: '#a855f7', shape: 'arrowUp', text: 'MACD ↑' })
          } else if (prev.MACD >= prev.signal && curr.MACD < curr.signal) {
            markers.push({ time: t as any, position: 'aboveBar', color: '#a855f7', shape: 'arrowDown', text: 'MACD ↓' })
          }
        }
      }

      // RSI OB/OS
      const rsiVals = RSILib.calculate({ period: 14, values: closes })
      const rsiOffset = chartData.length - rsiVals.length
      for (let i = 1; i < rsiVals.length; i++) {
        const prev = rsiVals[i - 1]
        const curr = rsiVals[i]
        const t = chartData[rsiOffset + i].time
        if (prev < 70 && curr >= 70) markers.push({ time: t as any, position: 'aboveBar', color: '#f59e0b', shape: 'circle', text: 'RSI OB' })
        if (prev > 30 && curr <= 30) markers.push({ time: t as any, position: 'belowBar', color: '#22c55e', shape: 'circle', text: 'RSI OS' })
      }

      // Supertrend flips
      // Reuse engine to compute supertrend lines; detect flip points by existence change between up/down arrays
      const st = IndicatorEngine.build(chartData, { type: 'Supertrend', id: 'st', options: { period: 10, multiplier: 3 } })
      const up = (st.find(s => s.id.endsWith(':up'))?.data || []) as LineData[]
      const down = (st.find(s => s.id.endsWith(':down'))?.data || []) as LineData[]
      const upSet = new Set(up.map(d => d.time as number))
      const downSet = new Set(down.map(d => d.time as number))
      for (let i = 1; i < chartData.length; i++) {
        const t = chartData[i].time as number
        const prevT = chartData[i - 1].time as number
        const wasUp = upSet.has(prevT)
        const wasDown = downSet.has(prevT)
        const isUp = upSet.has(t)
        const isDown = downSet.has(t)
        if (wasUp && isDown) markers.push({ time: t as any, position: 'aboveBar', color: '#ef4444', shape: 'arrowDown', text: 'ST ↓' })
        if (wasDown && isUp) markers.push({ time: t as any, position: 'belowBar', color: '#22c55e', shape: 'arrowUp', text: 'ST ↑' })
      }

      ;(candlestickSeriesRef.current as any)?.setMarkers(markers as any[])
    } catch (e) {
      console.warn('Signal markers calculation error:', e)
    }
  }, [enableSignals, chartData])

  // Update indicators when data changes
  useEffect(() => {
    if (chartData.length === 0 || !chartRef.current) return

    // Clear existing indicator series
    indicatorSeriesRef.current.forEach(seriesOrArray => {
      if (!chartRef.current) return
      const removeOne = (s: any) => {
        try {
          chartRef.current!.removeSeries(s)
        } catch (e) {
          // already removed or invalid
        }
      }
      if (Array.isArray(seriesOrArray)) {
        seriesOrArray.forEach(removeOne)
      } else if (seriesOrArray) {
        removeOne(seriesOrArray)
      }
    })
    indicatorSeriesRef.current.clear()

    // Compute oscillator panes layout (stacked)
    const oscTypes = ['RSI','Stochastic','StochasticRSI','MACD','ADX','ATR','MFI','OBV'] as const
    const activeOsc = indicators.filter(i => i.visible && (oscTypes as any).includes(i.type))
    const oscCount = activeOsc.length
    const chart = chartRef.current
    // Reserve 0.38 for oscillators (above volume), 0.10 for volume, rest for price
    const oscTotal = 0.38
    const volHeight = showVolume ? 0.10 : 0.02
    const oscTopStart = 1 - (oscTotal + volHeight)
    // Adjust price and volume margins
    chart.priceScale('right').applyOptions({ scaleMargins: { top: 0.02, bottom: (oscTotal + volHeight) } })
    chart.priceScale('volume').applyOptions({ scaleMargins: { top: 1 - volHeight, bottom: 0.02 }, visible: showVolume })

    // Create/assign oscillator panes
    const paneIdByIndicator = new Map<string,string>()
    activeOsc.forEach((ind, idx) => {
      const id = `osc-${idx}`
      paneIdByIndicator.set(ind.id, id)
      const top = oscTopStart + (idx) * (oscTotal / Math.max(1, oscCount))
      const bottom = (1 - volHeight) - (oscTotal / Math.max(1, oscCount)) * (oscCount - idx - 1)
      chart.priceScale(id).applyOptions({
        scaleMargins: { top, bottom },
        visible: false,
        borderColor: theme === 'dark' ? '#374151' : '#e5e7eb'
      })
    })

    // Add indicator series using the generic engine
    indicators.forEach(indicator => {
      if (!indicator.visible) return
      const built = IndicatorEngine.build(chartData, { type: indicator.type, id: indicator.id, options: indicator.options })
      if (!built || built.length === 0) return

      const created: any[] = []
      for (const b of built) {
        // Assign oscillator panes if applicable
        let priceScaleId = b.priceScaleId ?? 'right'
        if ((oscTypes as any).includes(indicator.type)) {
          const paneId = paneIdByIndicator.get(indicator.id)
          if (paneId) priceScaleId = paneId as any
        }

        if (b.kind === 'line') {
          const s = chartRef.current!.addSeries(LineSeries, {
            color: b.color,
            lineWidth: 2,
            title: b.title,
            priceScaleId
          })
          s.setData(b.data as LineData[])
          created.push(s)
        } else {
          const hs = chartRef.current!.addSeries(HistogramSeries, {
            priceScaleId
          })
          hs.setData(b.data as any)
          created.push(hs)
        }
      }
      indicatorSeriesRef.current.set(indicator.id, created.length === 1 ? created[0] : created)

      // Capture fills for overlays
      if (indicator.type === 'BollingerBands') {
        const { upper, lower } = calculateBollingerBands(chartData, indicator.options.period || 20, indicator.options.stdDev || 2)
        bbFillRef.current = { upper, lower }
        // Redraw overlay to include Bollinger Bands fill
        setTimeout(() => drawOverlayFills(), 100)
      }
      if (indicator.type === 'Ichimoku') {
        const spanA = (built.find(b => b.id.endsWith(':spanA'))?.data || []) as LineData[]
        const spanB = (built.find(b => b.id.endsWith(':spanB'))?.data || []) as LineData[]
        ichiFillRef.current = { spanA, spanB }
        // Redraw overlay to include Ichimoku cloud fill
        setTimeout(() => drawOverlayFills(), 100)
      }
    })

    // Redraw overlay fills
    drawOverlayFills()
  }, [chartData, indicators])

  // Update ML prediction overlay
  useEffect(() => {
    if (!showPredictionOverlay || mlPredictions.length === 0 || !chartRef.current) return

    // Remove existing prediction series
    if (predictionSeriesRef.current && chartRef.current) {
      try {
        chartRef.current.removeSeries(predictionSeriesRef.current)
      } catch (e) {
        console.log('Prediction series already removed or invalid')
      }
      predictionSeriesRef.current = null
    }

    // Add new prediction series
    const predictionSeries = chartRef.current.addSeries(LineSeries, {
      color: '#ff6b35',
      lineWidth: 3,
      lineStyle: 1, // Dashed line
      title: 'ML Prediction',
      priceLineVisible: true,
      lastValueVisible: true,
      crosshairMarkerVisible: true,
      crosshairMarkerRadius: 6,
      crosshairMarkerBorderColor: '#ff6b35',
      crosshairMarkerBackgroundColor: '#ff6b35',
      priceScaleId: 'left'
    })

    // Adjust prediction times based on current timeframe
    const config = TIMEFRAMES[selectedTimeframe as keyof typeof TIMEFRAMES]
    const now = Math.floor(Date.now() / 1000)

    // Generate timeframe-appropriate prediction points
    const predictionData: LineData[] = mlPredictions.map((pred, index) => {
      // Distribute predictions across the visible timeframe
      const timeOffset = (index + 1) * config.interval * 3 // 3 intervals apart
      return {
        time: (now - timeOffset) as any,
        value: pred.predictedPrice,
      }
    }).reverse() // Reverse to show oldest first

    predictionSeries.setData(predictionData)
    predictionSeriesRef.current = predictionSeries

    // TODO: Add markers using a different approach compatible with v5.x
    // For now, the prediction line overlay will show without markers
  }, [mlPredictions, showPredictionOverlay, selectedTimeframe])

  // Note: Chart is initialized once in the earlier effect with test data injection

  // Real-time market data integration
  useEffect(() => {
    if (!enableRealTimeData || loading) return

    const marketDataService = MarketDataService.getInstance()

    const unsubscribe = marketDataService.subscribe(symbol, (marketData) => {
      setCurrentPrice(marketData.price)
      setIsRealTimeConnected(true)

      // Calculate price change
      const change = marketData.change
      const changePercent = marketData.changePercent
      setPriceChange({ change, changePercent })

      // Update timestamp
      setLastUpdateTime(new Date().toLocaleTimeString())

      // Notify parent component if callback provided
      if (onPriceUpdate) {
        onPriceUpdate(marketData.price, change)
      }

      // Update chart data for real-time candle updates (for shorter timeframes only)
      if (['1m', '5m', '15m'].includes(selectedTimeframe) && candlestickSeriesRef.current) {
        setChartData(prev => {
          if (prev.length === 0) return prev

          const lastCandle = prev[prev.length - 1]
          const now = Math.floor(Date.now() / 1000)
          const config = TIMEFRAMES[selectedTimeframe as keyof typeof TIMEFRAMES]

          // Check if we need to create a new candle or update the current one
          const timeDiff = now - (lastCandle.time as number)

          let updated = [...prev]

          if (timeDiff >= config.interval) {
            // Create new candle
            const newCandle: CandlestickData = {
              time: Math.floor(now / config.interval) * config.interval as any,
              open: marketData.price,
              high: marketData.price,
              low: marketData.price,
              close: marketData.price
            }

            updated = [...prev, newCandle].slice(-200) // Keep only last 200 candles
          } else {
            // Update current candle
            const last = updated[updated.length - 1]
            if (last) {
              updated[updated.length - 1] = {
                ...last,
                high: Math.max(last.high, marketData.price),
                low: Math.min(last.low, marketData.price),
                close: marketData.price
              }
            }
          }

          // Update the chart series directly
          if (candlestickSeriesRef.current) {
            try {
              candlestickSeriesRef.current.setData(updated)
            } catch (error) {
              console.log('Chart update error:', error)
            }
          }

          return updated
        })
      }
    })

    // Set connection status
    setIsRealTimeConnected(true)

    return () => {
      unsubscribe()
      setIsRealTimeConnected(false)
    }
  }, [enableRealTimeData, symbol, selectedTimeframe, loading, onPriceUpdate])

  const addIndicator = (type: IndicatorConfig['type']) => {
    const defaults: any = (() => {
      switch (type) {
        case 'SMA':
        case 'EMA':
        case 'WMA':
        case 'WEMA':
          return { period: 20 }
        case 'RSI':
          return { period: 14 }
        case 'MACD':
          return { fastPeriod: 12, slowPeriod: 26, signalPeriod: 9 }
        case 'BollingerBands':
          return { period: 20, stdDev: 2 }
        case 'Stochastic':
          return { kPeriod: 14, dPeriod: 3 }
        case 'StochasticRSI':
          return { rsiPeriod: 14, kPeriod: 3, dPeriod: 3 }
        case 'ADX':
        case 'ATR':
        case 'MFI':
          return { period: 14 }
        case 'OBV':
        case 'VWAP':
          return {}
        case 'Ichimoku':
          return { conversionPeriod: 9, basePeriod: 26, spanBPeriod: 52 }
        case 'KeltnerChannels':
          return { period: 20, multiplier: 2 }
        case 'Supertrend':
          return { period: 10, multiplier: 3 }
        default:
          return {}
      }
    })()

    const newIndicator: IndicatorConfig = {
      id: `${type}_${Date.now()}`,
      type,
      options: defaults,
      visible: true
    }

    setIndicators(prev => [...prev, newIndicator])
    setShowIndicatorPanel(false)
  }

  const removeIndicator = (id: string) => {
    setIndicators(prev => prev.filter(ind => ind.id !== id))
  }

  const toggleIndicator = (id: string) => {
    setIndicators(prev =>
      prev.map(ind =>
        ind.id === id ? { ...ind, visible: !ind.visible } : ind
      )
    )
  }

  return (
    <div className={`relative bg-gray-900 rounded-lg overflow-hidden ${className}`}>
      {/* Controls Row - positioned at top */}
      {showControls && (
        <div className="bg-gray-800 border-b border-gray-700 px-4 py-2">
          <div className="flex items-center justify-end space-x-2">
            <button
              onClick={() => setShowVolume(v => !v)}
              className={`px-3 py-1 text-sm ${showVolume ? 'bg-sky-600 hover:bg-sky-700' : 'bg-gray-700 hover:bg-gray-600'} text-white rounded transition-colors`}
              title="Toggle volume pane"
            >
              Volume
            </button>
            <button
              onClick={() => setEnableSignals(s => !s)}
              className={`px-3 py-1 text-sm ${enableSignals ? 'bg-green-600 hover:bg-green-700' : 'bg-gray-700 hover:bg-gray-600'} text-white rounded transition-colors`}
              title="Toggle strategy signals"
            >
              Signals
            </button>
            <button
              onClick={() => setShowSignalsPanel(true)}
              className="px-3 py-1 text-sm bg-purple-600 hover:bg-purple-700 text-white rounded transition-colors"
            >
              Signal Settings
            </button>
            <button
              onClick={() => setCompareOpen(true)}
              className="px-3 py-1 text-sm bg-amber-600 hover:bg-amber-700 text-white rounded transition-colors"
              title="Compare symbols"
            >
              Compare
            </button>
            <button
              onClick={exportPNG}
              className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 text-white rounded"
              title="Export chart as PNG"
            >
              Export PNG
            </button>
            <button
              onClick={() => {
                const name = prompt('Preset name')
                if (!name) return
                const presets = JSON.parse(localStorage.getItem('ns_presets') || '[]')
                const key = `ns_indicators_${symbol}_${selectedTimeframe}`
                const layout = JSON.parse(localStorage.getItem(key) || '[]')
                presets.push({ name, indicators: layout, signals: signalsConfig })
                localStorage.setItem('ns_presets', JSON.stringify(presets))
                alert('Preset saved')
              }}
              className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 text-white rounded"
              title="Save current indicators as preset"
            >
              Save Preset
            </button>
            <button
              onClick={() => setPresetsOpen(true)}
              className="px-3 py-1 text-sm bg-gray-700 hover:bg-gray-600 text-white rounded"
            >
              Load Preset
            </button>
          </div>
        </div>
      )}

      {/* Chart Header */}
      <div className="flex items-center justify-between p-4 bg-gray-800 border-b border-gray-700">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-3">
            <Activity className="w-5 h-5 text-blue-400" />
            <div>
              <h3 className="text-lg font-semibold text-white">{symbol}</h3>
              <span className="text-sm text-gray-400">{selectedTimeframe}</span>
            </div>
            {enableRealTimeData && (
              <div className="flex items-center space-x-2 px-2 py-1 bg-gray-700 rounded">
                {isRealTimeConnected ? (
                  <Wifi className="w-3 h-3 text-green-400" />
                ) : (
                  <WifiOff className="w-3 h-3 text-red-400" />
                )}
                <span className={`text-xs font-medium ${isRealTimeConnected ? 'text-green-400' : 'text-red-400'}`}>
                  {isRealTimeConnected ? 'LIVE' : 'OFFLINE'}
                </span>
              </div>
            )}
          </div>

          {currentPrice > 0 && enableRealTimeData && (
            <div className="text-right">
              <div className="text-2xl font-bold text-white">
                ${currentPrice.toFixed(2)}
              </div>
              <div className={`text-sm flex items-center justify-end ${
                priceChange.change >= 0 ? 'text-green-400' : 'text-red-400'
              }`}>
                <TrendingUp className={`w-3 h-3 mr-1 ${priceChange.change < 0 ? 'rotate-180' : ''}`} />
                {priceChange.change >= 0 ? '+' : ''}{priceChange.change.toFixed(2)}
                ({priceChange.change >= 0 ? '+' : ''}{priceChange.changePercent.toFixed(2)}%)
              </div>
              {lastUpdateTime && (
                <div className="text-xs text-gray-500">
                  Updated: {lastUpdateTime}
                </div>
              )}
            </div>
          )}

          {loading && (
            <div className="flex items-center space-x-2 text-sm text-yellow-400">
              <div className="w-4 h-4 border-2 border-yellow-400 border-t-transparent rounded-full animate-spin"></div>
              <span>Loading...</span>
            </div>
          )}
        </div>

        {/* Timeframe + Indicators Row */}
        <div className="flex items-center space-x-3">
          {/* Timeframe Selector */}
          <div className="flex items-center space-x-1 bg-gray-700 rounded-lg p-1">
            {Object.keys(TIMEFRAMES).map((tf) => (
              <button
                key={tf}
                onClick={() => setSelectedTimeframe(tf)}
                className={`px-3 py-1 text-xs font-medium rounded-md transition-colors ${
                  selectedTimeframe === tf
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-gray-300 hover:text-white hover:bg-gray-600'
                }`}
              >
                {TIMEFRAMES[tf as keyof typeof TIMEFRAMES].label}
              </button>
            ))}
          </div>

          {enableIndicators && (
            <button
              onClick={() => setShowIndicatorPanel(!showIndicatorPanel)}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center space-x-2"
            >
              <BarChart3 className="w-4 h-4" />
              <span>Indicators</span>
            </button>
          )}

          {dataSource && (
            <span className="px-3 py-1 text-xs rounded-lg bg-gray-700 text-gray-300">
              Data: {dataSource === 'alpha_vantage' ? 'Alpha Vantage' : dataSource === 'polygon' ? 'Polygon' : dataSource}
            </span>
          )}
        </div>
      </div>

      {/* Active Indicators */}
      {indicators.length > 0 && (
        <div className="px-4 py-2 bg-gray-800 border-b border-gray-700">
          <div className="flex flex-wrap gap-2">
            {indicators.map(indicator => (
              <div
                key={indicator.id}
                className="flex items-center space-x-2 px-3 py-1 bg-gray-700 rounded-full text-sm"
              >
                <span
                  className={`w-3 h-3 rounded-full ${
                    indicator.type === 'SMA' ? 'bg-blue-400' :
                    indicator.type === 'EMA' ? 'bg-yellow-400' : 'bg-green-400'
                  }`}
                ></span>
                <span className="text-white">
                  {(() => {
                    const o = indicator.options || {}
                    switch (indicator.type) {
                      case 'MACD': return `MACD(${o.fastPeriod ?? 12},${o.slowPeriod ?? 26},${o.signalPeriod ?? 9})`
                      case 'BollingerBands': return `BB(${o.period ?? 20},${o.stdDev ?? 2})`
                      case 'KeltnerChannels': return `KC(${o.period ?? 20},${o.multiplier ?? 2})`
                      case 'Supertrend': return `Supertrend(${o.period ?? 10},${o.multiplier ?? 3})`
                      case 'Stochastic': return `Stoch(${o.kPeriod ?? 14},${o.dPeriod ?? 3})`
                      case 'StochasticRSI': return `StochRSI(${o.rsiPeriod ?? 14},${o.kPeriod ?? 3},${o.dPeriod ?? 3})`
                      case 'Ichimoku': return `Ichimoku(9,26,52)`
                      case 'VWAP': return 'VWAP'
                      default: return `${indicator.type}(${o.period ?? 20})`
                    }
                  })()}
                </span>
                <button
                  onClick={() => toggleIndicator(indicator.id)}
                  className={`w-4 h-4 rounded ${
                    indicator.visible ? 'bg-green-500' : 'bg-gray-500'
                  } transition-colors`}
                  title="Toggle visibility"
                ></button>
                <button
                  onClick={() => setEditingIndicator(indicator)}
                  className="w-4 h-4 text-blue-400 hover:text-blue-300 transition-colors"
                  title="Edit parameters"
                >
                  <Settings className="w-3 h-3" />
                </button>
                <button
                  onClick={() => removeIndicator(indicator.id)}
                  className="w-4 h-4 text-red-400 hover:text-red-300 transition-colors"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Indicator Modal */}
      {showIndicatorPanel && (
        <div className="fixed inset-0 z-50">
          <div className="absolute inset-0 bg-black/50" onClick={() => setShowIndicatorPanel(false)}></div>
          <div className="absolute top-16 left-1/2 -translate-x-1/2 w-[900px] max-w-[95vw] bg-gray-900 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
            <div className="p-4 border-b border-gray-700 flex items-center justify-between">
              <h4 className="text-white font-semibold">Add Technical Indicators</h4>
              <button className="text-gray-400 hover:text-white" onClick={() => setShowIndicatorPanel(false)}><X className="w-5 h-5"/></button>
            </div>
            <div className="p-4 border-b border-gray-700 flex items-center gap-3">
              <input
                value={indicatorQuery}
                onChange={(e) => setIndicatorQuery(e.target.value)}
                placeholder="Search indicators (e.g., RSI, MACD, Supertrend)"
                className="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-600"
              />
            </div>
            <div className="p-4 max-h-[60vh] overflow-y-auto">
              {['Moving Averages','Momentum','Oscillators','Trend','Volatility','Volume'].map(cat => (
                <div key={cat} className="mb-4">
                  <div className="text-gray-300 text-sm font-semibold mb-2">{cat}</div>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                    {availableIndicators
                      .filter(i => i.category === cat)
                      .filter(i => i.name.toLowerCase().includes(indicatorQuery.toLowerCase()))
                      .map(i => (
                        <button
                          key={i.type}
                          onClick={() => addIndicator(i.type)}
                          className="text-left px-3 py-2 rounded-md bg-gray-800 hover:bg-gray-700 border border-gray-700 text-white flex items-center justify-between"
                        >
                          <span>{i.name}</span>
                          <Plus className="w-4 h-4"/>
                        </button>
                      ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Edit Indicator Modal */}
      {editingIndicator && (
        <div className="fixed inset-0 z-50">
          <div className="absolute inset-0 bg-black/50" onClick={() => setEditingIndicator(null)}></div>
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[520px] max-w-[95vw] bg-gray-900 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
            <div className="p-4 border-b border-gray-700 flex items-center justify-between">
              <h4 className="text-white font-semibold">Edit {editingIndicator.type}</h4>
              <button className="text-gray-400 hover:text-white" onClick={() => setEditingIndicator(null)}><X className="w-5 h-5"/></button>
            </div>
            <div className="p-4 space-y-3 text-sm text-gray-200">
              {(() => {
                const ind = editingIndicator
                const o = { ...ind.options }
                const setOpt = (k: string, v: any) => setEditingIndicator({ ...ind, options: { ...o, [k]: v } })
                switch (ind.type) {
                  case 'SMA':
                  case 'EMA':
                  case 'WMA':
                  case 'WEMA':
                  case 'RSI':
                  case 'ADX':
                  case 'ATR':
                  case 'MFI':
                    return (
                      <label className="block">Period
                        <input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.period ?? 14} onChange={e => setOpt('period', Number(e.target.value))} />
                      </label>
                    )
                  case 'MACD':
                    return (
                      <div className="grid grid-cols-3 gap-2">
                        <label>Fast<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.fastPeriod ?? 12} onChange={e => setOpt('fastPeriod', Number(e.target.value))} /></label>
                        <label>Slow<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.slowPeriod ?? 26} onChange={e => setOpt('slowPeriod', Number(e.target.value))} /></label>
                        <label>Signal<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.signalPeriod ?? 9} onChange={e => setOpt('signalPeriod', Number(e.target.value))} /></label>
                      </div>
                    )
                  case 'BollingerBands':
                    return (
                      <div className="grid grid-cols-2 gap-2">
                        <label>Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.period ?? 20} onChange={e => setOpt('period', Number(e.target.value))} /></label>
                        <label>Std Dev<input type="number" step="0.1" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.stdDev ?? 2} onChange={e => setOpt('stdDev', Number(e.target.value))} /></label>
                      </div>
                    )
                  case 'KeltnerChannels':
                    return (
                      <div className="grid grid-cols-2 gap-2">
                        <label>Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.period ?? 20} onChange={e => setOpt('period', Number(e.target.value))} /></label>
                        <label>Multiplier<input type="number" step="0.1" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.multiplier ?? 2} onChange={e => setOpt('multiplier', Number(e.target.value))} /></label>
                      </div>
                    )
                  case 'Stochastic':
                  case 'StochasticRSI':
                    return (
                      <div className="grid grid-cols-3 gap-2">
                        <label>K Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.kPeriod ?? 14} onChange={e => setOpt('kPeriod', Number(e.target.value))} /></label>
                        <label>D Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.dPeriod ?? 3} onChange={e => setOpt('dPeriod', Number(e.target.value))} /></label>
                        {ind.type === 'StochasticRSI' && (
                          <label>RSI Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.rsiPeriod ?? 14} onChange={e => setOpt('rsiPeriod', Number(e.target.value))} /></label>
                        )}
                      </div>
                    )
                  case 'Ichimoku':
                    return (
                      <div className="grid grid-cols-3 gap-2">
                        <label>Conversion<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.conversionPeriod ?? 9} onChange={e => setOpt('conversionPeriod', Number(e.target.value))} /></label>
                        <label>Base<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.basePeriod ?? 26} onChange={e => setOpt('basePeriod', Number(e.target.value))} /></label>
                        <label>Span B<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.spanBPeriod ?? 52} onChange={e => setOpt('spanBPeriod', Number(e.target.value))} /></label>
                      </div>
                    )
                  case 'Supertrend':
                    return (
                      <div className="grid grid-cols-2 gap-2">
                        <label>Period<input type="number" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.period ?? 10} onChange={e => setOpt('period', Number(e.target.value))} /></label>
                        <label>Multiplier<input type="number" step="0.1" className="w-full mt-1 bg-gray-800 border border-gray-700 rounded px-2 py-1 text-white" value={o.multiplier ?? 3} onChange={e => setOpt('multiplier', Number(e.target.value))} /></label>
                      </div>
                    )
                  default:
                    return null
                }
              })()}
            </div>
            <div className="p-4 border-t border-gray-700 flex items-center justify-end gap-2">
              <button className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-md" onClick={() => setEditingIndicator(null)}>Cancel</button>
              <button className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md" onClick={() => {
                if (!editingIndicator) return
                setIndicators(prev => prev.map(i => i.id === editingIndicator.id ? editingIndicator : i))
                setEditingIndicator(null)
              }}>Save</button>
            </div>
          </div>
        </div>
      )}

      {/* Compare Modal */}
      {compareOpen && (
        <div className="fixed inset-0 z-50">
          <div className="absolute inset-0 bg-black/50" onClick={() => setCompareOpen(false)}></div>
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[520px] max-w-[95vw] bg-gray-900 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
            <div className="p-4 border-b border-gray-700 flex items-center justify-between">
              <h4 className="text-white font-semibold">Compare Symbols</h4>
              <button className="text-gray-400 hover:text-white" onClick={() => setCompareOpen(false)}><X className="w-5 h-5"/></button>
            </div>
            <div className="p-4 space-y-3">
              <div className="flex items-center gap-2">
                <input value={compareInput} onChange={e => setCompareInput(e.target.value.toUpperCase())} placeholder="Ticker (e.g., MSFT)" className="flex-1 bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
                <button className="px-3 py-2 bg-amber-600 hover:bg-amber-700 text-white rounded" onClick={async () => {
                  const sym = compareInput.trim().toUpperCase()
                  if (!sym || compareSymbols.includes(sym)) return
                  setCompareSymbols(prev => [...prev, sym])
                  await addCompareSymbol(sym)
                  setCompareInput('')
                }}>Add</button>
              </div>
              <div className="space-y-1">
                {compareSymbols.length === 0 && (
                  <div className="text-gray-400 text-sm">No symbols added. Add tickers to overlay as normalized lines.</div>
                )}
                {compareSymbols.map(cs => (
                  <div key={cs} className="flex items-center justify-between bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white text-sm">
                    <span>{cs}</span>
                    <button className="px-2 py-1 bg-red-600 hover:bg-red-700 rounded" onClick={() => {
                      removeCompareSymbol(cs)
                      setCompareSymbols(prev => prev.filter(s => s !== cs))
                    }}>Remove</button>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Chart Container with overlay canvas */}
      <div className="relative w-full" style={{ height: typeof height === 'number' ? height : 500 }}>
        <div ref={chartContainerRef} className="absolute inset-0" />
        <canvas ref={overlayCanvasRef} className="absolute inset-0 pointer-events-none" />
        {/* Crosshair Legend */}
        {legend.items.length > 0 && (
          <div className="absolute top-3 left-3 bg-black/80 backdrop-blur-sm text-white text-xs rounded-lg px-3 py-2 border border-gray-600">
            {legend.time && (
              <div className="text-gray-300 mb-1 text-xs">{new Date((legend.time as number) * 1000).toLocaleString()}</div>
            )}
            <div className="flex items-center space-x-4">
              {legend.items.slice(0,5).map((it, idx) => (
                <span key={idx} className="flex items-center space-x-1">
                  <span className="text-gray-400">{it.label}:</span>
                  <span className="text-white font-medium">{it.value}</span>
                </span>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Chart Footer */}
      <div className="px-4 py-2 bg-gray-800 border-t border-gray-700">
        <div className="flex items-center justify-between text-sm text-gray-400">
          <div className="flex items-center space-x-4">
            <span>ChartNova v2.0</span>
            <span>•</span>
            <span>Powered by Lightweight Charts</span>
          </div>
          {enableDrawingTools && (
            <div className="flex items-center space-x-2">
              <span>Drawing tools coming soon</span>
            </div>
          )}
        </div>
      </div>

      {/* Signals Drawer */}
      {showSignalsPanel && (
        <div className="fixed inset-0 z-50">
          <div className="absolute inset-0 bg-black/50" onClick={() => setShowSignalsPanel(false)}></div>
          <div className="absolute top-0 right-0 h-full w-[360px] bg-gray-900 border-l border-gray-700 shadow-xl">
            <div className="p-4 border-b border-gray-700 flex items-center justify-between">
              <h4 className="text-white font-semibold">Strategy Signals</h4>
              <button className="text-gray-400 hover:text-white" onClick={() => setShowSignalsPanel(false)}><X className="w-5 h-5"/></button>
            </div>
            <div className="p-4 space-y-4 overflow-y-auto h-full">
              {/* MA Cross */}
              <div className="bg-gray-800 rounded-lg p-3 border border-gray-700">
                <div className="flex items-center justify-between mb-2">
                  <div className="text-white font-medium">MA Crossover</div>
                  <input type="checkbox" checked={signalsConfig.maCross.enabled} onChange={e => setSignalsConfig(c => ({...c, maCross: {...c.maCross, enabled: e.target.checked}}))} />
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <label className="text-gray-300">Fast
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.maCross.fast}
                      onChange={e => setSignalsConfig(c => ({...c, maCross: {...c.maCross, fast: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">Slow
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.maCross.slow}
                      onChange={e => setSignalsConfig(c => ({...c, maCross: {...c.maCross, slow: Number(e.target.value)}}))} />
                  </label>
                </div>
              </div>

              {/* MACD Cross */}
              <div className="bg-gray-800 rounded-lg p-3 border border-gray-700">
                <div className="flex items-center justify-between mb-2">
                  <div className="text-white font-medium">MACD Cross</div>
                  <input type="checkbox" checked={signalsConfig.macdCross.enabled} onChange={e => setSignalsConfig(c => ({...c, macdCross: {...c.macdCross, enabled: e.target.checked}}))} />
                </div>
                <div className="grid grid-cols-3 gap-2 text-sm">
                  <label className="text-gray-300">Fast
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.macdCross.fast}
                      onChange={e => setSignalsConfig(c => ({...c, macdCross: {...c.macdCross, fast: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">Slow
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.macdCross.slow}
                      onChange={e => setSignalsConfig(c => ({...c, macdCross: {...c.macdCross, slow: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">Signal
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.macdCross.signal}
                      onChange={e => setSignalsConfig(c => ({...c, macdCross: {...c.macdCross, signal: Number(e.target.value)}}))} />
                  </label>
                </div>
              </div>

              {/* RSI OB/OS */}
              <div className="bg-gray-800 rounded-lg p-3 border border-gray-700">
                <div className="flex items-center justify-between mb-2">
                  <div className="text-white font-medium">RSI Levels</div>
                  <input type="checkbox" checked={signalsConfig.rsi.enabled} onChange={e => setSignalsConfig(c => ({...c, rsi: {...c.rsi, enabled: e.target.checked}}))} />
                </div>
                <div className="grid grid-cols-3 gap-2 text-sm">
                  <label className="text-gray-300">OB
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.rsi.ob}
                      onChange={e => setSignalsConfig(c => ({...c, rsi: {...c.rsi, ob: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">OS
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.rsi.os}
                      onChange={e => setSignalsConfig(c => ({...c, rsi: {...c.rsi, os: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">Period
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.rsi.period}
                      onChange={e => setSignalsConfig(c => ({...c, rsi: {...c.rsi, period: Number(e.target.value)}}))} />
                  </label>
                </div>
              </div>

              {/* Supertrend */}
              <div className="bg-gray-800 rounded-lg p-3 border border-gray-700">
                <div className="flex items-center justify-between mb-2">
                  <div className="text-white font-medium">Supertrend</div>
                  <input type="checkbox" checked={signalsConfig.supertrend.enabled} onChange={e => setSignalsConfig(c => ({...c, supertrend: {...c.supertrend, enabled: e.target.checked}}))} />
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <label className="text-gray-300">Period
                    <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.supertrend.period}
                      onChange={e => setSignalsConfig(c => ({...c, supertrend: {...c.supertrend, period: Number(e.target.value)}}))} />
                  </label>
                  <label className="text-gray-300">Multiplier
                    <input type="number" step="0.1" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded px-2 py-1 text-white" value={signalsConfig.supertrend.multiplier}
                      onChange={e => setSignalsConfig(c => ({...c, supertrend: {...c.supertrend, multiplier: Number(e.target.value)}}))} />
                  </label>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
})

export default EnhancedChartNova

