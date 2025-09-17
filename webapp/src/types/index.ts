// Common types for the NovaSignal webapp

export interface User {
  id: string
  email: string
  name: string
  avatar?: string
  preferences: UserPreferences
  createdAt: string
  updatedAt: string
}

export interface UserPreferences {
  theme: 'light' | 'dark'
  defaultTimeframe: string
  notifications: boolean
  language: string
  timezone: string
}

export interface MarketData {
  symbol: string
  name: string
  price: number
  change: number
  changePercent: number
  volume: number
  marketCap?: number
  lastUpdated: string
}

export interface CandleData {
  time: number
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface Portfolio {
  id: string
  userId: string
  totalValue: number
  dayChange: number
  dayChangePercent: number
  totalGain: number
  totalGainPercent: number
  cash: number
  positions: Position[]
  lastUpdated: string
}

export interface Position {
  id: string
  symbol: string
  name: string
  quantity: number
  averagePrice: number
  currentPrice: number
  marketValue: number
  dayChange: number
  dayChangePercent: number
  totalGain: number
  totalGainPercent: number
  lastUpdated: string
}

export interface Trade {
  id: string
  symbol: string
  type: 'buy' | 'sell'
  quantity: number
  price: number
  total: number
  fees: number
  timestamp: string
  status: 'completed' | 'pending' | 'cancelled'
}

export interface Order {
  id: string
  symbol: string
  type: 'buy' | 'sell'
  orderType: 'market' | 'limit' | 'stop' | 'stop-limit'
  quantity: number
  price?: number
  stopPrice?: number
  status: 'pending' | 'filled' | 'cancelled' | 'rejected'
  createdAt: string
  updatedAt: string
}

export interface ChartConfiguration {
  theme: 'light' | 'dark'
  timeframe: string
  candleType: 'candlestick' | 'line' | 'area'
  indicators: string[]
  overlays: string[]
  volume: boolean
  gridLines: boolean
  crosshair: boolean
}

export interface Indicator {
  id: string
  type: string
  name: string
  config: Record<string, any>
  visible: boolean
}

export interface DrawingTool {
  id: string
  type: 'trendline' | 'rectangle' | 'circle' | 'text'
  points: Array<{ time: number; price: number }>
  style: {
    color: string
    lineWidth: number
    lineStyle: 'solid' | 'dashed' | 'dotted'
  }
}

export interface WebSocketMessage {
  type: string
  channel?: string
  payload: any
  timestamp: number
}

export interface PriceUpdate {
  symbol: string
  price: number
  change: number
  changePercent: number
  volume: number
  timestamp: number
}

export interface NewsItem {
  id: string
  title: string
  summary: string
  content?: string
  source: string
  url: string
  publishedAt: string
  sentiment: 'positive' | 'negative' | 'neutral'
  symbols: string[]
}

export interface Alert {
  id: string
  type: 'price' | 'indicator' | 'news'
  symbol?: string
  condition: string
  value: number
  isActive: boolean
  triggered: boolean
  createdAt: string
  triggeredAt?: string
}

export interface APIResponse<T> {
  success: boolean
  data: T
  message?: string
  error?: string
  timestamp: number
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  limit: number
  hasNext: boolean
  hasPrev: boolean
}

// Chart-specific types
export interface ChartPoint {
  time: number
  value: number
}

export interface ChartSeries {
  type: 'line' | 'area' | 'candlestick' | 'bar'
  data: ChartPoint[] | CandleData[]
  options: Record<string, any>
}

export interface ChartOptions {
  width: number
  height: number
  timeScale: {
    timeVisible: boolean
    secondsVisible: boolean
  }
  priceScale: {
    autoScale: boolean
    mode: number
  }
  grid: {
    vertLines: {
      color: string
      style: number
      visible: boolean
    }
    horzLines: {
      color: string
      style: number
      visible: boolean
    }
  }
  crosshair: {
    mode: number
    vertLine: {
      color: string
      width: number
      style: number
      visible: boolean
    }
    horzLine: {
      color: string
      width: number
      style: number
      visible: boolean
    }
  }
}