import { Download, Save, RefreshCw, LayoutGrid, Sun, Moon } from 'lucide-react'
import { useArchitectureStore } from '../../store/architectureStore.js'
import { toPng, toSvg } from 'html-to-image'
import toast from 'react-hot-toast'

export default function Toolbar() {
  const { autoLayout, theme, setTheme } = useArchitectureStore()

  const handleExport = (format) => {
    const el = document.querySelector('.react-flow')
    if (!el) return
    
    const method = format === 'png' ? toPng : toSvg
    method(el, { backgroundColor: theme === 'dark' ? '#0f1115' : '#ffffff' })
      .then((dataUrl) => {
        const link = document.createElement('a')
        link.download = `architecture-diagram.${format}`
        link.href = dataUrl
        link.click()
        toast.success(`Exported as ${format.toUpperCase()}`)
      })
      .catch((err) => {
        console.error(err)
        toast.error('Export failed')
      })
  }

  const handleSave = () => {
    // Zustand persists automatically, but we can give visual feedback
    toast.success('Layout saved locally')
  }

  return (
    <div className="absolute top-4 left-1/2 -translate-x-1/2 z-10 flex items-center gap-2 p-2 bg-white/80 dark:bg-surface-900/80 backdrop-blur-md rounded-2xl shadow-lg border border-surface-200 dark:border-surface-700">
      <button onClick={() => autoLayout('LR')} className="btn-ghost p-2 tooltip" data-tip="Auto Arrange">
        <LayoutGrid size={18} className="text-surface-600 dark:text-surface-300" />
      </button>
      
      <div className="w-px h-6 bg-surface-200 dark:bg-surface-700" />
      
      <button onClick={handleSave} className="btn-ghost p-2 tooltip" data-tip="Save Layout">
        <Save size={18} className="text-surface-600 dark:text-surface-300" />
      </button>
      
      <div className="w-px h-6 bg-surface-200 dark:bg-surface-700" />
      
      <button onClick={() => handleExport('png')} className="btn-ghost px-3 py-1.5 text-xs font-medium text-surface-600 dark:text-surface-300">
        <Download size={14} className="inline mr-1" /> PNG
      </button>
      <button onClick={() => handleExport('svg')} className="btn-ghost px-3 py-1.5 text-xs font-medium text-surface-600 dark:text-surface-300">
        <Download size={14} className="inline mr-1" /> SVG
      </button>
      
      <div className="w-px h-6 bg-surface-200 dark:bg-surface-700" />

      <button 
        onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} 
        className="btn-ghost p-2 tooltip" 
        data-tip="Toggle Theme"
      >
        {theme === 'dark' ? <Sun size={18} className="text-amber-400" /> : <Moon size={18} className="text-indigo-400" />}
      </button>
    </div>
  )
}
