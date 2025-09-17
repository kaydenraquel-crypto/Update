import React from 'react'
import { Routes, Route, useLocation } from 'react-router-dom'
import Layout from './components/layout/Layout'
import Dashboard from './pages/Dashboard'
import Trading from './pages/Trading'
import NovaTrader from './pages/NovaTrader'
import PyTorchML from './pages/PyTorchML'
import Portfolio from './pages/Portfolio'
import Markets from './pages/Markets'
import Analytics from './pages/Analytics'
import NovaVault from './pages/NovaVault'
import Settings from './pages/Settings'
import Login from './pages/Login'
import Backtest from './pages/Backtest'
import { useAuthStore } from './stores/authStore'
import EmbedChart from './pages/EmbedChart'

function App() {
  const location = useLocation()
  const params = new URLSearchParams(location.search)
  const embed = params.get('embed')
  const { user, isAuthenticated } = useAuthStore()

  // If not authenticated, show login page
  if (!isAuthenticated) {
    return <Login />
  }

  // Lightweight embed mode (no chrome) for desktop app host
  if (embed === 'chart') {
    return <EmbedChart />
  }

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/trading" element={<Trading />} />
        <Route path="/nova-trader" element={<NovaTrader />} />
        <Route path="/pytorch" element={<PyTorchML />} />
        <Route path="/portfolio" element={<Portfolio />} />
        <Route path="/markets" element={<Markets />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/backtest" element={<Backtest />} />
        <Route path="/vault" element={<NovaVault />} />
        <Route path="/settings" element={<Settings />} />
        {/* Catch all route - redirect to dashboard */}
        <Route path="*" element={<Dashboard />} />
      </Routes>
    </Layout>
  )
}

export default App
