export default function Legend() {
  const items = [
    { label: 'Frontend', color: 'bg-purple-500' },
    { label: 'API Endpoint', color: 'bg-blue-500' },
    { label: 'Agent', color: 'bg-emerald-500' },
    { label: 'Database', color: 'bg-amber-500' },
    { label: 'Process', color: 'bg-slate-500' },
  ]

  return (
    <div className="absolute bottom-6 left-1/2 -translate-x-1/2 z-10 bg-white/80 dark:bg-surface-900/80 backdrop-blur-md px-6 py-3 rounded-full shadow-xl border border-surface-200 dark:border-surface-700 flex items-center gap-6">
      <span className="text-xs font-bold text-surface-500 dark:text-surface-400 uppercase tracking-wider border-r border-surface-200 dark:border-surface-700 pr-6">
        Legend
      </span>
      {items.map(item => (
        <div key={item.label} className="flex items-center gap-2">
          <div className={`w-3 h-3 rounded-full ${item.color}`} />
          <span className="text-sm text-surface-700 dark:text-surface-300 font-medium whitespace-nowrap">{item.label}</span>
        </div>
      ))}
    </div>
  )
}
