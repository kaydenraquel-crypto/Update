import type { CandlestickData, LineData } from 'lightweight-charts'
import {
  SMA,
  EMA,
  WMA,
  WEMA,
  RSI,
  MACD,
  BollingerBands,
  Stochastic,
  StochasticRSI,
  ADX,
  ATR,
  OBV,
  MFI,
  IchimokuCloud
} from 'technicalindicators'

export type IndicatorType =
  | 'SMA' | 'EMA' | 'WMA' | 'WEMA'
  | 'RSI' | 'MACD' | 'BollingerBands'
  | 'Stochastic' | 'StochasticRSI'
  | 'ADX' | 'ATR' | 'OBV' | 'MFI'
  | 'VWAP' | 'Supertrend' | 'KeltnerChannels'
  | 'Ichimoku'

export type BuiltSeries = {
  id: string
  kind: 'line' | 'histogram'
  title: string
  color?: string
  priceScaleId?: 'left' | 'right'
  data: Array<LineData & { color?: string }>
}

export interface IndicatorInput {
  type: IndicatorType
  id: string
  options?: any
}

function toCloses(data: CandlestickData[]) {
  return data.map(d => d.close)
}

function toHighs(data: CandlestickData[]) {
  return data.map(d => d.high)
}

function toLows(data: CandlestickData[]) {
  return data.map(d => d.low)
}

function toVolumes(data: CandlestickData[]) {
  // fallback to 1 if no volume present
  return data.map((d: any) => d.volume ?? 1)
}

function alignToTimes<T>(data: CandlestickData[], values: (number | undefined)[], offset = 0): LineData[] {
  const out: LineData[] = []
  for (let i = 0; i < values.length; i++) {
    const v = values[i]
    if (typeof v === 'number') {
      const idx = i + offset
      if (idx >= 0 && idx < data.length) {
        out.push({ time: data[idx].time, value: v })
      }
    }
  }
  return out
}

export const IndicatorEngine = {
  build(data: CandlestickData[], input: IndicatorInput): BuiltSeries[] {
    const { type, id, options = {} } = input

    switch (type) {
      case 'SMA': {
        const period = options.period ?? 20
        const vals = SMA.calculate({ period, values: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `SMA(${period})`, color: '#00d4ff', priceScaleId: 'right', data: line }]
      }
      case 'EMA': {
        const period = options.period ?? 20
        const vals = EMA.calculate({ period, values: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `EMA(${period})`, color: '#f59e0b', priceScaleId: 'right', data: line }]
      }
      case 'WMA': {
        const period = options.period ?? 20
        const vals = WMA.calculate({ period, values: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `WMA(${period})`, color: '#38bdf8', priceScaleId: 'right', data: line }]
      }
      case 'WEMA': {
        const period = options.period ?? 20
        const vals = WEMA.calculate({ period, values: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `WEMA(${period})`, color: '#10b981', priceScaleId: 'right', data: line }]
      }
      case 'RSI': {
        const period = options.period ?? 14
        const vals = RSI.calculate({ period, values: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `RSI(${period})`, color: '#22c55e', priceScaleId: 'left', data: line }]
      }
      case 'MACD': {
        const fast = options.fastPeriod ?? 12
        const slow = options.slowPeriod ?? 26
        const signal = options.signalPeriod ?? 9
        const macd = MACD.calculate({ fastPeriod: fast, slowPeriod: slow, signalPeriod: signal, values: toCloses(data), SimpleMAOscillator: false, SimpleMASignal: false })
        const offset = data.length - macd.length
        const macdLine: LineData[] = macd.map((m, i) => ({ time: data[i + offset].time, value: m.MACD ?? 0 }))
        const signalLine: LineData[] = macd.map((m, i) => ({ time: data[i + offset].time, value: m.signal ?? 0 }))
        const histo = macd.map((m, i) => ({ time: data[i + offset].time as any, value: (m.histogram ?? 0), color: (m.histogram ?? 0) >= 0 ? '#22c55e' : '#ef4444' }))
        return [
          { id: `${id}:macd`, kind: 'line', title: `MACD(${fast},${slow})`, color: '#a855f7', priceScaleId: 'left', data: macdLine },
          { id: `${id}:signal`, kind: 'line', title: `Signal(${signal})`, color: '#f97316', priceScaleId: 'left', data: signalLine },
          { id: `${id}:hist`, kind: 'histogram', title: 'MACD Hist', priceScaleId: 'left', data: histo },
        ]
      }
      case 'BollingerBands': {
        const period = options.period ?? 20
        const stdDev = options.stdDev ?? 2
        const bb = BollingerBands.calculate({ period, values: toCloses(data), stdDev })
        const offset = data.length - bb.length
        const middle: LineData[] = []
        const upper: LineData[] = []
        const lower: LineData[] = []
        for (let i = 0; i < bb.length; i++) {
          const t = data[i + offset].time
          middle.push({ time: t, value: bb[i].middle })
          upper.push({ time: t, value: bb[i].upper })
          lower.push({ time: t, value: bb[i].lower })
        }
        return [
          { id: `${id}:mid`, kind: 'line', title: `BB Mid(${period})`, color: '#60a5fa', priceScaleId: 'right', data: middle },
          { id: `${id}:up`, kind: 'line', title: `BB Up(${stdDev})`, color: '#93c5fd', priceScaleId: 'right', data: upper },
          { id: `${id}:low`, kind: 'line', title: `BB Low(${stdDev})`, color: '#93c5fd', priceScaleId: 'right', data: lower },
        ]
      }
      case 'Stochastic': {
        const k = options.kPeriod ?? 14
        const d = options.dPeriod ?? 3
        const s = Stochastic.calculate({ period: k, signalPeriod: d, high: toHighs(data), low: toLows(data), close: toCloses(data) })
        const offset = data.length - s.length
        const kLine: LineData[] = s.map((v, i) => ({ time: data[i + offset].time, value: v.k ?? 0 }))
        const dLine: LineData[] = s.map((v, i) => ({ time: data[i + offset].time, value: v.d ?? 0 }))
        return [
          { id: `${id}:k`, kind: 'line', title: `%K(${k})`, color: '#06b6d4', priceScaleId: 'left', data: kLine },
          { id: `${id}:d`, kind: 'line', title: `%D(${d})`, color: '#0ea5e9', priceScaleId: 'left', data: dLine },
        ]
      }
      case 'StochasticRSI': {
        const rsiPeriod = options.rsiPeriod ?? 14
        const k = options.kPeriod ?? 3
        const d = options.dPeriod ?? 3
        const srs = StochasticRSI.calculate({ rsiPeriod, stochasticPeriod: rsiPeriod, kPeriod: k, dPeriod: d, values: toCloses(data) })
        const offset = data.length - srs.length
        const kLine: LineData[] = srs.map((v, i) => ({ time: data[i + offset].time, value: v.k ?? 0 }))
        const dLine: LineData[] = srs.map((v, i) => ({ time: data[i + offset].time, value: v.d ?? 0 }))
        return [
          { id: `${id}:k`, kind: 'line', title: `StochRSI %K`, color: '#22c55e', priceScaleId: 'left', data: kLine },
          { id: `${id}:d`, kind: 'line', title: `StochRSI %D`, color: '#84cc16', priceScaleId: 'left', data: dLine },
        ]
      }
      case 'ADX': {
        const period = options.period ?? 14
        const vals = ADX.calculate({ period, high: toHighs(data), low: toLows(data), close: toCloses(data) })
        const offset = data.length - vals.length
        const line: LineData[] = vals.map((v, i) => ({ time: data[i + offset].time, value: v.adx }))
        return [{ id, kind: 'line', title: `ADX(${period})`, color: '#eab308', priceScaleId: 'left', data: line }]
      }
      case 'ATR': {
        const period = options.period ?? 14
        const vals = ATR.calculate({ period, high: toHighs(data), low: toLows(data), close: toCloses(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `ATR(${period})`, color: '#f87171', priceScaleId: 'left', data: line }]
      }
      case 'OBV': {
        const vals = OBV.calculate({ close: toCloses(data), volume: toVolumes(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: 'OBV', color: '#60a5fa', priceScaleId: 'left', data: line }]
      }
      case 'MFI': {
        const period = options.period ?? 14
        const vals = MFI.calculate({ period, high: toHighs(data), low: toLows(data), close: toCloses(data), volume: toVolumes(data) })
        const line = alignToTimes(data, vals, data.length - vals.length)
        return [{ id, kind: 'line', title: `MFI(${period})`, color: '#22c55e', priceScaleId: 'left', data: line }]
      }
      case 'Ichimoku': {
        const conv = options.conversionPeriod ?? 9
        const base = options.basePeriod ?? 26
        const spanB = options.spanBPeriod ?? 52
        const out = IchimokuCloud.calculate({ high: toHighs(data), low: toLows(data), conversionPeriod: conv, basePeriod: base, spanPeriod: spanB, displacement: base })
        const offset = data.length - out.length
        const convLine: LineData[] = out.map((v, i) => ({ time: data[i + offset].time, value: v.conversion }))
        const baseLine: LineData[] = out.map((v, i) => ({ time: data[i + offset].time, value: v.base }))
        const spanA: LineData[] = out.map((v, i) => ({ time: data[i + offset].time, value: v.spanA }))
        const spanBLine: LineData[] = out.map((v, i) => ({ time: data[i + offset].time, value: v.spanB }))
        return [
          { id: `${id}:conv`, kind: 'line', title: 'Tenkan', color: '#22c55e', priceScaleId: 'right', data: convLine },
          { id: `${id}:base`, kind: 'line', title: 'Kijun', color: '#ef4444', priceScaleId: 'right', data: baseLine },
          { id: `${id}:spanA`, kind: 'line', title: 'Span A', color: '#60a5fa', priceScaleId: 'right', data: spanA },
          { id: `${id}:spanB`, kind: 'line', title: 'Span B', color: '#f59e0b', priceScaleId: 'right', data: spanBLine },
        ]
      }
      case 'VWAP': {
        // Session VWAP over full data range
        const prices = data.map(d => (d.high + d.low + d.close) / 3)
        const vols = toVolumes(data)
        let cumPV = 0
        let cumV = 0
        const vwap: number[] = []
        for (let i = 0; i < data.length; i++) {
          cumPV += prices[i] * vols[i]
          cumV += vols[i]
          vwap.push(cumV ? cumPV / cumV : prices[i])
        }
        const line = alignToTimes(data, vwap, 0)
        return [{ id, kind: 'line', title: 'VWAP', color: '#eab308', priceScaleId: 'right', data: line }]
      }
      case 'KeltnerChannels': {
        // Typical Keltner: EMA(period) +/- multiplier * ATR(period)
        const period = options.period ?? 20
        const mult = options.multiplier ?? 2
        const midVals = EMA.calculate({ period, values: toCloses(data) })
        const atrVals = ATR.calculate({ period, high: toHighs(data), low: toLows(data), close: toCloses(data) })
        const len = Math.min(midVals.length, atrVals.length)
        const offset = data.length - len
        const middle: LineData[] = []
        const upper: LineData[] = []
        const lower: LineData[] = []
        for (let i = 0; i < len; i++) {
          const m = midVals[midVals.length - len + i]
          const a = atrVals[atrVals.length - len + i]
          const t = data[i + offset].time
          middle.push({ time: t, value: m })
          upper.push({ time: t, value: m + mult * a })
          lower.push({ time: t, value: m - mult * a })
        }
        return [
          { id: `${id}:mid`, kind: 'line', title: `KC Mid(${period})`, color: '#60a5fa', priceScaleId: 'right', data: middle },
          { id: `${id}:up`, kind: 'line', title: `KC Upper(${mult})`, color: '#93c5fd', priceScaleId: 'right', data: upper },
          { id: `${id}:low`, kind: 'line', title: `KC Lower(${mult})`, color: '#93c5fd', priceScaleId: 'right', data: lower },
        ]
      }
      case 'Supertrend': {
        // Basic Supertrend using ATR(period) and multiplier
        const period = options.period ?? 10
        const mult = options.multiplier ?? 3
        const highs = toHighs(data)
        const lows = toLows(data)
        const closes = toCloses(data)
        const atrVals = ATR.calculate({ period, high: highs, low: lows, close: closes })
        const len = atrVals.length
        if (len === 0) return []
        const times = data.slice(data.length - len).map(d => d.time)
        const basicUpper: number[] = []
        const basicLower: number[] = []
        for (let i = data.length - len; i < data.length; i++) {
          const hl2 = (highs[i] + lows[i]) / 2
          const atr = atrVals[i - (data.length - len)]
          basicUpper.push(hl2 + mult * atr)
          basicLower.push(hl2 - mult * atr)
        }
        const finalUpper: number[] = []
        const finalLower: number[] = []
        for (let i = 0; i < len; i++) {
          if (i === 0) {
            finalUpper.push(basicUpper[i])
            finalLower.push(basicLower[i])
          } else {
            finalUpper.push(
              (basicUpper[i] < finalUpper[i - 1] || closes[data.length - len + i - 1] > finalUpper[i - 1])
                ? basicUpper[i]
                : finalUpper[i - 1]
            )
            finalLower.push(
              (basicLower[i] > finalLower[i - 1] || closes[data.length - len + i - 1] < finalLower[i - 1])
                ? basicLower[i]
                : finalLower[i - 1]
            )
          }
        }
        const supertrendUp: LineData[] = []
        const supertrendDown: LineData[] = []
        let trendUp = true
        for (let i = 0; i < len; i++) {
          const close = closes[data.length - len + i]
          const prevUp = i > 0 ? supertrendUp[i - 1]?.value : undefined
          const prevDown = i > 0 ? supertrendDown[i - 1]?.value : undefined
          if (i === 0) {
            trendUp = close >= finalLower[i]
          } else {
            if (prevUp !== undefined && close < finalUpper[i]) trendUp = false
            if (prevDown !== undefined && close > finalLower[i]) trendUp = true
          }
          const t = times[i]
          if (trendUp) {
            supertrendUp.push({ time: t, value: finalLower[i] })
            supertrendDown.push()
          } else {
            supertrendDown.push({ time: t, value: finalUpper[i] })
            supertrendUp.push()
          }
        }
        // Remove the undefined placeholders
        const up = supertrendUp.filter(Boolean) as LineData[]
        const down = supertrendDown.filter(Boolean) as LineData[]
        return [
          { id: `${id}:up`, kind: 'line', title: `Supertrend Up`, color: '#22c55e', priceScaleId: 'right', data: up },
          { id: `${id}:down`, kind: 'line', title: `Supertrend Down`, color: '#ef4444', priceScaleId: 'right', data: down },
        ]
      }
      default:
        return []
    }
  }
}

export default IndicatorEngine
