import { memo } from 'react'
import { Monitor } from 'lucide-react'
import BaseNode from './BaseNode.jsx'

function FrontendNode({ data, selected }) {
  return (
    <BaseNode
      icon={Monitor}
      title={data.label}
      colorHex="#8B5CF6"
      selected={selected}
    >
      {data.description}
    </BaseNode>
  )
}

export default memo(FrontendNode)
