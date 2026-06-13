export const initialNodes = [
  // --- UPLOAD PIPELINE ---
  { id: 'f1', type: 'frontend', data: { label: 'React Frontend', description: 'Upload Interface' }, position: { x: 50, y: 50 } },
  { id: 'a1', type: 'api', data: { label: '/api/v1/upload', description: 'FastAPI Endpoint' }, position: { x: 300, y: 50 } },
  { id: 'p1', type: 'process', data: { label: 'File Validation', description: 'Size & Type check' }, position: { x: 550, y: 50 } },
  { id: 'p2', type: 'process', data: { label: 'LlamaIndex Loader', description: 'Text Extraction' }, position: { x: 800, y: 50 } },
  { id: 'p3', type: 'process', data: { label: 'Chunking', description: 'Split text into segments' }, position: { x: 1050, y: 50 } },
  { id: 'p4', type: 'process', data: { label: 'Embeddings', description: 'Sentence Transformers' }, position: { x: 1300, y: 50 } },

  // --- ENHANCEMENT PIPELINE ---
  { id: 'f2', type: 'frontend', data: { label: 'React Frontend', description: 'Prompt Input' }, position: { x: 50, y: 250 } },
  { id: 'a2', type: 'api', data: { label: '/api/v1/enhance', description: 'FastAPI Endpoint' }, position: { x: 300, y: 250 } },
  
  // LangGraph Group
  { id: 'lg_group', type: 'group', data: { label: 'LangGraph State Machine', color: 'rgba(224, 242, 254, 0.05)' }, position: { x: 550, y: 150 }, style: { width: 700, height: 350 } },
  
  { id: 'ag1', type: 'agent', parentId: 'lg_group', extent: 'parent', data: { label: 'Context Agent', description: 'Retrieves from ChromaDB' }, position: { x: 50, y: 50 } },
  { id: 'ag2', type: 'agent', parentId: 'lg_group', extent: 'parent', data: { label: 'Planner Agent', description: 'Selects Technique' }, position: { x: 300, y: 50 } },
  { id: 'ag3', type: 'agent', parentId: 'lg_group', extent: 'parent', data: { label: 'Enhancer Agent', description: 'Rewrites Prompt' }, position: { x: 550, y: 50 } },
  { id: 'ag4', type: 'agent', parentId: 'lg_group', extent: 'parent', data: { label: 'Reviewer Agent', description: 'Quality Gate' }, position: { x: 550, y: 180 } },
  { id: 'ag5', type: 'agent', parentId: 'lg_group', extent: 'parent', data: { label: 'Output Agent', description: 'Finalizes Response' }, position: { x: 300, y: 250 } },

  // --- DATA LAYER ---
  { id: 'data_group', type: 'group', data: { label: 'Data & Memory Layer', color: 'rgba(254, 243, 199, 0.05)' }, position: { x: 1300, y: 150 }, style: { width: 300, height: 350 } },
  { id: 'd1', type: 'database', parentId: 'data_group', extent: 'parent', data: { label: 'ChromaDB', description: 'Vector Storage' }, position: { x: 50, y: 50 } },
  { id: 'd2', type: 'database', parentId: 'data_group', extent: 'parent', data: { label: 'SessionStore', description: 'In-Memory State' }, position: { x: 50, y: 250 } },
]

export const initialEdges = [
  // Upload Flow
  { id: 'e-f1-a1', source: 'f1', target: 'a1', animated: true, style: { stroke: '#3B82F6' } },
  { id: 'e-a1-p1', source: 'a1', target: 'p1', animated: true },
  { id: 'e-p1-p2', source: 'p1', target: 'p2', animated: true },
  { id: 'e-p2-p3', source: 'p2', target: 'p3', animated: true },
  { id: 'e-p3-p4', source: 'p3', target: 'p4', animated: true },
  { id: 'e-p4-d1', source: 'p4', target: 'd1', animated: true, style: { stroke: '#F59E0B' } },

  // Enhancement Flow
  { id: 'e-f2-a2', source: 'f2', target: 'a2', animated: true, style: { stroke: '#3B82F6' } },
  { id: 'e-a2-ag1', source: 'a2', target: 'ag1', animated: true },
  
  // LangGraph Flow
  { id: 'e-ag1-ag2', source: 'ag1', target: 'ag2', animated: true },
  { id: 'e-ag2-ag3', source: 'ag2', target: 'ag3', animated: true },
  { id: 'e-ag3-ag4', source: 'ag3', target: 'ag4', animated: true },
  
  // Feedback Loop
  { id: 'e-ag4-ag3', source: 'ag4', target: 'ag3', sourceHandle: 'left', targetHandle: 'left', type: 'smoothstep', animated: true, label: 'Score < 0.75', style: { stroke: '#EF4444' }, labelStyle: { fill: '#EF4444', fontWeight: 600 } },
  
  // Success Flow
  { id: 'e-ag4-ag5', source: 'ag4', target: 'ag5', animated: true, label: 'Score >= 0.75', style: { stroke: '#10B981' }, labelStyle: { fill: '#10B981', fontWeight: 600 } },
  
  // Output Flow
  { id: 'e-ag5-d2', source: 'ag5', target: 'd2', animated: true, style: { stroke: '#F59E0B' }, label: 'Save Result' },
  { id: 'e-ag5-f2', source: 'ag5', target: 'f2', sourceHandle: 'bottom', targetHandle: 'bottom', type: 'smoothstep', animated: true, style: { stroke: '#8B5CF6' }, label: 'Return JSON' },

  // Context Retrieval
  { id: 'e-ag1-d1', source: 'ag1', target: 'd1', animated: true, type: 'smoothstep', style: { stroke: '#F59E0B' }, label: 'Query Context' }
]
