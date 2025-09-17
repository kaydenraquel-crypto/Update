// Real-time market data service
class MarketDataService {
  private static instance: MarketDataService
  private subscribers: Map<string, ((data: any) => void)[]> = new Map()
  private marketData: Map<string, any> = new Map()
  private isRunning = false
  private updateInterval: NodeJS.Timeout | null = null

  static getInstance(): MarketDataService {
    if (!MarketDataService.instance) {
      MarketDataService.instance = new MarketDataService()
    }
    return MarketDataService.instance
  }

  // Initialize market data for symbols
  initializeSymbol(symbol: string) {
    if (!this.marketData.has(symbol)) {
      const basePrice = 100 + Math.random() * 200
      this.marketData.set(symbol, {
        symbol,
        price: basePrice,
        change: 0,
        changePercent: 0,
        volume: Math.floor(Math.random() * 5000000),
        bid: basePrice - 0.01,
        ask: basePrice + 0.01,
        high: basePrice,
        low: basePrice,
        open: basePrice,
        timestamp: Date.now()
      })
    }
  }

  // Subscribe to real-time updates for a symbol
  subscribe(symbol: string, callback: (data: any) => void) {
    this.initializeSymbol(symbol)

    if (!this.subscribers.has(symbol)) {
      this.subscribers.set(symbol, [])
    }

    this.subscribers.get(symbol)!.push(callback)

    // Send initial data
    const data = this.marketData.get(symbol)
    if (data) {
      callback(data)
    }

    this.startUpdates()

    // Return unsubscribe function
    return () => {
      const callbacks = this.subscribers.get(symbol)
      if (callbacks) {
        const index = callbacks.indexOf(callback)
        if (index > -1) {
          callbacks.splice(index, 1)
        }
        if (callbacks.length === 0) {
          this.subscribers.delete(symbol)
        }
      }
      if (this.subscribers.size === 0) {
        this.stopUpdates()
      }
    }
  }

  // Start real-time updates
  private startUpdates() {
    if (this.isRunning) return

    this.isRunning = true
    this.updateInterval = setInterval(() => {
      this.updateMarketData()
    }, 1000 + Math.random() * 2000) // 1-3 second intervals
  }

  // Stop updates
  private stopUpdates() {
    if (this.updateInterval) {
      clearInterval(this.updateInterval)
      this.updateInterval = null
    }
    this.isRunning = false
  }

  // Update market data with realistic price movements
  private updateMarketData() {
    for (const [symbol, data] of this.marketData.entries()) {
      const subscribers = this.subscribers.get(symbol)
      if (!subscribers || subscribers.length === 0) continue

      // Simulate realistic price movement
      const volatility = 0.001 + Math.random() * 0.01 // 0.1% to 1% moves
      const trend = Math.sin(Date.now() / 60000) * 0.5 // Subtle trend component
      const randomWalk = (Math.random() - 0.5) * 2 // Random component

      const priceChange = data.price * volatility * (trend + randomWalk)
      const newPrice = Math.max(0.01, data.price + priceChange)

      // Update OHLC data
      const updatedData = {
        ...data,
        price: newPrice,
        change: newPrice - data.open,
        changePercent: ((newPrice - data.open) / data.open) * 100,
        high: Math.max(data.high, newPrice),
        low: Math.min(data.low, newPrice),
        bid: newPrice - (0.01 + Math.random() * 0.05),
        ask: newPrice + (0.01 + Math.random() * 0.05),
        volume: data.volume + Math.floor(Math.random() * 10000),
        timestamp: Date.now()
      }

      this.marketData.set(symbol, updatedData)

      // Notify subscribers
      subscribers.forEach(callback => callback(updatedData))
    }
  }

  // Get current market data for symbol
  getCurrentData(symbol: string) {
    this.initializeSymbol(symbol)
    return this.marketData.get(symbol)
  }

  // Generate historical data
  generateHistoricalData(symbol: string, days: number = 100) {
    const data = []
    const now = Date.now()
    let price = 100 + Math.random() * 100

    for (let i = days; i >= 0; i--) {
      const timestamp = now - (i * 24 * 60 * 60 * 1000)

      // Add trend and volatility
      const trend = Math.sin(i / 20) * 5
      const volatility = 2 + Math.random() * 8
      price += (Math.random() - 0.5) * volatility + trend * 0.1

      const open = price
      const change = (Math.random() - 0.5) * volatility
      const close = price + change
      const high = Math.max(open, close) + Math.random() * 3
      const low = Math.min(open, close) - Math.random() * 3
      const volume = Math.floor((0.5 + Math.random() * 2) * 1000000)

      data.push({
        time: Math.floor(timestamp / 1000),
        open,
        high,
        low,
        close,
        volume
      })

      price = close
    }

    return data
  }

  // Simulate news events that affect prices
  simulateNewsEvent(symbol: string, impact: 'positive' | 'negative' | 'neutral') {
    const data = this.marketData.get(symbol)
    if (!data) return

    const impactMultiplier = impact === 'positive' ? 1.5 : impact === 'negative' ? -1.5 : 0
    const newsImpact = data.price * (0.02 + Math.random() * 0.05) * impactMultiplier

    const updatedPrice = Math.max(0.01, data.price + newsImpact)

    const updatedData = {
      ...data,
      price: updatedPrice,
      change: updatedPrice - data.open,
      changePercent: ((updatedPrice - data.open) / data.open) * 100,
      high: Math.max(data.high, updatedPrice),
      low: Math.min(data.low, updatedPrice),
      volume: data.volume + Math.floor(Math.random() * 500000),
      timestamp: Date.now(),
      newsImpact: true
    }

    this.marketData.set(symbol, updatedData)

    // Notify subscribers immediately
    const subscribers = this.subscribers.get(symbol)
    if (subscribers) {
      subscribers.forEach(callback => callback(updatedData))
    }
  }

  // Get market overview data
  getMarketOverview() {
    const symbols = ['SPY', 'QQQ', 'IWM', 'VIX', 'GLD', 'BTC', 'ETH']

    return symbols.map(symbol => {
      this.initializeSymbol(symbol)
      const data = this.getCurrentData(symbol)
      return {
        symbol,
        name: this.getSymbolName(symbol),
        price: data.price,
        change: data.change,
        changePercent: data.changePercent,
        volume: data.volume
      }
    })
  }

  private getSymbolName(symbol: string): string {
    const names: Record<string, string> = {
      'SPY': 'SPDR S&P 500 ETF',
      'QQQ': 'Invesco QQQ ETF',
      'IWM': 'iShares Russell 2000 ETF',
      'VIX': 'CBOE Volatility Index',
      'GLD': 'SPDR Gold ETF',
      'BTC': 'Bitcoin',
      'ETH': 'Ethereum',
      'AAPL': 'Apple Inc.',
      'MSFT': 'Microsoft Corp.',
      'GOOGL': 'Alphabet Inc.',
      'AMZN': 'Amazon.com Inc.',
      'TSLA': 'Tesla Inc.',
      'NVDA': 'NVIDIA Corp.'
    }
    return names[symbol] || symbol
  }

  // Trading session status
  getMarketStatus() {
    const now = new Date()
    const hours = now.getHours()
    const minutes = now.getMinutes()
    const currentTime = hours * 60 + minutes

    // Market hours: 9:30 AM - 4:00 PM EST
    const marketOpen = 9 * 60 + 30 // 9:30 AM
    const marketClose = 16 * 60 // 4:00 PM

    let status = 'closed'
    let nextEvent = 'Market opens at 9:30 AM EST'

    if (currentTime >= marketOpen && currentTime < marketClose) {
      status = 'open'
      const closeHours = Math.floor((marketClose - currentTime) / 60)
      const closeMinutes = (marketClose - currentTime) % 60
      nextEvent = `Market closes in ${closeHours}h ${closeMinutes}m`
    } else if (currentTime >= marketClose) {
      status = 'closed'
      nextEvent = 'Market opens tomorrow at 9:30 AM EST'
    }

    return {
      status,
      nextEvent,
      lastUpdate: new Date().toLocaleTimeString()
    }
  }
}

export default MarketDataService