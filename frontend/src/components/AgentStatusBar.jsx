import { ChevronsUpDown } from 'lucide-react'

export default function AgentStatusBar({ active = false }) {
  if (!active) return null

  return (
    <div className="flex justify-start animate-slide-up w-full">
      <div className="flex items-center gap-3 text-surface-400 py-3 px-2">
        <ChevronsUpDown size={16} className="animate-pulse" />
        <span className="text-sm font-medium">Thinking</span>
      </div>
    </div>
  )
}
