import React, { useEffect, useState } from 'react'
import { Target, RefreshCw } from 'lucide-react'
import { analyzeWithSuperNova, SuperNovaResponse } from '../../services/SuperNovaService'
import ToolsPanel from '../ai/ToolsPanel'
import SourcesPanel from '../ai/SourcesPanel'

interface Props {
  defaultSymbol?: string
}

const SuperNovaSnapshot: React.FC<Props> = ({ defaultSymbol = 'AAPL' }) => {
  const [symbol, setSymbol] = useState<string>(defaultSymbol)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [data, setData] = useState<SuperNovaResponse | null>(null)

  const runAnalysis = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await analyzeWithSuperNova({ query: `Analyze ${symbol} with risk management.`, symbol, portfolio_value: 10000, timeframe: '1d' })
      setData(res)
    } catch (e: any) {
      setError(e?.message || 'Failed to fetch analysis')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    runAnalysis()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="bg-dark-800 border border-dark-700 rounded-lg p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center space-x-2">
          <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
            <Target className="h-4 w-4 text-white" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-white">SuperNova Snapshot</h2>
            <p className="text-xs text-gray-400">Grounded indicators, risk and portfolio</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <input
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            className="bg-dark-700 text-white px-2 py-1 rounded text-xs w-24"
            placeholder="Symbol"
          />
          <button
            onClick={runAnalysis}
            disabled={loading}
            className="px-2 py-1 bg-primary-600 hover:bg-primary-700 rounded text-xs text-white flex items-center space-x-1 disabled:bg-dark-700"
          >
            <RefreshCw className={`h-3 w-3 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {error && <div className="text-xs text-bearish-400">{error}</div>}

      {data ? (
        <div>
          <div className="text-xs text-gray-300 mb-3">
            <span className="text-gray-400">Confidence:</span> {(data.confidence_score * 100).toFixed(0)}%
          </div>
          {data.tools && <ToolsPanel tools={data.tools} symbol={symbol} />}
          {data.analysis && (
            <div className="mt-3 text-xs text-gray-300 line-clamp-6">
              {data.analysis}
            </div>
          )}
          {Array.isArray(data.rag_context) && data.rag_context.length > 0 && (
            <div className="mt-3">
              <SourcesPanel sources={data.rag_context} />
            </div>
          )}
        </div>
      ) : (
        <div className="text-xs text-gray-400">{loading ? 'Analyzing...' : 'No data'}</div>
      )}
    </div>
  )
}

export default SuperNovaSnapshot
