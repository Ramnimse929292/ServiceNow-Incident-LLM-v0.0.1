import { Link, useLocation } from 'react-router-dom'
import { LayoutDashboard, Search, Upload, Bot, TrendingUp, MessageSquare } from 'lucide-react'

const Layout = ({ children }) => {
  const location = useLocation()
  
  const navItems = [
    { path: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/analytics', icon: TrendingUp, label: 'Analytics' },
    { path: '/ask-ai', icon: MessageSquare, label: 'Ask AI' },
    { path: '/upload-sop', icon: Upload, label: 'Upload SOP' },
  ]
  
  return (
    <div className="min-h-screen bg-gray-900">
      {/* Header */}
      <header className="gradient-bg shadow-lg sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Bot className="w-8 h-8" />
              <h1 className="text-2xl font-bold">ServiceNow AI Assistant</h1>
            </div>
            <nav className="flex space-x-6">
              {navItems.map((item) => {
                const Icon = item.icon
                const isActive = location.pathname === item.path
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-all ${
                      isActive
                        ? 'bg-white/20 font-semibold'
                        : 'hover:bg-white/10'
                    }`}
                  >
                    <Icon className="w-5 h-5" />
                    <span>{item.label}</span>
                  </Link>
                )
              })}
            </nav>
          </div>
        </div>
      </header>
      
      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {children}
      </main>
    </div>
  )
}

export default Layout
