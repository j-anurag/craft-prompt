import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import clsx from 'clsx'

function BaseNode({ 
  icon: Icon, 
  title, 
  colorHex, 
  selected, 
  children,
  handles = ['top', 'bottom', 'left', 'right'],
  shape = 'rounded', // 'rounded' or 'cylinder'
}) {
  const isCylinder = shape === 'cylinder'

  return (
    <div
      className={clsx(
        'relative flex items-center gap-3 px-4 py-3 min-w-[200px]',
        'bg-white dark:bg-surface-800 transition-all duration-200',
        'border-2 cursor-pointer',
        isCylinder ? 'rounded-[30px]' : 'rounded-2xl',
        selected 
          ? 'border-blue-500 shadow-[0_0_15px_rgba(59,130,246,0.5)] scale-105' 
          : 'border-transparent shadow-[0_4px_12px_rgba(0,0,0,0.08)] hover:scale-[1.02] hover:shadow-[0_8px_16px_rgba(0,0,0,0.12)] dark:border-[rgba(255,255,255,0.05)]'
      )}
    >
      {handles.includes('top') && (
        <Handle type="target" position={Position.Top} className="!w-3 !h-3 !bg-blue-400" />
      )}
      {handles.includes('left') && (
        <Handle type="target" position={Position.Left} className="!w-3 !h-3 !bg-blue-400" id="left" />
      )}
      
      <div 
        className="flex items-center justify-center w-10 h-10 rounded-xl"
        style={{ backgroundColor: `${colorHex}20`, color: colorHex }} // 20 hex is ~12% opacity
      >
        {Icon && <Icon size={20} />}
      </div>
      
      <div className="flex-1">
        <h3 className="text-sm font-semibold text-surface-900 dark:text-surface-50">
          {title}
        </h3>
        {children && (
          <div className="text-xs text-surface-500 dark:text-surface-400 mt-1">
            {children}
          </div>
        )}
      </div>

      {handles.includes('bottom') && (
        <Handle type="source" position={Position.Bottom} className="!w-3 !h-3 !bg-blue-400" />
      )}
      {handles.includes('right') && (
        <Handle type="source" position={Position.Right} className="!w-3 !h-3 !bg-blue-400" id="right" />
      )}
    </div>
  )
}

export default memo(BaseNode)
