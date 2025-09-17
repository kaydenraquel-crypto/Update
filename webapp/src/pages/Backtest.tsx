import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { Play, Activity } from 'lucide-react'
import { runBacktest, BacktestResult } from '../services/BacktestService'

const formatPct = (v?: number) => (typeof v === 'number' ? `${(v * 100).toFixed(2)}%` : '—')
const formatNum = (v?: number, d = 2) => (typeof v === 'number' ? v.toFixed(d) : '—')

const Backtest: React.FC = () => {
  const [symbol, setSymbol] = useState('AAPL')
  const [strategy, setStrategy] = useState<'sma_crossover' | 'buy_hold'>('sma_crossover')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<BacktestResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const onRun = async () => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const r = await runBacktest(symbol.trim().toUpperCase(), strategy)
      setResult(r)
    } catch (e: any) {
      setError(e?.message || 'Backtest failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-6 space-y-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="bg-dark-800 border border-dark-700 rounded-lg p-5"
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
              <Activity className="h-5 w-5 text-white" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-white">Backtest</h2>
              <p className="text-sm text-gray-400">Run SMA crossover or buy-hold on 1D data</p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <input
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            className="bg-dark-700 text-white px-3 py-2 rounded text-sm border border-dark-600"
            placeholder="Symbol (e.g., AAPL)"
          />
          <select
            value={strategy}
            onChange={(e) => setStrategy(e.target.value as any)}
            className="bg-dark-700 text-white px-3 py-2 rounded text-sm border border-dark-600"
          >
            <option value="sma_crossover">SMA Crossover (20/50)</option>
            <option value="buy_hold">Buy & Hold</option>
          </select>
          <button
            onClick={onRun}
            disabled={loading}
            className="flex items-center justify-center space-x-2 bg-primary-600 hover:bg-primary-700 text-white px-3 py-2 rounded text-sm disabled:bg-dark-700"
          >
            <Play className={`h-4 w-4 ${loading ? 'animate-pulse' : ''}`} />
            <span>{loading ? 'Running…' : 'Run Backtest'}</span>
          </button>
        </div>

        {error && <div className="text-sm text-bearish-400 mt-3">{error}</div>}

        {result && (
          <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Return</div>
              <div className={`text-white font-semibold ${result.return! >= 0 ? 'text-bullish-400' : 'text-bearish-400'}`}>{formatPct(result.return)}</div>
            </div>
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Annual</div>
              <div className="text-white font-semibold">{formatPct(result.annual_return)}</div>
            </div>
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Max DD</div>
              <div className="text-white font-semibold">{formatPct(result.max_drawdown)}</div>
            </div>
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Sharpe</div>
              <div className="text-white font-semibold">{formatNum(result.sharpe, 2)}</div>
            </div>
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Period</div>
              <div className="text-white font-semibold">{result.period_days ?? '—'} days</div>
            </div>
            <div className="bg-dark-700 p-3 rounded border border-dark-600">
              <div className="text-gray-400">Strategy</div>
              <div className="text-white font-semibold">{result.strategy?.toUpperCase()}</div>
            </div>
          </div>
        )}
      </motion.div>
    </div>
  )
}

export default Backtest

