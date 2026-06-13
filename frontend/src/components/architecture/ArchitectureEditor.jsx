import Legend from './Legend.jsx'
import Canvas from './Canvas.jsx'

export default function ArchitectureEditor() {
  return (
    <div className="relative w-full h-full overflow-hidden bg-surface-50 dark:bg-surface-950">
      <Legend />
      <Canvas />
    </div>
  )
}
