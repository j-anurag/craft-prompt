import { useMemo, useEffect } from 'react'
import {
  ReactFlow,
  Background,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'

import { useArchitectureStore } from '../../store/architectureStore.js'
import { initialNodes, initialEdges } from './initialData.js'

// Custom Nodes
import FrontendNode from './nodes/FrontendNode.jsx'
import ApiNode from './nodes/ApiNode.jsx'
import AgentNode from './nodes/AgentNode.jsx'
import DatabaseNode from './nodes/DatabaseNode.jsx'
import ProcessNode from './nodes/ProcessNode.jsx'
import GroupNode from './nodes/GroupNode.jsx'

const nodeTypes = {
  frontend: FrontendNode,
  api: ApiNode,
  agent: AgentNode,
  database: DatabaseNode,
  process: ProcessNode,
  group: GroupNode,
}

export default function Canvas() {
  const { 
    nodes, edges, 
    onNodesChange, onEdgesChange, onConnect,
    setNodes, setEdges, theme
  } = useArchitectureStore()

  // Initialize with default data if empty
  useEffect(() => {
    if (nodes.length === 0) {
      setNodes(initialNodes)
      setEdges(initialEdges)
    }
  }, [nodes.length, setNodes, setEdges])

  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      onNodesChange={onNodesChange}
      onEdgesChange={onEdgesChange}
      onConnect={onConnect}
      nodeTypes={nodeTypes}
      fitView
      fitViewOptions={{ padding: 0.1 }}
      colorMode={theme}
      nodesDraggable={false}
      nodesConnectable={false}
      elementsSelectable={false}
      zoomOnScroll={false}
      panOnDrag={false}
      panOnScroll={false}
      zoomOnDoubleClick={false}
      zoomOnPinch={false}
      className="bg-surface-50 dark:bg-surface-950"
      defaultEdgeOptions={{ type: 'smoothstep' }}
    >
      <Background color={theme === 'dark' ? '#3f3f46' : '#d4d4d8'} gap={16} />
    </ReactFlow>
  )
}
