import { findSuperNovaBase } from './BackendDiscovery'

export interface Candle {
  time: number
  open: number
  high: number
  low: number
  close: number
  volume?: number
}

export async function fetchCandles(
  symbol: string,
  timeframe: string,
  opts?: { provider?: 'auto' | 'polygon' | 'alpha' | 'mock'; nocache?: boolean }
): Promise<{ candles: Candle[]; source?: string } | null> {
  const base = await findSuperNovaBase()
  if (!base) return null
  const params = new URLSearchParams({ symbol, timeframe, limit: '300' })
  if (opts?.provider) params.set('provider', opts.provider)
  if (opts?.nocache) params.set('nocache', '1')
  try {
    const res = await fetch(`${base}/market/candles?${params.toString()}`, { method: 'GET' })
    if (!res.ok) return null
    const data = await res.json()
    return { candles: (data?.candles || []) as Candle[], source: data?.source }
  } catch {
    return null
  }
}
