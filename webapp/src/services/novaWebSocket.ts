/**
 * Nova Trader WebSocket Client
 *
 * Manages real-time communication with Nova Trader backend.
 * Handles connection management, message routing, and automatic reconnection.
 */

import { NovaTraderStatus } from './novaTraderApi'

// WebSocket message types from Nova Trader
export interface WebSocketMessage {
  type: 'status_update' | 'pong' | 'market_data' | 'position_update' | 'order_update' | 'error'
  data?: any
  timestamp?: number
  error?: string
}

export interface OutgoingMessage {
  type: 'get_status' | 'ping' | 'subscribe' | 'unsubscribe'
  data?: any
  timestamp?: number
}

// Event handlers
export type MessageHandler = (message: WebSocketMessage) => void
export type ConnectionHandler = () => void
export type ErrorHandler = (error: Event | Error) => void

class NovaWebSocketClient {
  private ws: WebSocket | null = null
  private url: string
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectDelay = 1000
  private reconnectTimeout: NodeJS.Timeout | null = null
  private pingInterval: NodeJS.Timeout | null = null
  private isConnecting = false
  private isManuallyDisconnected = false

  // Event handlers
  private messageHandlers: Map<string, MessageHandler[]> = new Map()
  private connectionHandlers: ConnectionHandler[] = []
  private disconnectionHandlers: ConnectionHandler[] = []
  private errorHandlers: ErrorHandler[] = []

  constructor(url: string = 'ws://localhost:8000/ws') {
    this.url = url
  }

  /**
   * Connect to Nova Trader WebSocket
   */
  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      if (this.ws?.readyState === WebSocket.OPEN) {
        resolve()
        return
      }

      if (this.isConnecting) {
        reject(new Error('Connection already in progress'))
        return
      }

      this.isConnecting = true
      this.isManuallyDisconnected = false

      console.log('[Nova WS] Connecting to:', this.url)

      try {
        this.ws = new WebSocket(this.url)

        this.ws.onopen = () => {
          console.log('[Nova WS] Connected successfully')
          this.isConnecting = false
          this.reconnectAttempts = 0
          this.startPingPong()
          this.connectionHandlers.forEach(handler => handler())
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data)
            console.log('[Nova WS] Received:', message.type)
            this.handleMessage(message)
          } catch (error) {
            console.error('[Nova WS] Failed to parse message:', error)
          }
        }

        this.ws.onclose = (event) => {
          console.log('[Nova WS] Connection closed:', event.code, event.reason)
          this.isConnecting = false
          this.stopPingPong()
          this.disconnectionHandlers.forEach(handler => handler())

          if (!this.isManuallyDisconnected && this.shouldReconnect()) {
            this.scheduleReconnect()
          }
        }

        this.ws.onerror = (error) => {
          console.error('[Nova WS] Connection error:', error)
          this.isConnecting = false
          this.errorHandlers.forEach(handler => handler(error))
          reject(error)
        }

      } catch (error) {
        this.isConnecting = false
        reject(error)
      }
    })
  }

  /**
   * Disconnect from WebSocket
   */
  disconnect(): void {
    this.isManuallyDisconnected = true
    this.clearReconnectTimeout()
    this.stopPingPong()

    if (this.ws) {
      this.ws.close(1000, 'Manual disconnect')
      this.ws = null
    }
  }

  /**
   * Send message to Nova Trader
   */
  send(message: OutgoingMessage): void {
    if (!this.isConnected()) {
      console.warn('[Nova WS] Cannot send message - not connected')
      return
    }

    try {
      const messageWithTimestamp = {
        ...message,
        timestamp: Date.now()
      }
      this.ws!.send(JSON.stringify(messageWithTimestamp))
      console.log('[Nova WS] Sent:', message.type)
    } catch (error) {
      console.error('[Nova WS] Failed to send message:', error)
    }
  }

  /**
   * Check if WebSocket is connected
   */
  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN
  }

  /**
   * Get current connection status
   */
  getConnectionStatus(): 'connecting' | 'connected' | 'disconnected' | 'error' {
    if (this.isConnecting) return 'connecting'
    if (this.ws?.readyState === WebSocket.OPEN) return 'connected'
    if (this.ws?.readyState === WebSocket.CLOSED) return 'disconnected'
    return 'error'
  }

  /**
   * Subscribe to specific message types
   */
  onMessage(type: string, handler: MessageHandler): () => void {
    if (!this.messageHandlers.has(type)) {
      this.messageHandlers.set(type, [])
    }
    this.messageHandlers.get(type)!.push(handler)

    // Return unsubscribe function
    return () => {
      const handlers = this.messageHandlers.get(type)
      if (handlers) {
        const index = handlers.indexOf(handler)
        if (index > -1) {
          handlers.splice(index, 1)
        }
      }
    }
  }

  /**
   * Subscribe to connection events
   */
  onConnection(handler: ConnectionHandler): () => void {
    this.connectionHandlers.push(handler)
    return () => {
      const index = this.connectionHandlers.indexOf(handler)
      if (index > -1) {
        this.connectionHandlers.splice(index, 1)
      }
    }
  }

  /**
   * Subscribe to disconnection events
   */
  onDisconnection(handler: ConnectionHandler): () => void {
    this.disconnectionHandlers.push(handler)
    return () => {
      const index = this.disconnectionHandlers.indexOf(handler)
      if (index > -1) {
        this.disconnectionHandlers.splice(index, 1)
      }
    }
  }

  /**
   * Subscribe to error events
   */
  onError(handler: ErrorHandler): () => void {
    this.errorHandlers.push(handler)
    return () => {
      const index = this.errorHandlers.indexOf(handler)
      if (index > -1) {
        this.errorHandlers.splice(index, 1)
      }
    }
  }

  /**
   * Request current status from Nova Trader
   */
  requestStatus(): void {
    this.send({ type: 'get_status' })
  }

  /**
   * Subscribe to real-time market data
   */
  subscribeToMarketData(symbols: string[]): void {
    this.send({
      type: 'subscribe',
      data: { channel: 'market_data', symbols }
    })
  }

  /**
   * Subscribe to position updates
   */
  subscribeToPositions(): void {
    this.send({
      type: 'subscribe',
      data: { channel: 'positions' }
    })
  }

  /**
   * Subscribe to order updates
   */
  subscribeToOrders(): void {
    this.send({
      type: 'subscribe',
      data: { channel: 'orders' }
    })
  }

  // Private methods

  private handleMessage(message: WebSocketMessage): void {
    const handlers = this.messageHandlers.get(message.type) || []
    handlers.forEach(handler => {
      try {
        handler(message)
      } catch (error) {
        console.error(`[Nova WS] Error in ${message.type} handler:`, error)
      }
    })
  }

  private shouldReconnect(): boolean {
    return this.reconnectAttempts < this.maxReconnectAttempts
  }

  private scheduleReconnect(): void {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
    }

    const delay = Math.min(
      this.reconnectDelay * Math.pow(2, this.reconnectAttempts),
      30000 // Max 30 seconds
    )

    console.log(`[Nova WS] Scheduling reconnect attempt ${this.reconnectAttempts + 1} in ${delay}ms`)

    this.reconnectTimeout = setTimeout(() => {
      this.reconnectAttempts++
      this.connect().catch(error => {
        console.error('[Nova WS] Reconnect failed:', error)
      })
    }, delay)
  }

  private clearReconnectTimeout(): void {
    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
      this.reconnectTimeout = null
    }
  }

  private startPingPong(): void {
    this.pingInterval = setInterval(() => {
      if (this.isConnected()) {
        this.send({ type: 'ping', timestamp: Date.now() })
      }
    }, 30000) // Ping every 30 seconds
  }

  private stopPingPong(): void {
    if (this.pingInterval) {
      clearInterval(this.pingInterval)
      this.pingInterval = null
    }
  }

  /**
   * Update WebSocket URL
   */
  setUrl(newUrl: string): void {
    const wasConnected = this.isConnected()
    if (wasConnected) {
      this.disconnect()
    }
    this.url = newUrl
    if (wasConnected) {
      this.connect()
    }
  }
}

// Create and export singleton instance
const novaWebSocket = new NovaWebSocketClient()
export default novaWebSocket

// Export the class for testing or multiple instances
export { NovaWebSocketClient }