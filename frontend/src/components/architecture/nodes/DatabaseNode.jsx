import { memo } from 'react'
import { Database } from 'lucide-react'
import BaseNode from './BaseNode.jsx'

function DatabaseNode({ data, selected }) {
  return (
    <BaseNode
      icon={Database}
      title={data.label}
      colorHex="#F59E0B"
      selected={selected}
      shape="cylinder"
    >
      {data.description}
    </BaseNode>
  )
}

export default memo(DatabaseNode)
