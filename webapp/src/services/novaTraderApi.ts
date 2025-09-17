/**
 * Nova Trader API Client
 *
 * Provides a clean interface to communicate with the Nova Trader FastAPI backend.
 * Handles all HTTP requests for engine control, status monitoring, and configuration.
 */

import axios, { AxiosInstance, AxiosResponse } from 'axios'

// Types for Nova Trader API responses
export interface NovaTraderStatus {
  engine_status: 'running' | 'stopped' | 'initializing' | 'error'
  start_time: string | null
  components: {
    nautilus: string
    supernova_ai: string
    novavault: string
    data_feeds: string
    risk_manager: string
  }
  config: {
    environment: string
    paper_trading: boolean
    risk_management: boolean
  }
  performance: Record<string, any>
}

export interface NovaTraderHealth {
  nautilus: boolean
  supernova_ai: boolean
  novavault: boolean
  data_feeds: boolean
  risk_manager: boolean
  overall: boolean
}

export interface NovaTraderConfig {
  environment: string
  paper_trading: boolean
  max_position_size: number
  max_daily_loss: number
  risk_management: boolean
  supernova_enabled: boolean
  novavault_enabled: boolean
}

export interface ApiResponse<T = any> {
  message?: string
  data?: T
  error?: string
}

class NovaTraderApiClient {
  private client: AxiosInstance
  private baseUrl: string

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl
    this.client = axios.create({
      baseURL: baseUrl,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
    })

    // Request interceptor for logging
    this.client.interceptors.request.use(
      (config) => {
        console.log(`[Nova API] ${config.method?.toUpperCase()} ${config.url}`)
        return config
      },
      (error) => {
        console.error('[Nova API] Request error:', error)
        return Promise.reject(error)
      }
    )

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => {
        console.log(`[Nova API] Response ${response.status} from ${response.config.url}`)
        return response
      },
      (error) => {
        console.error('[Nova API] Response error:', error.response?.data || error.message)

        // Handle common error scenarios
        if (error.code === 'ECONNREFUSED') {
          throw new Error('Nova Trader backend is not running. Please start the Nova Trader service.')
        }

        if (error.response?.status === 503) {
          throw new Error('Nova Trader service is unhealthy. Check component status.')
        }

        return Promise.reject(error)
      }
    )
  }

  /**
   * Get current Nova Trader engine status
   */
  async getStatus(): Promise<NovaTraderStatus> {
    const response: AxiosResponse<NovaTraderStatus> = await this.client.get('/api/status')
    return response.data
  }

  /**
   * Perform health check on all Nova Trader components
   */
  async getHealth(): Promise<NovaTraderHealth> {
    const response: AxiosResponse<NovaTraderHealth> = await this.client.get('/api/health')
    return response.data
  }

  /**
   * Start the Nova Trader engine
   */
  async startEngine(): Promise<ApiResponse> {
    const response: AxiosResponse<ApiResponse> = await this.client.post('/api/start')
    return response.data
  }

  /**
   * Stop the Nova Trader engine
   */
  async stopEngine(): Promise<ApiResponse> {
    const response: AxiosResponse<ApiResponse> = await this.client.post('/api/stop')
    return response.data
  }

  /**
   * Get current Nova Trader configuration
   */
  async getConfig(): Promise<NovaTraderConfig> {
    const response: AxiosResponse<NovaTraderConfig> = await this.client.get('/api/config')
    return response.data
  }

  /**
   * Get performance metrics
   */
  async getPerformance(): Promise<Record<string, any>> {
    const response: AxiosResponse<Record<string, any>> = await this.client.get('/api/performance')
    return response.data
  }

  /**
   * Test connection to Nova Trader backend
   */
  async testConnection(): Promise<boolean> {
    try {
      await this.getHealth()
      return true
    } catch (error) {
      console.error('[Nova API] Connection test failed:', error)
      return false
    }
  }

  /**
   * Get WebSocket URL for real-time connections
   */
  getWebSocketUrl(): string {
    const wsProtocol = this.baseUrl.startsWith('https') ? 'wss' : 'ws'
    const url = this.baseUrl.replace(/^https?/, wsProtocol)
    return `${url}/ws`
  }

  /**
   * Update base URL (useful for switching between environments)
   */
  setBaseUrl(newBaseUrl: string): void {
    this.baseUrl = newBaseUrl
    this.client.defaults.baseURL = newBaseUrl
  }
}

// Create and export singleton instance
const novaTraderApi = new NovaTraderApiClient()
export default novaTraderApi

// Export the class for testing or multiple instances
export { NovaTraderApiClient }