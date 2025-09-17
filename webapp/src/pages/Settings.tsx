import React from 'react'
import { motion } from 'framer-motion'

const Settings: React.FC = () => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      <h1 className="text-3xl font-bold text-white">Settings</h1>
      <div className="card">
        <p className="text-gray-400">User settings and preferences coming soon...</p>
      </div>
    </motion.div>
  )
}

export default Settings