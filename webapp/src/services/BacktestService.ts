const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8000'

export type BacktestStrategy = 'sma_crossover' | 'buy_hold'

export interface BacktestResult {
  symbol?: string
  strategy?: BacktestStrategy
  return?: number
  annual_return?: number
  max_drawdown?: number
  sharpe?: number
  period_days?: number
  error?: string
}

export async function runBacktest(symbol: string, strategy: BacktestStrategy = 'sma_crossover'): Promise<BacktestResult> {
  const res = await fetch(`${API_BASE_URL}/backtest/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ symbol, strategy })
  })
  if (!res.ok) {
    throw new Error(`Backtest API error ${res.status}`)
  }
  return res.json()
}

