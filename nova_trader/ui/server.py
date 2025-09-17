"""
Nova Trader Web Server

FastAPI-based web server for Nova Trader UI.
Provides RESTful APIs and serves the modern web interface.
"""

import asyncio
from typing import List, Dict, Any
from pathlib import Path
import json

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

# Nova imports
from ..core.engine import get_nova_engine
from ..core.logger import get_logger


class NovaWebServer:
    """Nova Trader web server with WebSocket support."""

    def __init__(self, host: str = "localhost", port: int = 8000):
        self.host = host
        self.port = port
        self.app = FastAPI(
            title="Nova Trader",
            description="AI-Powered Algorithmic Trading Platform",
            version="0.1.0",
        )
        self.logger = get_logger("nova_web")
        self.nova_engine = get_nova_engine()
        self.active_connections: List[WebSocket] = []

        self._setup_middleware()
        self._setup_routes()
        self._setup_websocket()
        self._setup_lifespan()
        self._setup_static_files()

    def _setup_middleware(self) -> None:
        """Setup CORS and other middleware."""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def _setup_routes(self) -> None:
        """Setup API routes."""

        @self.app.get("/")
        async def root():
            """Serve the main Nova Trader interface."""
            static_dir = Path(__file__).parent / "static"
            index_file = static_dir / "index.html"
            if index_file.exists():
                return FileResponse(index_file)
            return HTMLResponse(self._get_default_html())

        @self.app.get("/api/status")
        async def get_status():
            return self.nova_engine.get_status()

        @self.app.get("/api/health")
        async def health_check():
            health = self.nova_engine.get_health_check()
            if not health.get("overall", False):
                raise HTTPException(status_code=503, detail="Service unhealthy")
            return health

        @self.app.post("/api/start")
        async def start_engine():
            if not await self.nova_engine.initialize():
                raise HTTPException(status_code=500, detail="Failed to initialize")
            if not await self.nova_engine.start():
                raise HTTPException(status_code=500, detail="Failed to start engine")
            await self._broadcast_status()
            return {"message": "Nova Trader started successfully"}

        @self.app.post("/api/stop")
        async def stop_engine():
            await self.nova_engine.stop()
            await self._broadcast_status()
            return {"message": "Nova Trader stopped"}

        @self.app.get("/api/config")
        async def get_config():
            cfg = self.nova_engine.config
            return {
                "environment": cfg.environment,
                "paper_trading": cfg.paper_trading,
                "max_position_size": cfg.max_position_size,
                "max_daily_loss": cfg.max_daily_loss,
                "risk_management": cfg.risk_management_enabled,
                "supernova_enabled": cfg.supernova_enabled,
                "novavault_enabled": cfg.novavault_enabled,
            }

        @self.app.get("/api/performance")
        async def get_performance():
            return self.nova_engine.performance_metrics

    def _setup_websocket(self) -> None:
        """Setup WebSocket for real-time updates."""

        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            await self._connect_websocket(websocket)
            try:
                while True:
                    data = await websocket.receive_text()
                    message = json.loads(data)
                    await self._handle_websocket_message(websocket, message)
            except WebSocketDisconnect:
                await self._disconnect_websocket(websocket)

    def _setup_static_files(self) -> None:
        """Setup static file serving."""
        static_dir = Path(__file__).parent / "static"
        if static_dir.exists():
            self.app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    def _setup_lifespan(self) -> None:
        """Register application startup/shutdown hooks."""

        @self.app.on_event("startup")
        async def _on_startup():
            self.logger.info("* Nova Web: startup event")

        @self.app.on_event("shutdown")
        async def _on_shutdown():
            self.logger.info("* Nova Web: shutdown event - closing connections and stopping engine")
            # Close websockets first
            for ws in self.active_connections.copy():
                try:
                    await ws.close()
                except Exception:
                    pass
                finally:
                    if ws in self.active_connections:
                        self.active_connections.remove(ws)
            # Then gracefully stop engine
            try:
                await self.nova_engine.stop()
            except Exception:
                pass

    async def _connect_websocket(self, websocket: WebSocket) -> None:
        """Handle new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.logger.info(f"* WebSocket client connected. Active: {len(self.active_connections)}")
        await websocket.send_text(json.dumps({
            "type": "status_update",
            "data": self.nova_engine.get_status(),
        }))

    async def _disconnect_websocket(self, websocket: WebSocket) -> None:
        """Handle WebSocket disconnection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        self.logger.info(f"* WebSocket client disconnected. Active: {len(self.active_connections)}")

    async def _handle_websocket_message(self, websocket: WebSocket, message: Dict[str, Any]) -> None:
        """Handle incoming WebSocket messages."""
        msg_type = message.get("type")
        if msg_type == "get_status":
            await websocket.send_text(json.dumps({
                "type": "status_update",
                "data": self.nova_engine.get_status(),
            }))
        elif msg_type == "ping":
            await websocket.send_text(json.dumps({
                "type": "pong",
                "timestamp": message.get("timestamp"),
            }))

    async def _broadcast_status(self) -> None:
        """Broadcast status update to all connected clients."""
        if not self.active_connections:
            return
        message = json.dumps({
            "type": "status_update",
            "data": self.nova_engine.get_status(),
        })
        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message)
            except Exception:
                # Remove broken connections
                if connection in self.active_connections:
                    self.active_connections.remove(connection)

    def _get_default_html(self) -> str:
        """Get default HTML when static files are not available."""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Nova Trader</title>
  <style>
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background: linear-gradient(135deg, #1a1a2e, #16213e); color: #e6edf3; min-height: 100vh; }
    .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
    .header { text-align: center; padding: 40px 0; }
    .logo { font-size: 3em; font-weight: bold; background: linear-gradient(45deg, #00d4ff, #0099ff); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 10px; }
    .subtitle { font-size: 1.2em; color: #8b949e; margin-bottom: 40px; }
    .status-card { background: rgba(33, 38, 45, 0.8); border-radius: 12px; padding: 30px; margin: 20px 0; border: 1px solid #30363d; }
    .status-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-top: 20px; }
    .status-item { background: rgba(13, 17, 23, 0.6); padding: 20px; border-radius: 8px; border: 1px solid #21262d; }
    .status-label { font-weight: bold; color: #f0f6fc; margin-bottom: 8px; }
    .status-value { color: #7c3aed; font-family: 'Courier New', monospace; }
    .btn { background: linear-gradient(45deg, #0969da, #0550ae); color: white; border: none; padding: 12px 24px; border-radius: 6px; cursor: pointer; font-size: 16px; margin: 10px; transition: all 0.3s ease; }
    .btn:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(9, 105, 218, 0.3); }
    .btn:disabled { opacity: 0.5; cursor: not-allowed; }
    .loading { display: inline-block; width: 20px; height: 20px; border: 2px solid #30363d; border-radius: 50%; border-top-color: #0969da; animation: spin 1s ease-in-out infinite; margin-left: 10px; }
    @keyframes spin { to { transform: rotate(360deg);} }
  </style>
  </head>
  <body>
    <div class="container">
      <div class="header">
        <div class="logo">NOVA TRADER</div>
        <div class="subtitle">AI-Powered Algorithmic Trading Platform</div>
      </div>
      <div class="status-card">
        <h2>System Status</h2>
        <div id="status-content">Loading...</div>
        <div style="text-align: center; margin-top: 30px;">
          <button class="btn" onclick="startEngine()" id="start-btn">Start Engine</button>
          <button class="btn" onclick="stopEngine()" id="stop-btn">Stop Engine</button>
          <button class="btn" onclick="refreshStatus()">Refresh Status</button>
        </div>
      </div>
    </div>
    <script>
      let ws = null;
      function connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
        ws.onmessage = function(event) {
          const message = JSON.parse(event.data);
          if (message.type === 'status_update') { updateStatus(message.data); }
        };
        ws.onclose = function() { setTimeout(connectWebSocket, 3000); };
      }
      function updateStatus(status) {
        const content = document.getElementById('status-content');
        const isRunning = status.engine_status === 'running';
        content.innerHTML = `
          <div class="status-grid">
            <div class="status-item"><div class="status-label">Engine Status</div><div class="status-value">${status.engine_status}</div></div>
            <div class="status-item"><div class="status-label">Environment</div><div class="status-value">${status.config?.environment || 'N/A'}</div></div>
            <div class="status-item"><div class="status-label">Trading Mode</div><div class="status-value">${status.config?.paper_trading ? 'PAPER' : 'LIVE'}</div></div>
            <div class="status-item"><div class="status-label">Start Time</div><div class="status-value">${status.start_time ? new Date(status.start_time).toLocaleString() : 'Not started'}</div></div>
          </div>
          <h3>Components</h3>
          <div class="status-grid">
            ${Object.entries(status.components || {}).map(([name, s]) => `
              <div class="status-item"><div class="status-label">${name.charAt(0).toUpperCase() + name.slice(1)}</div><div class="status-value">${s}</div></div>
            `).join('')}
          </div>`;
        document.getElementById('start-btn').disabled = isRunning;
        document.getElementById('stop-btn').disabled = !isRunning;
      }
      async function startEngine() {
        const btn = document.getElementById('start-btn');
        btn.innerHTML = 'Starting...<span class="loading"></span>';
        btn.disabled = true;
        try { const r = await fetch('/api/start', { method: 'POST' }); if (!r.ok) throw new Error('Failed to start'); }
        catch (e) { alert('Failed to start engine: ' + e.message); btn.innerHTML = 'Start Engine'; btn.disabled = false; }
      }
      async function stopEngine() {
        const btn = document.getElementById('stop-btn');
        btn.innerHTML = 'Stopping...<span class="loading"></span>';
        btn.disabled = true;
        try { const r = await fetch('/api/stop', { method: 'POST' }); if (!r.ok) throw new Error('Failed to stop'); }
        catch (e) { alert('Failed to stop engine: ' + e.message); }
      }
      async function refreshStatus() {
        try { const r = await fetch('/api/status'); const s = await r.json(); updateStatus(s); }
        catch (e) { console.error('Failed to fetch status:', e); }
      }
      connectWebSocket();
      refreshStatus();
      setInterval(refreshStatus, 5000);
    </script>
  </body>
  </html>
        """

    async def start_server(self) -> None:
        """Start the Nova Trader web server."""
        self.logger.info(f"* Starting Nova Trader Web Server on {self.host}:{self.port}")
        asyncio.create_task(self._status_broadcaster())
        config = uvicorn.Config(
            self.app,
            host=self.host,
            port=self.port,
            log_level="info",
            access_log=False,
        )
        server = uvicorn.Server(config)
        await server.serve()

    async def _status_broadcaster(self) -> None:
        """Periodically broadcast status updates to connected clients."""
        while True:
            try:
                await asyncio.sleep(30)
                if self.active_connections:
                    await self._broadcast_status()
            except Exception as e:
                self.logger.error(f"* Error in status broadcaster: {e}")


# Global web server instance
_nova_web_server = None


def get_nova_web_server(host: str = "localhost", port: int = 8000) -> NovaWebServer:
    """Get the global Nova Web Server instance."""
    global _nova_web_server
    if _nova_web_server is None:
        _nova_web_server = NovaWebServer(host, port)
    return _nova_web_server

