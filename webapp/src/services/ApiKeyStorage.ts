import CryptoJS from 'crypto-js'

interface ApiKey {
  id: string
  providerId: string
  name: string
  key: string
  description?: string
  createdAt: Date
  updatedAt: Date
}

interface EncryptedApiKey {
  id: string
  providerId: string
  name: string
  encryptedKey: string
  description?: string
  createdAt: string
  updatedAt: string
}

class ApiKeyStorage {
  private static instance: ApiKeyStorage
  private readonly storageKey = 'nova_vault_keys'
  private readonly encryptionKey: string

  constructor() {
    // Generate or retrieve encryption key from secure source
    this.encryptionKey = this.getOrCreateEncryptionKey()
  }

  static getInstance(): ApiKeyStorage {
    if (!ApiKeyStorage.instance) {
      ApiKeyStorage.instance = new ApiKeyStorage()
    }
    return ApiKeyStorage.instance
  }

  private getOrCreateEncryptionKey(): string {
    const keyStorageKey = 'nova_vault_master_key'
    let masterKey = localStorage.getItem(keyStorageKey)

    if (!masterKey) {
      // Generate a new master key
      masterKey = CryptoJS.lib.WordArray.random(256/8).toString()
      localStorage.setItem(keyStorageKey, masterKey)
    }

    return masterKey
  }

  private encrypt(text: string): string {
    return CryptoJS.AES.encrypt(text, this.encryptionKey).toString()
  }

  private decrypt(encryptedText: string): string {
    const bytes = CryptoJS.AES.decrypt(encryptedText, this.encryptionKey)
    return bytes.toString(CryptoJS.enc.Utf8)
  }

  private serializeKey(key: ApiKey): EncryptedApiKey {
    return {
      id: key.id,
      providerId: key.providerId,
      name: key.name,
      encryptedKey: this.encrypt(key.key),
      description: key.description,
      createdAt: key.createdAt.toISOString(),
      updatedAt: key.updatedAt.toISOString()
    }
  }

  private deserializeKey(encryptedKey: EncryptedApiKey): ApiKey {
    return {
      id: encryptedKey.id,
      providerId: encryptedKey.providerId,
      name: encryptedKey.name,
      key: this.decrypt(encryptedKey.encryptedKey),
      description: encryptedKey.description,
      createdAt: new Date(encryptedKey.createdAt),
      updatedAt: new Date(encryptedKey.updatedAt)
    }
  }

  // Save API key with encryption
  saveKey(key: ApiKey): void {
    try {
      const keys = this.getAllKeys()
      const existingIndex = keys.findIndex(k => k.id === key.id)

      if (existingIndex >= 0) {
        keys[existingIndex] = { ...key, updatedAt: new Date() }
      } else {
        keys.push(key)
      }

      const encryptedKeys = keys.map(k => this.serializeKey(k))
      localStorage.setItem(this.storageKey, JSON.stringify(encryptedKeys))

      console.log('🔐 API Key saved securely')
    } catch (error) {
      console.error('Failed to save API key:', error)
      throw new Error('Failed to save API key securely')
    }
  }

  // Get all API keys (decrypted)
  getAllKeys(): ApiKey[] {
    try {
      const encryptedData = localStorage.getItem(this.storageKey)
      if (!encryptedData) return []

      const encryptedKeys: EncryptedApiKey[] = JSON.parse(encryptedData)
      return encryptedKeys.map(k => this.deserializeKey(k))
    } catch (error) {
      console.error('Failed to load API keys:', error)
      return []
    }
  }

  // Get API key by ID
  getKeyById(id: string): ApiKey | null {
    const keys = this.getAllKeys()
    return keys.find(key => key.id === id) || null
  }

  // Get API keys by provider
  getKeysByProvider(providerId: string): ApiKey[] {
    const keys = this.getAllKeys()
    return keys.filter(key => key.providerId === providerId)
  }

  // Update API key
  updateKey(id: string, updates: Partial<Omit<ApiKey, 'id' | 'createdAt'>>): void {
    const keys = this.getAllKeys()
    const keyIndex = keys.findIndex(k => k.id === id)

    if (keyIndex === -1) {
      throw new Error('API key not found')
    }

    keys[keyIndex] = {
      ...keys[keyIndex],
      ...updates,
      updatedAt: new Date()
    }

    const encryptedKeys = keys.map(k => this.serializeKey(k))
    localStorage.setItem(this.storageKey, JSON.stringify(encryptedKeys))

    console.log('🔐 API Key updated securely')
  }

  // Delete API key
  deleteKey(id: string): void {
    try {
      const keys = this.getAllKeys()
      const filteredKeys = keys.filter(key => key.id !== id)

      const encryptedKeys = filteredKeys.map(k => this.serializeKey(k))
      localStorage.setItem(this.storageKey, JSON.stringify(encryptedKeys))

      console.log('🔐 API Key deleted securely')
    } catch (error) {
      console.error('Failed to delete API key:', error)
      throw new Error('Failed to delete API key')
    }
  }

  // Delete all keys for a provider
  deleteKeysByProvider(providerId: string): void {
    const keys = this.getAllKeys()
    const filteredKeys = keys.filter(key => key.providerId !== providerId)

    const encryptedKeys = filteredKeys.map(k => this.serializeKey(k))
    localStorage.setItem(this.storageKey, JSON.stringify(encryptedKeys))

    console.log(`🔐 All keys for provider ${providerId} deleted securely`)
  }

  // Export encrypted keys (for backup)
  exportKeys(): string {
    const encryptedData = localStorage.getItem(this.storageKey)
    return encryptedData || '[]'
  }

  // Import encrypted keys (from backup)
  importKeys(encryptedData: string): void {
    try {
      // Validate the data format
      const parsed = JSON.parse(encryptedData)
      if (!Array.isArray(parsed)) {
        throw new Error('Invalid backup format')
      }

      localStorage.setItem(this.storageKey, encryptedData)
      console.log('🔐 API Keys imported successfully')
    } catch (error) {
      console.error('Failed to import API keys:', error)
      throw new Error('Failed to import API keys')
    }
  }

  // Clear all stored keys (nuclear option)
  clearAllKeys(): void {
    localStorage.removeItem(this.storageKey)
    console.log('🔐 All API Keys cleared')
  }

  // Validate key format for a provider
  validateKeyFormat(providerId: string, key: string): boolean {
    const formatRules: Record<string, RegExp> = {
      'openai': /^sk-(proj-)?[a-zA-Z0-9]{48,}$/,
      'anthropic': /^sk-ant-[a-zA-Z0-9_-]+$/,
      'google-ai': /^AIza[a-zA-Z0-9_-]{35}$/,
      'groq': /^gsk_[a-zA-Z0-9]{52}$/,
      'alpha-vantage': /^[A-Z0-9]{16}$/,
      'finnhub': /^[a-zA-Z0-9]+$/,
      'polygon': /^[a-zA-Z0-9_]+$/,
      'binance': /^[a-zA-Z0-9]{64}$/,
      'coinbase': /^[a-zA-Z0-9]+$/,
      'newsapi': /^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/
    }

    const rule = formatRules[providerId]
    return rule ? rule.test(key) : true // If no rule, assume valid
  }

  // Get storage statistics
  getStorageStats(): {
    totalKeys: number
    providerCounts: Record<string, number>
    storageSize: number
    lastUpdated: Date | null
  } {
    const keys = this.getAllKeys()
    const providerCounts: Record<string, number> = {}

    keys.forEach(key => {
      providerCounts[key.providerId] = (providerCounts[key.providerId] || 0) + 1
    })

    const encryptedData = localStorage.getItem(this.storageKey) || ''
    const lastUpdated = keys.length > 0
      ? keys.reduce((latest, key) =>
          key.updatedAt > latest ? key.updatedAt : latest,
          keys[0].updatedAt
        )
      : null

    return {
      totalKeys: keys.length,
      providerCounts,
      storageSize: new Blob([encryptedData]).size,
      lastUpdated
    }
  }

  // Test encryption/decryption
  testEncryption(): boolean {
    try {
      const testData = 'test-api-key-12345'
      const encrypted = this.encrypt(testData)
      const decrypted = this.decrypt(encrypted)
      return decrypted === testData
    } catch {
      return false
    }
  }
}

export default ApiKeyStorage
export type { ApiKey }