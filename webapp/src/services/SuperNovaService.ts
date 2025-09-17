export interface SuperNovaTools {
  indicators?: Record<string, any> | null
  risk_stats?: { VaR?: number; ES?: number; alpha?: number; samples?: number } | null
  portfolio?: { weights?: Record<string, number>; method?: string } | null
  backtest?: { return?: number; period_days?: number; strategy?: string } | null
}

export interface SuperNovaResponse {
  analysis: string
  confidence_score: number
  tools: SuperNovaTools
  market_data?: any
  rag_context?: string[]
  timestamp: string
  symbol: string
  query: string
}

const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || 'http://localhost:8002'

export async function analyzeWithSuperNova(params: {
  query: string
  symbol: string
  analysis_type?: string
  portfolio_value?: number
  timeframe?: string
}): Promise<SuperNovaResponse> {
  const res = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: params.query,
      symbol: params.symbol,
      analysis_type: params.analysis_type || 'comprehensive',
      portfolio_value: params.portfolio_value ?? 10000,
      timeframe: params.timeframe || '1d',
    }),
  })
  if (!res.ok) {
    throw new Error(`SuperNova API error ${res.status}`)
  }
  const data = await res.json()
  return data as SuperNovaResponse
}

