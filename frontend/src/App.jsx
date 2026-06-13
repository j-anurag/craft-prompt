import { Routes, Route, Navigate } from 'react-router-dom'
import Home from './pages/Home.jsx'
import Session from './pages/Session.jsx'
import Layout from './components/Layout.jsx'

import ArchitectureEditor from './components/architecture/ArchitectureEditor.jsx'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} />
        <Route path="session/:sessionId" element={<Session />} />
        <Route path="architecture" element={<ArchitectureEditor />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
