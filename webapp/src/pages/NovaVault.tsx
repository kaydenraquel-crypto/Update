import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import {
  Plus,
  Search,
  Eye,
  EyeOff,
  Copy,
  Edit3,
  Trash2,
  ExternalLink,
  Shield,
  Key,
  Filter,
  Globe,
  Brain,
  TrendingUp,
  Coins,
  Newspaper,
  Cloud,
  DollarSign,
  CheckCircle,
  AlertCircle
} from 'lucide-react'
import ApiKeyStorage, { ApiKey } from '../services/ApiKeyStorage'

interface Provider {
  id: string
  name: string
  icon: string
  category: 'LLM' | 'Financial Data' | 'Trading' | 'Crypto' | 'News' | 'Cloud Services'
  description: string
  website: string
  apiUrl?: string
  keyFormat: string
  pricing: 'Free' | 'Freemium' | 'Paid'
  pricingColor: string
  featured?: boolean
}

const NovaVault: React.FC = () => {
  const [selectedProvider, setSelectedProvider] = useState<Provider | null>(null)
  const [selectedKey, setSelectedKey] = useState<ApiKey | null>(null)
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [categoryFilter, setCategoryFilter] = useState<string>('All Categories')
  const [showKey, setShowKey] = useState(false)
  const [showAddModal, setShowAddModal] = useState(false)
  const [showEditModal, setShowEditModal] = useState(false)
  const [newKeyForm, setNewKeyForm] = useState({ name: '', key: '', description: '' })
  const [notification, setNotification] = useState<{ type: 'success' | 'error', message: string } | null>(null)

  const storage = ApiKeyStorage.getInstance()

  // Load API keys on component mount
  useEffect(() => {
    try {
      const keys = storage.getAllKeys()
      setApiKeys(keys)
    } catch (error) {
      console.error('Failed to load API keys:', error)
      setNotification({ type: 'error', message: 'Failed to load API keys' })
    }
  }, [])

  // Clear notification after 3 seconds
  useEffect(() => {
    if (notification) {
      const timer = setTimeout(() => setNotification(null), 3000)
      return () => clearTimeout(timer)
    }
  }, [notification])

  const providers: Provider[] = [
    // LLM Providers
    {
      id: 'openai',
      name: 'OpenAI',
      icon: '🤖',
      category: 'LLM',
      description: 'Leading AI language models including GPT-4, ChatGPT, and DALL-E',
      website: 'https://platform.openai.com',
      apiUrl: 'https://api.openai.com/v1',
      keyFormat: 'sk-proj-... (starts with sk-proj- or sk-)',
      pricing: 'Paid',
      pricingColor: '#ef4444',
      featured: true
    },
    {
      id: 'anthropic',
      name: 'Anthropic Claude',
      icon: '🧠',
      category: 'LLM',
      description: 'Advanced AI assistant with superior reasoning and safety features',
      website: 'https://console.anthropic.com',
      apiUrl: 'https://api.anthropic.com/v1',
      keyFormat: 'sk-ant-... (starts with sk-ant-)',
      pricing: 'Paid',
      pricingColor: '#ef4444',
      featured: true
    },
    {
      id: 'google-ai',
      name: 'Google AI Studio',
      icon: '🌈',
      category: 'LLM',
      description: 'Gemini AI models with multimodal capabilities',
      website: 'https://aistudio.google.com',
      apiUrl: 'https://generativelanguage.googleapis.com/v1',
      keyFormat: 'AIza... (starts with AIza)',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },
    {
      id: 'groq',
      name: 'Groq',
      icon: '⚡',
      category: 'LLM',
      description: 'Ultra-fast LLM inference with lightning speed',
      website: 'https://console.groq.com',
      apiUrl: 'https://api.groq.com/openai/v1',
      keyFormat: 'gsk_... (starts with gsk_)',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },

    // Financial Data Providers
    {
      id: 'alpha-vantage',
      name: 'Alpha Vantage',
      icon: '📈',
      category: 'Financial Data',
      description: 'Real-time and historical stock market data, forex, and crypto',
      website: 'https://www.alphavantage.co',
      apiUrl: 'https://www.alphavantage.co/query',
      keyFormat: 'Alphanumeric string (16 characters)',
      pricing: 'Freemium',
      pricingColor: '#f59e0b',
      featured: true
    },
    {
      id: 'finnhub',
      name: 'Finnhub',
      icon: '📊',
      category: 'Financial Data',
      description: 'Comprehensive financial data including stocks, forex, and crypto',
      website: 'https://finnhub.io',
      apiUrl: 'https://finnhub.io/api/v1',
      keyFormat: 'Alphanumeric string',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },
    {
      id: 'polygon',
      name: 'Polygon.io',
      icon: '🔺',
      category: 'Financial Data',
      description: 'Real-time and historical market data for stocks, options, forex',
      website: 'https://polygon.io',
      apiUrl: 'https://api.polygon.io',
      keyFormat: 'Alphanumeric API key',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },
    {
      id: 'yahoo-finance',
      name: 'Yahoo Finance',
      icon: '🌐',
      category: 'Financial Data',
      description: 'Free financial data and market information',
      website: 'https://finance.yahoo.com',
      keyFormat: 'No API key required',
      pricing: 'Free',
      pricingColor: '#10b981'
    },

    // Trading Platforms
    {
      id: 'alpaca',
      name: 'Alpaca Trading',
      icon: '🦙',
      category: 'Trading',
      description: 'Commission-free trading API for stocks and crypto',
      website: 'https://alpaca.markets',
      apiUrl: 'https://paper-api.alpaca.markets/v2',
      keyFormat: 'Key ID and Secret Key pair',
      pricing: 'Free',
      pricingColor: '#10b981',
      featured: true
    },
    {
      id: 'interactive-brokers',
      name: 'Interactive Brokers',
      icon: '📱',
      category: 'Trading',
      description: 'Professional trading platform with global market access',
      website: 'https://www.interactivebrokers.com',
      keyFormat: 'Username and password authentication',
      pricing: 'Paid',
      pricingColor: '#ef4444'
    },

    // Crypto Providers
    {
      id: 'coinbase',
      name: 'Coinbase Pro',
      icon: '₿',
      category: 'Crypto',
      description: 'Professional cryptocurrency trading platform',
      website: 'https://pro.coinbase.com',
      apiUrl: 'https://api.pro.coinbase.com',
      keyFormat: 'API Key + Secret + Passphrase',
      pricing: 'Free',
      pricingColor: '#10b981'
    },
    {
      id: 'binance',
      name: 'Binance',
      icon: '🟡',
      category: 'Crypto',
      description: 'World\'s largest cryptocurrency exchange',
      website: 'https://www.binance.com',
      apiUrl: 'https://api.binance.com/api/v3',
      keyFormat: 'API Key + Secret Key',
      pricing: 'Free',
      pricingColor: '#10b981',
      featured: true
    },
    {
      id: 'coingecko',
      name: 'CoinGecko',
      icon: '🦎',
      category: 'Crypto',
      description: 'Comprehensive cryptocurrency data and analytics',
      website: 'https://www.coingecko.com',
      apiUrl: 'https://api.coingecko.com/api/v3',
      keyFormat: 'API key for Pro plans',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },

    // News Providers
    {
      id: 'newsapi',
      name: 'NewsAPI',
      icon: '📰',
      category: 'News',
      description: 'Live news headlines and articles from thousands of sources',
      website: 'https://newsapi.org',
      apiUrl: 'https://newsapi.org/v2',
      keyFormat: 'UUID format API key',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },
    {
      id: 'marketaux',
      name: 'MarketAux',
      icon: '📈',
      category: 'News',
      description: 'Financial news and market sentiment analysis',
      website: 'https://marketaux.com',
      apiUrl: 'https://api.marketaux.com/v1',
      keyFormat: 'Token-based authentication',
      pricing: 'Freemium',
      pricingColor: '#f59e0b'
    },

    // Cloud Services
    {
      id: 'aws',
      name: 'Amazon Web Services',
      icon: '☁️',
      category: 'Cloud Services',
      description: 'Comprehensive cloud computing platform and services',
      website: 'https://aws.amazon.com',
      keyFormat: 'Access Key ID + Secret Access Key',
      pricing: 'Paid',
      pricingColor: '#ef4444'
    },
    {
      id: 'azure',
      name: 'Microsoft Azure',
      icon: '🔷',
      category: 'Cloud Services',
      description: 'Microsoft\'s cloud computing platform and services',
      website: 'https://azure.microsoft.com',
      keyFormat: 'Subscription Key or Service Principal',
      pricing: 'Paid',
      pricingColor: '#ef4444'
    }
  ]

  const filteredProviders = providers.filter(provider => {
    const matchesSearch = provider.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         provider.description.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCategory = categoryFilter === 'All Categories' || provider.category === categoryFilter
    return matchesSearch && matchesCategory
  })

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case 'LLM': return <Brain className="h-4 w-4" />
      case 'Financial Data': return <TrendingUp className="h-4 w-4" />
      case 'Trading': return <DollarSign className="h-4 w-4" />
      case 'Crypto': return <Coins className="h-4 w-4" />
      case 'News': return <Newspaper className="h-4 w-4" />
      case 'Cloud Services': return <Cloud className="h-4 w-4" />
      default: return <Globe className="h-4 w-4" />
    }
  }

  const getProviderKeys = (providerId: string) => {
    return storage.getKeysByProvider(providerId)
  }

  const handleAddKey = () => {
    if (!selectedProvider || !newKeyForm.key || !newKeyForm.name) return

    try {
      // Validate key format
      if (!storage.validateKeyFormat(selectedProvider.id, newKeyForm.key)) {
        setNotification({
          type: 'error',
          message: `Invalid key format for ${selectedProvider.name}. Expected: ${selectedProvider.keyFormat}`
        })
        return
      }

      const newKey: ApiKey = {
        id: Date.now().toString(),
        providerId: selectedProvider.id,
        name: newKeyForm.name,
        key: newKeyForm.key,
        description: newKeyForm.description,
        createdAt: new Date(),
        updatedAt: new Date()
      }

      storage.saveKey(newKey)
      setApiKeys(storage.getAllKeys())
      setNewKeyForm({ name: '', key: '', description: '' })
      setShowAddModal(false)
      setSelectedKey(newKey)
      setNotification({ type: 'success', message: 'API key added successfully' })
    } catch (error) {
      console.error('Failed to add API key:', error)
      setNotification({ type: 'error', message: 'Failed to add API key' })
    }
  }

  const handleDeleteKey = (keyId: string) => {
    try {
      storage.deleteKey(keyId)
      setApiKeys(storage.getAllKeys())
      if (selectedKey?.id === keyId) {
        setSelectedKey(null)
      }
      setNotification({ type: 'success', message: 'API key deleted successfully' })
    } catch (error) {
      console.error('Failed to delete API key:', error)
      setNotification({ type: 'error', message: 'Failed to delete API key' })
    }
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text).then(() => {
      setNotification({ type: 'success', message: 'API key copied to clipboard' })
    }).catch(() => {
      setNotification({ type: 'error', message: 'Failed to copy to clipboard' })
    })
  }

  const maskKey = (key: string) => {
    if (key.length <= 8) return '••••••••'
    return key.substring(0, 4) + '••••••••' + key.substring(key.length - 4)
  }

  return (
    <div className="flex h-screen bg-dark-800 relative">
      {/* Notification */}
      {notification && (
        <motion.div
          initial={{ opacity: 0, y: -50 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -50 }}
          className={`fixed top-4 right-4 z-50 px-6 py-3 rounded-lg shadow-lg ${
            notification.type === 'success'
              ? 'bg-bullish-600 text-white'
              : 'bg-bearish-600 text-white'
          }`}
        >
          <div className="flex items-center space-x-2">
            {notification.type === 'success' ? (
              <CheckCircle className="h-4 w-4" />
            ) : (
              <AlertCircle className="h-4 w-4" />
            )}
            <span>{notification.message}</span>
          </div>
        </motion.div>
      )}
      {/* Left Panel - Providers */}
      <div className="w-80 bg-dark-900 border-r border-dark-600 flex flex-col">
        {/* Header */}
        <div className="p-6 border-b border-dark-600">
          <div className="flex items-center space-x-2 mb-4">
            <span className="text-2xl font-bold text-primary-400">Nova</span>
            <span className="text-2xl font-bold text-purple-400">Vault</span>
          </div>
          <p className="text-sm text-bullish-400 flex items-center">
            <Shield className="h-4 w-4 mr-1" />
            Secure API Key Manager
          </p>
        </div>

        {/* Add Key Button */}
        <div className="p-4">
          <button
            onClick={() => setShowAddModal(true)}
            className="w-full bg-primary-600 hover:bg-primary-700 text-white px-4 py-3 rounded-lg font-medium flex items-center justify-center space-x-2 transition-colors"
          >
            <Plus className="h-4 w-4" />
            <span>Add New Key</span>
          </button>
        </div>

        {/* Search and Filter */}
        <div className="px-4 space-y-3">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search providers..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-dark-800 border border-dark-600 rounded-lg pl-10 pr-4 py-2 text-white placeholder-gray-400 focus:border-primary-500 focus:outline-none"
            />
          </div>

          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="w-full bg-dark-800 border border-dark-600 rounded-lg px-3 py-2 text-white focus:border-primary-500 focus:outline-none"
          >
            <option>All Categories</option>
            <option>LLM</option>
            <option>Financial Data</option>
            <option>Trading</option>
            <option>Crypto</option>
            <option>News</option>
            <option>Cloud Services</option>
          </select>
        </div>

        {/* Providers List */}
        <div className="flex-1 overflow-y-auto p-4 space-y-2">
          <h3 className="text-sm font-medium text-gray-400 mb-3">Available Providers</h3>
          {filteredProviders.map((provider) => {
            const providerKeys = getProviderKeys(provider.id)
            return (
              <div
                key={provider.id}
                onClick={() => {
                  setSelectedProvider(provider)
                  setSelectedKey(providerKeys[0] || null)
                }}
                className={`p-3 rounded-lg border cursor-pointer transition-all ${
                  selectedProvider?.id === provider.id
                    ? 'bg-primary-600/20 border-primary-500'
                    : 'bg-dark-800 border-dark-600 hover:border-dark-500'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <span className="text-2xl">{provider.icon}</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2">
                      <span className="text-white font-medium truncate">{provider.name}</span>
                      {provider.featured && (
                        <span className="bg-bullish-600 text-white text-xs px-1.5 py-0.5 rounded">★</span>
                      )}
                    </div>
                    <div className="flex items-center space-x-2 mt-1">
                      {getCategoryIcon(provider.category)}
                      <span className="text-xs text-gray-400">{provider.category}</span>
                      {providerKeys.length > 0 && (
                        <div className="flex items-center space-x-1">
                          <CheckCircle className="h-3 w-3 text-bullish-400" />
                          <span className="text-xs text-bullish-400">{providerKeys.length}</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Right Panel - Details */}
      <div className="flex-1 flex flex-col">
        {selectedProvider ? (
          <div className="flex-1 overflow-y-auto p-8">
            {/* Provider Header */}
            <div className="flex items-start justify-between mb-6">
              <div className="flex items-center space-x-4">
                <span className="text-4xl">{selectedProvider.icon}</span>
                <div>
                  <h1 className="text-2xl font-bold text-white">{selectedProvider.name}</h1>
                  <p className="text-gray-400 mt-1">{selectedProvider.description}</p>
                </div>
              </div>
              <div className="flex items-center space-x-3">
                <button
                  onClick={() => window.open(selectedProvider.website, '_blank')}
                  className="bg-bullish-600 hover:bg-bullish-700 text-white px-4 py-2 rounded-lg flex items-center space-x-2"
                >
                  <Globe className="h-4 w-4" />
                  <span>Get API Key</span>
                </button>
                <button
                  onClick={() => setShowAddModal(true)}
                  className="bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-lg flex items-center space-x-2"
                >
                  <Plus className="h-4 w-4" />
                  <span>Add Key</span>
                </button>
              </div>
            </div>

            {/* Badges */}
            <div className="flex items-center space-x-3 mb-6">
              <span className="bg-dark-700 text-gray-300 px-3 py-1 rounded-full text-sm flex items-center space-x-1">
                {getCategoryIcon(selectedProvider.category)}
                <span>{selectedProvider.category}</span>
              </span>
              <span
                className="px-3 py-1 rounded-full text-sm font-medium text-white"
                style={{ backgroundColor: selectedProvider.pricingColor }}
              >
                {selectedProvider.pricing}
              </span>
            </div>

            {/* API Key Section */}
            {selectedKey ? (
              <div className="bg-dark-800 rounded-lg p-6 mb-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-medium text-white">API Key</h3>
                  <span className="text-xs text-bullish-400 flex items-center">
                    <Shield className="h-3 w-3 mr-1" />
                    Encrypted
                  </span>
                </div>

                <div className="bg-dark-900 rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <code className="text-gray-300 font-mono">
                      {showKey ? selectedKey.key : maskKey(selectedKey.key)}
                    </code>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => copyToClipboard(selectedKey.key)}
                        className="bg-primary-600 hover:bg-primary-700 text-white p-2 rounded"
                      >
                        <Copy className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => setShowKey(!showKey)}
                        className="bg-gray-600 hover:bg-gray-700 text-white p-2 rounded"
                      >
                        {showKey ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                      <button
                        onClick={() => setShowEditModal(true)}
                        className="bg-gray-600 hover:bg-gray-700 text-white p-2 rounded"
                      >
                        <Edit3 className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDeleteKey(selectedKey.id)}
                        className="bg-bearish-600 hover:bg-bearish-700 text-white p-2 rounded"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-dark-800 rounded-lg p-6 mb-6 text-center">
                <Key className="h-12 w-12 text-gray-500 mx-auto mb-3" />
                <p className="text-gray-400">No API key configured for this provider</p>
                <button
                  onClick={() => setShowAddModal(true)}
                  className="mt-3 bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-lg"
                >
                  Add API Key
                </button>
              </div>
            )}

            {/* Provider Info */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {selectedProvider.apiUrl && (
                <div className="bg-dark-800 rounded-lg p-6">
                  <h3 className="text-lg font-medium text-white mb-3">API Endpoint</h3>
                  <code className="text-primary-400 break-all">{selectedProvider.apiUrl}</code>
                </div>
              )}

              <div className="bg-dark-800 rounded-lg p-6">
                <h3 className="text-lg font-medium text-white mb-3">Key Format</h3>
                <p className="text-bullish-400 text-sm">{selectedProvider.keyFormat}</p>
              </div>

              <div className="bg-dark-800 rounded-lg p-6">
                <h3 className="text-lg font-medium text-white mb-3">Official Website</h3>
                <button
                  onClick={() => window.open(selectedProvider.website, '_blank')}
                  className="text-primary-400 underline flex items-center space-x-1"
                >
                  <span>{selectedProvider.website}</span>
                  <ExternalLink className="h-4 w-4" />
                </button>
              </div>

              {selectedKey && (
                <div className="bg-dark-800 rounded-lg p-6">
                  <h3 className="text-lg font-medium text-white mb-3">Key Information</h3>
                  <div className="space-y-2 text-sm text-gray-400">
                    <p>Created: {selectedKey.createdAt.toLocaleDateString()}</p>
                    <p>Updated: {selectedKey.updatedAt.toLocaleDateString()}</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <div className="text-center">
              <Key className="h-16 w-16 text-gray-500 mx-auto mb-4" />
              <h2 className="text-xl font-medium text-white mb-2">Select a provider to get started</h2>
              <p className="text-gray-400">Choose from 30+ supported API providers</p>
            </div>
          </div>
        )}
      </div>

      {/* Add Key Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-dark-800 rounded-lg p-6 w-full max-w-md">
            <h2 className="text-xl font-bold text-white mb-4">
              Add API Key {selectedProvider && `for ${selectedProvider.name}`}
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Key Name</label>
                <input
                  type="text"
                  value={newKeyForm.name}
                  onChange={(e) => setNewKeyForm({ ...newKeyForm, name: e.target.value })}
                  className="w-full bg-dark-900 border border-dark-600 rounded-lg px-3 py-2 text-white"
                  placeholder="My API Key"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">API Key</label>
                <input
                  type="password"
                  value={newKeyForm.key}
                  onChange={(e) => setNewKeyForm({ ...newKeyForm, key: e.target.value })}
                  className="w-full bg-dark-900 border border-dark-600 rounded-lg px-3 py-2 text-white font-mono"
                  placeholder="Enter your API key"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">Description (Optional)</label>
                <textarea
                  value={newKeyForm.description}
                  onChange={(e) => setNewKeyForm({ ...newKeyForm, description: e.target.value })}
                  className="w-full bg-dark-900 border border-dark-600 rounded-lg px-3 py-2 text-white h-20 resize-none"
                  placeholder="Optional description"
                />
              </div>
            </div>
            <div className="flex space-x-3 mt-6">
              <button
                onClick={() => setShowAddModal(false)}
                className="flex-1 bg-gray-600 hover:bg-gray-700 text-white py-2 rounded-lg"
              >
                Cancel
              </button>
              <button
                onClick={handleAddKey}
                className="flex-1 bg-primary-600 hover:bg-primary-700 text-white py-2 rounded-lg"
              >
                Add Key
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default NovaVault