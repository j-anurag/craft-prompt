import { memo } from 'react'
import { Cog } from 'lucide-react'
import BaseNode from './BaseNode.jsx'

function ProcessNode({ data, selected }) {
  return (
    <BaseNode
      icon={Cog}
      title={data.label}
      colorHex="#64748B"
      selected={selected}
    >
      {data.description}
    </BaseNode>
  )
}

export default memo(ProcessNode)
