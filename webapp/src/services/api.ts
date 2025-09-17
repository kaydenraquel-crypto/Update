import axios, { AxiosInstance, AxiosResponse } from 'axios'

// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8001'

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('nova-auth-token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response: AxiosResponse) => {
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('nova-auth-token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// API Endpoints
export const authAPI = {
  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password })
    return response.data
  },

  logout: async () => {
    const response = await api.post('/auth/logout')
    return response.data
  },

  getCurrentUser: async () => {
    const response = await api.get('/auth/user')
    return response.data
  },
}

export const marketAPI = {
  getSymbolData: async (symbol: string, timeframe: string = '1d', limit: number = 100) => {
    const response = await api.get(`/market/data/${symbol}`, {
      params: { timeframe, limit }
    })
    return response.data
  },

  getTopMovers: async () => {
    const response = await api.get('/market/movers')
    return response.data
  },

  searchSymbols: async (query: string) => {
    const response = await api.get('/market/search', {
      params: { q: query }
    })
    return response.data
  },
}

export const portfolioAPI = {
  getPortfolio: async () => {
    const response = await api.get('/portfolio')
    return response.data
  },

  getPositions: async () => {
    const response = await api.get('/portfolio/positions')
    return response.data
  },

  getTrades: async (limit: number = 50) => {
    const response = await api.get('/portfolio/trades', {
      params: { limit }
    })
    return response.data
  },
}

export const tradingAPI = {
  createOrder: async (orderData: any) => {
    const response = await api.post('/trading/orders', orderData)
    return response.data
  },

  getOrders: async () => {
    const response = await api.get('/trading/orders')
    return response.data
  },

  cancelOrder: async (orderId: string) => {
    const response = await api.delete(`/trading/orders/${orderId}`)
    return response.data
  },
}

// WebSocket connection management
export class WebSocketManager {
  private ws: WebSocket | null = null
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private eventHandlers: Map<string, Function[]> = new Map()

  connect(token?: string) {
    try {
      const wsUrl = token ? `${WS_BASE_URL}?token=${token}` : WS_BASE_URL
      this.ws = new WebSocket(wsUrl)

      this.ws.onopen = () => {
        console.log('WebSocket connected')
        this.reconnectAttempts = 0
        this.emit('connected', null)
      }

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          this.emit(data.type, data.payload)
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
        }
      }

      this.ws.onclose = () => {
        console.log('WebSocket disconnected')
        this.emit('disconnected', null)
        this.reconnect()
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error)
        this.emit('error', error)
      }
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error)
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  subscribe(channel: string) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'subscribe',
        channel
      }))
    }
  }

  unsubscribe(channel: string) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        type: 'unsubscribe',
        channel
      }))
    }
  }

  on(event: string, handler: Function) {
    if (!this.eventHandlers.has(event)) {
      this.eventHandlers.set(event, [])
    }
    this.eventHandlers.get(event)!.push(handler)
  }

  off(event: string, handler: Function) {
    const handlers = this.eventHandlers.get(event)
    if (handlers) {
      const index = handlers.indexOf(handler)
      if (index > -1) {
        handlers.splice(index, 1)
      }
    }
  }

  private emit(event: string, data: any) {
    const handlers = this.eventHandlers.get(event)
    if (handlers) {
      handlers.forEach(handler => handler(data))
    }
  }

  private reconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      setTimeout(() => {
        console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)
        this.connect()
      }, this.reconnectDelay * this.reconnectAttempts)
    }
  }
}

// Export singleton WebSocket instance
export const wsManager = new WebSocketManager()

export default api