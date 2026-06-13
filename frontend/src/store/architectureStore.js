import { create } from 'zustand'
import {
  applyNodeChanges,
  applyEdgeChanges,
  addEdge,
} from '@xyflow/react'

export const useArchitectureStore = create((set, get) => ({
  nodes: [],
  edges: [],
  theme: 'dark', // match current app default
  
  onNodesChange: (changes) => {
    set({
      nodes: applyNodeChanges(changes, get().nodes),
    })
  },
  
  onEdgesChange: (changes) => {
    set({
      edges: applyEdgeChanges(changes, get().edges),
    })
  },
  
  onConnect: (connection) => {
    set({
      edges: addEdge({ ...connection, animated: true }, get().edges),
    })
  },

  setNodes: (nodes) => set({ nodes }),
  setEdges: (edges) => set({ edges }),
  setTheme: (theme) => set({ theme }),

  resetToDefault: (initialNodes, initialEdges) => {
    set({ nodes: initialNodes, edges: initialEdges })
  }
}))
