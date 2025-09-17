# NovaSignal Desktop API Documentation

## Overview

The NovaSignal Desktop API provides comprehensive access to the platform's trading, analysis, and market data capabilities. This RESTful API is built with FastAPI and includes WebSocket support for real-time data streaming.

## Base URLs

- **Nova Trader Service**: `http://localhost:8000`
- **SuperNova Bridge**: `http://localhost:8001`
- **ML Predictor Service**: `http://localhost:8002`

## Authentication

Most endpoints are currently open for development. Production deployments may require API key authentication via the `X-API-Key` header.

## Quick Start

### 1. Health Check

Verify the service is running:

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-09-15T10:00:00Z",
  "version": "1.0.0",
  "components": {
    "nova_engine": "healthy",
    "supernova_ai": "healthy"
  }
}
```

### 2. Get Market Data

Retrieve current market data for a symbol:

```bash
curl http://localhost:8000/api/market-data/AAPL
```

Response:
```json
{
  "symbol": "AAPL",
  "price": 150.25,
  "change": 2.50,
  "change_percent": 1.69,
  "volume": 1000000,
  "high": 152.00,
  "low": 148.50,
  "timestamp": "2025-09-15T10:00:00Z"
}
```

### 3. Get AI Trading Recommendation

Request a trading recommendation from SuperNova AI:

```bash
curl -X POST http://localhost:8001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Should I buy AAPL?",
    "portfolio_value": 10000
  }'
```

Response:
```json
{
  "action": "BUY",
  "confidence": 0.85,
  "symbol": "AAPL",
  "asset_class": "stocks",
  "entry_price": 150.0,
  "target_price": 165.0,
  "stop_loss": 140.0,
  "position_size_percent": 5.0,
  "probability_of_success": 0.7,
  "expected_return": 10.0,
  "max_drawdown_risk": 15.0,
  "holding_period": "3-6 months",
  "rationale": "Strong quarterly earnings and positive market sentiment",
  "key_factors": ["Strong earnings", "Market momentum", "Technical indicators"],
  "risk_warnings": ["Market volatility", "Sector rotation risk"],
  "market_context": "Bull market with strong tech sector performance",
  "timestamp": "2025-09-15T10:00:00Z",
  "analysis_duration_ms": 1500,
  "source": "supernova_enhanced"
}
```

## WebSocket API

### Connection

Connect to the WebSocket endpoint for real-time data:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = function(event) {
  console.log('Connected to NovaSignal WebSocket');

  // Subscribe to market data
  ws.send(JSON.stringify({
    type: 'subscribe',
    channel: 'market_data',
    symbols: ['AAPL', 'GOOGL', 'MSFT']
  }));
};

ws.onmessage = function(event) {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

### Message Types

#### Subscribe to Market Data
```json
{
  "type": "subscribe",
  "channel": "market_data",
  "symbols": ["AAPL", "GOOGL"]
}
```

#### Market Data Update
```json
{
  "type": "market_data",
  "symbol": "AAPL",
  "price": 150.25,
  "change": 2.50,
  "volume": 1000000,
  "timestamp": "2025-09-15T10:00:00Z"
}
```

#### Portfolio Update
```json
{
  "type": "portfolio_update",
  "total_value": 10250.0,
  "day_change": 250.0,
  "day_change_percent": 2.5,
  "timestamp": "2025-09-15T10:00:00Z"
}
```

## Error Handling

The API uses standard HTTP status codes and returns error details in JSON format:

```json
{
  "error": "Invalid symbol",
  "message": "Symbol 'INVALID' not found",
  "code": 404,
  "timestamp": "2025-09-15T10:00:00Z"
}
```

Common status codes:
- `200` - Success
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting

Current rate limits (may vary by endpoint):
- Market data: 100 requests/minute
- AI analysis: 10 requests/minute
- WebSocket connections: 5 concurrent per IP

## Services Overview

### 1. Nova Trader (Port 8000)

Main trading engine service providing:
- Market data access
- Portfolio management
- Order execution
- WebSocket streaming

### 2. SuperNova Bridge (Port 8001)

AI analysis service providing:
- Trading recommendations
- Market analysis
- Risk assessment
- Multiple AI model integration

### 3. ML Predictor (Port 8002)

Machine learning service providing:
- Price predictions
- Technical indicators
- Pattern recognition
- Market sentiment analysis

## SDK and Libraries

### Python Client

```python
import aiohttp
import asyncio

class NovaSignalClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    async def get_market_data(self, symbol):
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/api/market-data/{symbol}") as response:
                return await response.json()

    async def get_analysis(self, query, portfolio_value=10000):
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url.replace('8000', '8001')}/api/analyze",
                                  json={"query": query, "portfolio_value": portfolio_value}) as response:
                return await response.json()

# Usage
client = NovaSignalClient()
market_data = await client.get_market_data("AAPL")
analysis = await client.get_analysis("Should I buy AAPL?")
```

### JavaScript Client

```javascript
class NovaSignalClient {
  constructor(baseUrl = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  async getMarketData(symbol) {
    const response = await fetch(`${this.baseUrl}/api/market-data/${symbol}`);
    return response.json();
  }

  async getAnalysis(query, portfolioValue = 10000) {
    const response = await fetch(`${this.baseUrl.replace('8000', '8001')}/api/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, portfolio_value: portfolioValue })
    });
    return response.json();
  }

  connectWebSocket() {
    return new WebSocket(`${this.baseUrl.replace('http', 'ws')}/ws`);
  }
}

// Usage
const client = new NovaSignalClient();
const marketData = await client.getMarketData('AAPL');
const analysis = await client.getAnalysis('Should I buy AAPL?');
```

## Testing

Use the provided test scripts to verify API functionality:

```bash
# Run API integration tests
python run_tests.py --integration --api

# Test specific endpoints
python -m pytest tests/integration/test_api_endpoints.py -v

# Load testing
python tests/load_test.py --endpoint /api/analyze --concurrent 10
```

## OpenAPI Specification

Full OpenAPI 3.0 specification is available at:
- YAML: `docs/api/openapi.yaml`
- Interactive docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Support

For API support and questions:
- GitHub Issues: [NovaSignal Issues](https://github.com/novasignal/issues)
- Documentation: `docs/`
- Examples: `examples/api/`