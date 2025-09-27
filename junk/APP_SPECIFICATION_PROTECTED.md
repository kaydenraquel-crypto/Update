# NovaSignal Desktop - Official App Specification
## ⚠️ PROTECTED DOCUMENT - DO NOT MODIFY ⚠️
### Created: 2025-09-10 15:49:16Z
### Status: LOCKED FOR REFERENCE

---

## CORE PURPOSE
NovaSignal Desktop is a professional trading platform providing:
- Real-time financial chart analysis and trading decision support
- AI-powered trading recommendations through SuperNova integration
- Professional-grade charting with technical indicators

---

## MAIN FEATURES

### 1. Price Charts
- **Clean candlestick charts** showing OHLC data for various assets
- Supported assets: BTC-USD, ETH-USD, AAPL, TSLA, NVDA, GOOGL, MSFT
- **CRITICAL: Single set of candlesticks only (NO duplicates)**
- Dark theme with professional styling
- Right-click context menus
- Chart export functionality (PNG/JPEG)

### 2. Technical Indicators
- Moving averages (SMA20, SMA50, EMA21)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- Volume analysis charts
- All indicators should overlay cleanly on main chart

### 3. SuperNova AI Integration
- **Chat interface** where user asks for trading advice
- AI provides recommendations with:
  - Entry/exit prices
  - Confidence levels
  - Risk/reward ratios
- **"Add to Chart" button** to visually mark recommendations on chart
- Chart annotations show:
  - Buy/sell signals with colored markers
  - Entry, target, and stop-loss price levels
  - Professional styling with glow effects

### 4. Multi-Asset Support
- Dropdown selector for different trading instruments
- Smooth asset switching without app restart
- Asset-specific configuration (position sizes, volatility adjustments)

### 5. Real-time Data
- Live price updates via timer system
- Chart refreshing with new data
- Real-time P&L calculations
- Dynamic price change indicators

### 6. Professional UI
- Dark theme matching trading platforms
- Clean, intuitive layout
- Status indicators and logging
- Agent status panels (if applicable)
- Context-sensitive menus

---

## CRITICAL SUCCESS CRITERIA

### ✅ MUST WORK:
1. **Single, clean candlestick display** (most important)
2. SuperNova chat providing trading recommendations
3. Chart annotations when "Add to Chart" is clicked
4. Smooth asset switching via dropdown
5. Technical indicators overlaying properly
6. Real-time price updates without crashes

### ❌ NEVER ACCEPTABLE:
1. Duplicate or multiple candlestick sets
2. Chart rendering errors or visual glitches
3. Crashes during normal operation
4. Loss of SuperNova AI functionality
5. Broken asset switching

---

## DEVELOPMENT PRINCIPLES
1. **Preserve what works** - Never break existing functionality
2. **Minimal changes** - Only modify what's necessary
3. **Test thoroughly** - Verify each change before proceeding
4. **Backup first** - Always create backups before major changes
5. **User feedback** - Confirm changes with user before implementation

---

## TECHNICAL ARCHITECTURE
- **Frontend**: WPF .NET 8.0 Windows application with WebView2
- **Charting**: TradingView Lightweight Charts via WebView2 integration
- **AI Integration**: SuperNova system with Claude API
- **Real-time Updates**: Timer-based price simulation
- **Data Management**: OHLC price data structures

---

**END OF SPECIFICATION**
**DO NOT MODIFY THIS DOCUMENT WITHOUT USER APPROVAL**
