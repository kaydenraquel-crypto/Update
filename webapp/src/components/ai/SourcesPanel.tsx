import React, { useState } from 'react'
import { BookOpen, ChevronDown, ChevronUp } from 'lucide-react'

interface SourcesPanelProps {
  sources?: string[] | null
  maxItems?: number
}

const SourcesPanel: React.FC<SourcesPanelProps> = ({ sources, maxItems = 5 }) => {
  const [expanded, setExpanded] = useState(false)
  if (!sources || sources.length === 0) return null

  const items = expanded ? sources : sources.slice(0, maxItems)

  return (
    <div className="mt-3 rounded-lg border border-dark-700 bg-dark-800">
      <div className="flex items-center justify-between px-3 py-2">
        <div className="flex items-center space-x-2">
          <BookOpen className="h-4 w-4 text-primary-400" />
          <span className="text-sm text-gray-200 font-semibold">Sources</span>
          <span className="text-[10px] text-gray-500">({sources.length})</span>
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-xs text-gray-300 hover:text-white flex items-center space-x-1"
        >
          {expanded ? (<><ChevronUp className="h-3 w-3" /><span>Collapse</span></>) : (<><ChevronDown className="h-3 w-3" /><span>Expand</span></>)}
        </button>
      </div>
      <div className="px-3 pb-2 space-y-2">
        {items.map((src, idx) => (
          <div key={idx} className="text-xs text-gray-300">
            <span className="text-gray-500 mr-2">•</span>
            {src}
          </div>
        ))}
        {!expanded && sources.length > maxItems && (
          <div className="text-[11px] text-gray-400">…and {sources.length - maxItems} more</div>
        )}
      </div>
    </div>
  )
}

export default SourcesPanel

