import { memo } from 'react'
import { Brain } from 'lucide-react'
import BaseNode from './BaseNode.jsx'

function AgentNode({ data, selected }) {
  return (
    <BaseNode
      icon={Brain}
      title={data.label}
      colorHex="#10B981"
      selected={selected}
    >
      {data.description}
    </BaseNode>
  )
}

export default memo(AgentNode)
