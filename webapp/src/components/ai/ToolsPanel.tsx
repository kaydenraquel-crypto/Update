import React from 'react'
import { BarChart3, Shield, PieChart, Activity } from 'lucide-react'
import type { SuperNovaTools } from '../../services/SuperNovaService'

interface ToolsPanelProps {
  tools: SuperNovaTools
  symbol?: string
}

const formatPct = (v?: number) => (typeof v === 'number' ? `${(v * 100).toFixed(1)}%` : '—')
const formatNum = (v?: number, digits = 2) => (typeof v === 'number' ? v.toFixed(digits) : '—')

const ToolsPanel: React.FC<ToolsPanelProps> = ({ tools, symbol }) => {
  if (!tools) return null
  const ind = tools.indicators as any
  const risk = tools.risk_stats as any
  const port = tools.portfolio as any
  const bt = tools.backtest as any

  const weights: Array<{ k: string; v: number }> = port?.weights
    ? Object.entries(port.weights)
        .map(([k, v]) => ({ k, v: Number(v) }))
        .sort((a, b) => b.v - a.v)
        .slice(0, 6)
    : []

  return (
    <div className="mt-3 grid grid-cols-1 md:grid-cols-2 gap-3">
      {/* Indicators */}
      {ind && (
        <div className="rounded-lg border border-dark-700 bg-dark-800 p-3">
          <div className="flex items-center space-x-2 mb-2">
            <BarChart3 className="h-4 w-4 text-primary-400" />
            <span className="text-sm text-gray-200 font-semibold">Indicators{symbol ? ` · ${symbol}` : ''}</span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-gray-300">
            <div>SMA20: <span className="text-white">{formatNum(ind.sma20)}</span></div>
            <div>SMA50: <span className="text-white">{formatNum(ind.sma50)}</span></div>
            <div>RSI: <span className="text-white">{formatNum(ind.rsi)}</span></div>
            <div>Price: <span className="text-white">{formatNum(ind.current_price)}</span></div>
            {ind.support !== undefined && (
              <div>Support: <span className="text-white">{formatNum(ind.support)}</span></div>
            )}
            {ind.resistance !== undefined && (
              <div>Resistance: <span className="text-white">{formatNum(ind.resistance)}</span></div>
            )}
            {ind.bbands && ind.bbands.width !== undefined && (
              <div>BB Width: <span className="text-white">{formatPct(ind.bbands.width)}</span></div>
            )}
          </div>
        </div>
      )}

      {/* Risk */}
      {risk && (
        <div className="rounded-lg border border-dark-700 bg-dark-800 p-3">
          <div className="flex items-center space-x-2 mb-2">
            <Shield className="h-4 w-4 text-bearish-400" />
            <span className="text-sm text-gray-200 font-semibold">Risk (VaR/ES)</span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-gray-300">
            <div>VaR: <span className="text-white">{formatPct(risk.VaR)}</span></div>
            <div>ES: <span className="text-white">{formatPct(risk.ES)}</span></div>
            <div>Alpha: <span className="text-white">{risk.alpha ?? '—'}</span></div>
            <div>Samples: <span className="text-white">{risk.samples ?? '—'}</span></div>
          </div>
        </div>
      )}

      {/* Portfolio */}
      {weights.length > 0 && (
        <div className="rounded-lg border border-dark-700 bg-dark-800 p-3">
          <div className="flex items-center space-x-2 mb-2">
            <PieChart className="h-4 w-4 text-green-400" />
            <span className="text-sm text-gray-200 font-semibold">Portfolio Weights</span>
            {port?.method && <span className="text-[10px] text-gray-400">({port.method})</span>}
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-gray-300">
            {weights.map(({ k, v }) => (
              <div key={k} className="flex justify-between">
                <span className="text-gray-400">{k}</span>
                <span className="text-white">{formatPct(v)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Backtest */}
      {bt && (
        <div className="rounded-lg border border-dark-700 bg-dark-800 p-3">
          <div className="flex items-center space-x-2 mb-2">
            <Activity className="h-4 w-4 text-yellow-400" />
            <span className="text-sm text-gray-200 font-semibold">Backtest</span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs text-gray-300">
            <div>Return: <span className={`text-white ${bt.return >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>{formatPct(bt.return)}</span></div>
            {typeof bt.annual_return === 'number' && (
              <div>Annual: <span className="text-white">{formatPct(bt.annual_return)}</span></div>
            )}
            <div>Period: <span className="text-white">{bt.period_days ?? '—'} days</span></div>
            {typeof bt.max_drawdown === 'number' && (
              <div>Max DD: <span className="text-white">{formatPct(bt.max_drawdown)}</span></div>
            )}
            {typeof bt.sharpe === 'number' && (
              <div>Sharpe: <span className="text-white">{bt.sharpe.toFixed(2)}</span></div>
            )}
            {bt.strategy && <div>Strategy: <span className="text-white">{bt.strategy}</span></div>}
          </div>
        </div>
      )}
    </div>
  )
}

export default ToolsPanel
