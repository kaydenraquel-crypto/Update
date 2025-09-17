import React from 'react'
import SimpleChart from './SimpleChart'

interface ChartNovaProps {
  symbol?: string
  timeframe?: string
  height?: string | number
  className?: string
  theme?: 'light' | 'dark'
  enableIndicators?: boolean
  enableDrawingTools?: boolean
  onDataLoaded?: (data: any) => void
  onError?: (error: any) => void
}

const ChartNova: React.FC<ChartNovaProps> = (props) => {
  const heightNum = typeof props.height === 'string' ? 400 : (props.height || 400)
  return (
    <div className={props.className}>
      <SimpleChart
        symbol={props.symbol}
        height={heightNum}
      />
    </div>
  )
}

export default ChartNova