import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Sparkles, ArrowLeft } from 'lucide-react'

export default function Layout() {
  const navigate = useNavigate()
  const location = useLocation()
  const isHome = location.pathname === '/'

  return (
    <div className="h-screen flex flex-col bg-transparent">

      {/* Header */}
      <header className="border-b border-[rgba(255,255,255,0.08)] sticky top-0 z-50
                         bg-black/80 backdrop-blur-md">
        <div className="max-w-4xl mx-auto px-4 py-3 flex items-center
                        justify-between">

          {/* Logo + Title */}
          <div className="flex items-center gap-3 cursor-pointer"
               onClick={() => navigate('/')}>
            <div className="w-8 h-8 rounded-lg bg-brand-600/90 flex
                            items-center justify-center shadow-[0_0_15px_rgba(99,102,241,0.3)]">
              <Sparkles size={16} className="text-white" />
            </div>
            <div>
              <h1 className="text-sm font-semibold text-surface-100">
                Prompt Enhancer
              </h1>
              <p className="text-xs text-surface-400">
                Multi-Agent AI Pipeline
              </p>
            </div>
          </div>

          {/* Right side */}
          <div className="flex items-center gap-2">
            {location.pathname === '/architecture' ? (
              <button
                onClick={() => navigate('/')}
                className="btn-ghost flex items-center gap-1.5 text-sm border border-[rgba(255,255,255,0.08)] bg-surface-800/40 mr-2">
                Optimize Prompt
              </button>
            ) : (
              <button
                onClick={() => navigate('/architecture')}
                className="btn-ghost flex items-center gap-1.5 text-sm border border-[rgba(255,255,255,0.08)] bg-surface-800/40 mr-2">
                Architecture
              </button>
            )}
            
            {(!isHome && location.pathname !== '/architecture') && (
              <button
                onClick={() => navigate('/session/new')}
                className="btn-ghost flex items-center gap-1.5 text-sm border border-[rgba(255,255,255,0.08)] bg-brand-600/20 text-brand-300">
                New Session
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main content - let the child control scrolling */}
      <main className="flex-1 relative overflow-hidden">
        <Outlet />
      </main>

    </div>
  )
}
