import React from 'react'
import { Menu, Bell, User, LogOut, Search } from 'lucide-react'
import { useAuthStore } from '@/stores/authStore'

interface HeaderProps {
  onToggleSidebar: () => void
}

const Header: React.FC<HeaderProps> = ({ onToggleSidebar }) => {
  const { user, logout } = useAuthStore()

  return (
    <header className="flex items-center justify-between h-16 px-4 bg-dark-800 border-b border-dark-700">
      {/* Left side */}
      <div className="flex items-center space-x-4">
        <button
          onClick={onToggleSidebar}
          className="text-gray-400 hover:text-white lg:hidden"
        >
          <Menu size={20} />
        </button>

        {/* Search */}
        <div className="relative hidden md:block">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search className="h-4 w-4 text-gray-400" />
          </div>
          <input
            type="text"
            placeholder="Search symbols..."
            className="block w-64 pl-10 pr-3 py-2 bg-dark-700 border border-dark-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent text-sm"
          />
        </div>
      </div>

      {/* Right side */}
      <div className="flex items-center space-x-4">
        {/* Market status */}
        <div className="hidden sm:flex items-center space-x-2 text-sm">
          <div className="w-2 h-2 bg-bullish-500 rounded-full animate-pulse"></div>
          <span className="text-gray-300">Markets Open</span>
        </div>

        {/* Notifications */}
        <button className="relative text-gray-400 hover:text-white">
          <Bell size={20} />
          <span className="absolute -top-1 -right-1 w-3 h-3 bg-bearish-500 rounded-full text-xs flex items-center justify-center text-white">
            3
          </span>
        </button>

        {/* User menu */}
        <div className="relative group">
          <button className="flex items-center space-x-2 text-gray-400 hover:text-white">
            <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center">
              <User size={16} />
            </div>
            <span className="hidden md:block text-sm font-medium text-white">
              {user?.name || 'User'}
            </span>
          </button>

          {/* Dropdown menu */}
          <div className="absolute right-0 mt-2 w-48 bg-dark-700 border border-dark-600 rounded-lg shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
            <div className="py-1">
              <div className="px-4 py-2 text-sm text-gray-300 border-b border-dark-600">
                <div className="font-medium">{user?.name}</div>
                <div className="text-gray-400">{user?.email}</div>
              </div>
              <button
                onClick={logout}
                className="flex items-center w-full px-4 py-2 text-sm text-gray-300 hover:bg-dark-600 hover:text-white"
              >
                <LogOut size={16} className="mr-2" />
                Sign out
              </button>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header