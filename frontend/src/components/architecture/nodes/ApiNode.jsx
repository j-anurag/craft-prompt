import { memo } from 'react'
import { Server } from 'lucide-react'
import BaseNode from './BaseNode.jsx'

function ApiNode({ data, selected }) {
  return (
    <BaseNode
      icon={Server}
      title={data.label}
      colorHex="#3B82F6"
      selected={selected}
    >
      {data.description}
    </BaseNode>
  )
}

export default memo(ApiNode)
