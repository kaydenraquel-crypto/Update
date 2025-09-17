/**
 * Trading Store - Zustand State Management
 *
 * Manages all trading-related state including engine status, positions,
 * orders, market data, and real-time updates from Nova Trader.
 */

import { create } from 'zustand'
import { subscribeWithSelector } from 'zustand/middleware'
import novaTraderApi, { NovaTraderStatus, NovaTraderHealth, NovaTraderConfig } from '../services/novaTraderApi'
import novaWebSocket, { WebSocketMessage } from '../services/novaWebSocket'

// Types for trading data
export interface Position {
  id: string
  symbol: string
  quantity: number
  side: 'long' | 'short'
  entry_price: number
  current_price: number
  unrealized_pnl: number
  unrealized_pnl_percent: number
  timestamp: string
}

export interface Order {
  id: string
  symbol: string
  side: 'buy' | 'sell'
  quantity: number
  price: number
  order_type: 'market' | 'limit' | 'stop'
  status: 'pending' | 'filled' | 'partial' | 'cancelled' | 'rejected'
  timestamp: string
}

export interface MarketData {
  symbol: string
  price: number
  bid: number
  ask: number
  volume: number
  change: number
  change_percent: number
  timestamp: string
}

export interface PerformanceMetrics {
  total_pnl: number
  total_pnl_percent: number
  daily_pnl: number
  daily_pnl_percent: number
  win_rate: number
  total_trades: number
  active_positions: number
  uptime_seconds: number
}

// WebSocket connection status
export type ConnectionStatus = 'disconnected' | 'connecting' | 'connected' | 'error'

interface TradingState {
  // Engine state
  engineStatus: NovaTraderStatus | null
  engineHealth: NovaTraderHealth | null
  engineConfig: NovaTraderConfig | null

  // Connection state
  wsConnectionStatus: ConnectionStatus
  apiConnectionStatus: 'idle' | 'loading' | 'connected' | 'error'
  lastError: string | null

  // Trading data
  positions: Position[]
  orders: Order[]
  marketData: Map<string, MarketData>
  performance: PerformanceMetrics | null

  // UI state
  isLoading: boolean
  selectedSymbol: string | null

  // Actions
  initializeConnections: () => Promise<void>
  initializeWebSocket: () => Promise<void>
  disconnectAll: () => void

  // Engine controls
  startEngine: () => Promise<void>
  stopEngine: () => Promise<void>
  refreshStatus: () => Promise<void>

  // Data subscriptions
  subscribeToMarketData: (symbols: string[]) => void
  subscribeToPositions: () => void
  subscribeToOrders: () => void

  // UI actions
  setSelectedSymbol: (symbol: string | null) => void
  clearError: () => void
}

export const useTradingStore = create<TradingState>()(
  subscribeWithSelector((set, get) => ({
    // Initial state
    engineStatus: null,
    engineHealth: null,
    engineConfig: null,
    wsConnectionStatus: 'disconnected',
    apiConnectionStatus: 'idle',
    lastError: null,
    positions: [],
    orders: [],
    marketData: new Map(),
    performance: null,
    isLoading: false,
    selectedSymbol: null,

    // Initialize connections to Nova Trader
    initializeConnections: async () => {
      const state = get()
      if (state.apiConnectionStatus === 'loading') return

      set({ apiConnectionStatus: 'loading', lastError: null })

      try {
        // Test API connection first
        const isApiConnected = await novaTraderApi.testConnection()
        if (!isApiConnected) {
          throw new Error('Cannot connect to Nova Trader API')
        }

        // Load initial data
        const [status, health, config] = await Promise.all([
          novaTraderApi.getStatus(),
          novaTraderApi.getHealth(),
          novaTraderApi.getConfig(),
        ])

        set({
          engineStatus: status,
          engineHealth: health,
          engineConfig: config,
          apiConnectionStatus: 'connected',
        })

        // Initialize WebSocket connection
        await get().initializeWebSocket()

        console.log('[Trading Store] Connections initialized successfully')
      } catch (error) {
        console.error('[Trading Store] Failed to initialize connections:', error)
        set({
          apiConnectionStatus: 'error',
          lastError: error instanceof Error ? error.message : 'Connection failed',
        })
      }
    },

    // Initialize WebSocket with event handlers
    initializeWebSocket: async () => {
      set({ wsConnectionStatus: 'connecting' })

      // Set up event handlers
      novaWebSocket.onConnection(() => {
        console.log('[Trading Store] WebSocket connected')
        set({ wsConnectionStatus: 'connected' })

        // Request initial status and subscribe to updates
        novaWebSocket.requestStatus()
        get().subscribeToPositions()
        get().subscribeToOrders()
      })

      novaWebSocket.onDisconnection(() => {
        console.log('[Trading Store] WebSocket disconnected')
        set({ wsConnectionStatus: 'disconnected' })
      })

      novaWebSocket.onError((error) => {
        console.error('[Trading Store] WebSocket error:', error)
        set({
          wsConnectionStatus: 'error',
          lastError: 'WebSocket connection error',
        })
      })

      // Handle incoming messages
      novaWebSocket.onMessage('status_update', (message: WebSocketMessage) => {
        if (message.data) {
          set({ engineStatus: message.data })
        }
      })

      novaWebSocket.onMessage('position_update', (message: WebSocketMessage) => {
        if (message.data) {
          set((state) => ({
            positions: Array.isArray(message.data) ? message.data : state.positions,
          }))
        }
      })

      novaWebSocket.onMessage('order_update', (message: WebSocketMessage) => {
        if (message.data) {
          set((state) => ({
            orders: Array.isArray(message.data) ? message.data : state.orders,
          }))
        }
      })

      novaWebSocket.onMessage('market_data', (message: WebSocketMessage) => {
        if (message.data) {
          set((state) => {
            const newMarketData = new Map(state.marketData)
            if (Array.isArray(message.data)) {
              message.data.forEach((data: MarketData) => {
                newMarketData.set(data.symbol, data)
              })
            } else {
              newMarketData.set(message.data.symbol, message.data)
            }
            return { marketData: newMarketData }
          })
        }
      })

      // Connect to WebSocket
      try {
        const wsUrl = novaTraderApi.getWebSocketUrl()
        novaWebSocket.setUrl(wsUrl)
        await novaWebSocket.connect()
      } catch (error) {
        console.error('[Trading Store] WebSocket connection failed:', error)
        set({
          wsConnectionStatus: 'error',
          lastError: 'Failed to connect to real-time data',
        })
      }
    },

    // Disconnect all connections
    disconnectAll: () => {
      novaWebSocket.disconnect()
      set({
        wsConnectionStatus: 'disconnected',
        apiConnectionStatus: 'idle',
      })
    },

    // Start Nova Trader engine
    startEngine: async () => {
      set({ isLoading: true, lastError: null })
      try {
        await novaTraderApi.startEngine()
        await get().refreshStatus()
        console.log('[Trading Store] Engine started successfully')
      } catch (error) {
        console.error('[Trading Store] Failed to start engine:', error)
        set({
          lastError: error instanceof Error ? error.message : 'Failed to start engine',
        })
      } finally {
        set({ isLoading: false })
      }
    },

    // Stop Nova Trader engine
    stopEngine: async () => {
      set({ isLoading: true, lastError: null })
      try {
        await novaTraderApi.stopEngine()
        await get().refreshStatus()
        console.log('[Trading Store] Engine stopped successfully')
      } catch (error) {
        console.error('[Trading Store] Failed to stop engine:', error)
        set({
          lastError: error instanceof Error ? error.message : 'Failed to stop engine',
        })
      } finally {
        set({ isLoading: false })
      }
    },

    // Refresh engine status
    refreshStatus: async () => {
      try {
        const [status, health] = await Promise.all([
          novaTraderApi.getStatus(),
          novaTraderApi.getHealth(),
        ])
        set({ engineStatus: status, engineHealth: health })
      } catch (error) {
        console.error('[Trading Store] Failed to refresh status:', error)
        set({
          lastError: error instanceof Error ? error.message : 'Failed to refresh status',
        })
      }
    },

    // Subscribe to market data for specific symbols
    subscribeToMarketData: (symbols: string[]) => {
      if (get().wsConnectionStatus === 'connected') {
        novaWebSocket.subscribeToMarketData(symbols)
      }
    },

    // Subscribe to position updates
    subscribeToPositions: () => {
      if (get().wsConnectionStatus === 'connected') {
        novaWebSocket.subscribeToPositions()
      }
    },

    // Subscribe to order updates
    subscribeToOrders: () => {
      if (get().wsConnectionStatus === 'connected') {
        novaWebSocket.subscribeToOrders()
      }
    },

    // UI actions
    setSelectedSymbol: (symbol: string | null) => {
      set({ selectedSymbol: symbol })
    },

    clearError: () => {
      set({ lastError: null })
    },
  }))
)

// Computed selectors for convenience
export const useEngineRunning = () =>
  useTradingStore((state) => state.engineStatus?.engine_status === 'running')

export const useEngineHealthy = () =>
  useTradingStore((state) => state.engineHealth?.overall === true)

export const useConnectionStatus = () =>
  useTradingStore((state) => ({
    api: state.apiConnectionStatus,
    ws: state.wsConnectionStatus,
    healthy: state.apiConnectionStatus === 'connected' && state.wsConnectionStatus === 'connected',
  }))

export const useMarketDataForSymbol = (symbol: string) =>
  useTradingStore((state) => state.marketData.get(symbol))

export const useTotalPnL = () =>
  useTradingStore((state) =>
    state.positions.reduce((total, position) => total + position.unrealized_pnl, 0)
  )