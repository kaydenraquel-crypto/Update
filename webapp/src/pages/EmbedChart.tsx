import React, { useEffect, useRef, useState } from 'react'
import EnhancedChartNova, { EnhancedChartNovaHandle } from '../components/charts/EnhancedChartNova'
import type { CandlestickData } from 'lightweight-charts'

declare global {
  interface Window {
    ChartNova?: any
    chrome?: any
  }
}

// Convert possible desktop payload shapes to Lightweight Charts CandlestickData
function normalizeOhlc(item: any): CandlestickData | null {
  try {
    const t = item.time ?? item.Time ?? item.timestamp
    const open = item.open ?? item.Open
    const high = item.high ?? item.High
    const low = item.low ?? item.Low
    const close = item.close ?? item.Close
    if (t == null || [open, high, low, close].some((v) => typeof v !== 'number' || !isFinite(v))) return null
    // Desktop sends ms epoch sometimes; EnhancedChartNova expects seconds
    const time = t > 2_000_000_000 ? Math.floor(t / 1000) : t
    return { time: time as any, open, high, low, close }
  } catch {
    return null
  }
}

export default function EmbedChart() {
  const chartRef = useRef<EnhancedChartNovaHandle>(null)
  const [symbol, setSymbol] = useState('AAPL')
  const [timeframe, setTimeframe] = useState('1D')
  const [data, setData] = useState<CandlestickData[]>([])

  // Expose a simple interop surface for WebView2 host
  useEffect(() => {
    window.ChartNova = {
      loadOHLCData: (arr: any[], sym?: string, tf?: string) => {
        const converted = (arr || []).map(normalizeOhlc).filter(Boolean) as CandlestickData[]
        if (sym) setSymbol(sym)
        if (tf) setTimeframe(tf)
        setData(converted)
        try {
          window.chrome?.webview?.postMessage?.(
            JSON.stringify({ Type: 'ChartNovaEvent', Event: 'DataLoaded', Data: { Success: true, Symbol: sym, Timeframe: tf, DataPoints: converted.length } })
          )
        } catch {}
      },
      updateData: (point: any) => {
        const p = normalizeOhlc(point)
        if (!p) return
        setData((prev) => {
          const next = [...prev]
          if (next.length && (next[next.length - 1].time as number) === (p.time as number)) next[next.length - 1] = p
          else next.push(p)
          return next
        })
      },
      clearChart: () => setData([]),
      // Placeholders to keep desktop host happy
      addIndicator: (_name: string, _type: string, _data: any[], _opts?: any) => true,
      removeIndicator: (_name: string) => true,
      isReady: () => true,
    }

    // Notify host the chart is ready
    try {
      window.chrome?.webview?.postMessage?.(JSON.stringify({ Type: 'ChartNovaEvent', Event: 'ChartInitialized', Data: { Success: true } }))
    } catch {}
  }, [])

  return (
    <div style={{ width: '100vw', height: '100vh', background: '#0d1117' }}>
      <EnhancedChartNova
        ref={chartRef}
        symbol={symbol}
        timeframe={timeframe}
        height={'100vh'}
        theme={'dark'}
        showPredictionOverlay={false}
        showControls={true}
        data={data}
      />
    </div>
  )
}

