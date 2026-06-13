import { memo } from 'react'
import clsx from 'clsx'
import { NodeResizer } from '@xyflow/react'

function GroupNode({ data, selected }) {
  return (
    <>
      <NodeResizer 
        color="#3B82F6" 
        isVisible={selected} 
        minWidth={200} 
        minHeight={150} 
      />
      <div
        className={clsx(
          'w-full h-full rounded-2xl border-2 border-dashed transition-all',
          selected ? 'border-blue-500 shadow-sm' : 'border-surface-600/50',
        )}
        style={{
          backgroundColor: data.color || 'rgba(224, 242, 254, 0.1)', // #E0F2FE by default but transparent
        }}
      >
        <div className="absolute top-0 left-0 w-full p-3 font-semibold text-surface-400 uppercase tracking-wide text-xs flex justify-center">
          {data.label}
        </div>
      </div>
    </>
  )
}

export default memo(GroupNode)
