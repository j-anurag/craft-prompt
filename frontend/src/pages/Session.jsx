import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { enhancePrompt, uploadFiles, getSession, deleteSession } from '../api/enhancerApi.js'
import FileList from '../components/FileList.jsx'
import PromptInput from '../components/PromptInput.jsx'
import AgentStatusBar from '../components/AgentStatusBar.jsx'
import ChatWindow from '../components/ChatWindow.jsx'
import toast from 'react-hot-toast'
import { Trash2, Sparkles } from 'lucide-react'

export default function Session() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  
  const [files, setFiles] = useState([])
  const [uploadedFiles, setUploadedFiles] = useState([])
  const [loading, setLoading] = useState(false)
  const [turns, setTurns] = useState([])
  const [latestResult, setLatestResult] = useState(null)
  const [isInitializing, setIsInitializing] = useState(true)

  // Load existing session history if not 'new' or 'test'
  useEffect(() => {
    async function loadSession() {
      if (!sessionId || sessionId === 'new' || sessionId === 'test') {
        setIsInitializing(false)
        return
      }
      try {
        const data = await getSession(sessionId)
        if (data.turns && data.turns.length > 0) {
          const formattedTurns = []
          for (let i = 0; i < data.turns.length; i++) {
            const t = data.turns[i]
            if (t.role === 'user') {
              formattedTurns.push({ role: 'user', content: t.content })
            } else if (t.role === 'assistant') {
              try {
                const parsed = JSON.parse(t.content)
                formattedTurns.push({ role: 'assistant', result: parsed })
              } catch {
                formattedTurns.push({ role: 'assistant', content: t.content })
              }
            }
          }
          setTurns(formattedTurns)
        }
        if (data.files) {
          setUploadedFiles(data.files.map(f => ({ filename: f })))
        }
      } catch (err) {
        toast.error('Failed to load session history')
      } finally {
        setIsInitializing(false)
      }
    }
    loadSession()
  }, [sessionId])

  const handleFilesAccepted = async (newFiles) => {
    setFiles(prev => [...prev, ...newFiles])
    try {
      setLoading(true)
      const data = await uploadFiles(newFiles, sessionId)
      toast.success(`Uploaded ${newFiles.length} file(s)`)
      if (data.session_id && sessionId === 'new') {
        navigate(`/session/${data.session_id}`, { replace: true })
      }
      setUploadedFiles(prev => [...prev, ...data.files_uploaded])
      setFiles(prev => prev.filter(f => !newFiles.includes(f)))
    } catch (err) {
      toast.error(err.message || 'Failed to upload files')
    } finally {
      setLoading(false)
    }
  }

  const handleRemoveFile = (index) => {
    setFiles(prev => prev.filter((_, i) => i !== index))
  }

  const handleClearSession = async () => {
    if (sessionId === 'new' || sessionId === 'test') {
      setTurns([])
      setLatestResult(null)
      return
    }
    try {
      setLoading(true)
      await deleteSession(sessionId)
      toast.success('Session cleared')
      navigate('/session/new', { replace: true })
      setTurns([])
      setLatestResult(null)
    } catch (err) {
      toast.error('Failed to clear session')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (prompt, context) => {
    setLoading(true)
    setLatestResult(null)
    
    const userTurn = {
      role: 'user',
      content: prompt,
      timestamp: new Date().toISOString()
    }
    setTurns(prev => [...prev, userTurn])

    try {
      const data = await enhancePrompt(sessionId, prompt, context)
      if (data.session_id && (sessionId === 'new' || sessionId === 'test')) {
        navigate(`/session/${data.session_id}`, { replace: true })
      }

      setLatestResult(data)
      const assistantTurn = {
        role: 'assistant',
        result: data,
        timestamp: new Date().toISOString()
      }
      setTurns(prev => [...prev, assistantTurn])
      toast.success('Prompt successfully enhanced!')
    } catch (err) {
      toast.error(err.message || 'Failed to enhance prompt')
      setTurns(prev => prev.slice(0, -1))
    } finally {
      setLoading(false)
    }
  }



  if (isInitializing) {
    return <div className="flex justify-center p-12 text-surface-400 h-full items-center">Loading session...</div>
  }

  return (
    <div className="flex flex-col h-full w-full relative max-w-4xl mx-auto animate-fade-in">
      
      {/* Session Header */}
      <div className="shrink-0 py-3 flex items-center justify-end border-b border-[rgba(255,255,255,0.05)] mb-2">
        <button 
          onClick={handleClearSession}
          disabled={loading || turns.length === 0}
          className="btn-ghost flex items-center gap-1.5 text-xs text-red-400 hover:text-red-300 hover:bg-red-900/20 disabled:opacity-50"
        >
          <Trash2 size={12} />
          Clear Chat
        </button>
      </div>

      {/* Scrollable messages area */}
      <div className="flex-1 overflow-y-auto pr-2 pb-6 space-y-6 scroll-smooth">
        
        {/* Empty State */}
        {turns.length === 0 && !loading && (
          <div className="flex flex-col items-center justify-center h-full text-center space-y-4 opacity-50 mt-20">
            <div className="w-16 h-16 rounded-2xl bg-brand-900/30 flex items-center justify-center shadow-[0_0_30px_rgba(99,102,241,0.2)]">
              <Sparkles size={32} className="text-brand-400" />
            </div>
            <div>
              <h2 className="text-lg font-medium text-surface-200">How can I enhance your prompt today?</h2>
              <p className="text-sm text-surface-400 mt-1 max-w-sm">
                Paste your rough draft below. The multi-agent pipeline will analyze it and apply professional techniques.
              </p>
            </div>
          </div>
        )}

        <ChatWindow turns={turns} onResubmit={(prompt) => handleSubmit(prompt, null)} />
        
        {/* Agent status bar */}
        {loading && (
          <div className="mt-4 w-full">
            <AgentStatusBar active={loading} />
          </div>
        )}
      </div>

      {/* Sticky Bottom Input Area */}
      <div className="shrink-0 pt-4 pb-2 bg-gradient-to-t from-black via-black to-transparent sticky bottom-0 z-10">
        <div className="space-y-3">
          {/* FileList renders pills above the input */}
          <div className="flex flex-col gap-2">
            {(files.length > 0 || uploadedFiles.length > 0) && (
              <FileList
                files={files}
                uploadedFiles={uploadedFiles}
                onRemove={handleRemoveFile}
                uploading={loading}
              />
            )}
          </div>

          <PromptInput
            onSubmit={handleSubmit}
            onFilesAccepted={handleFilesAccepted}
            loading={loading}
          />
        </div>
      </div>
    </div>
  )
}
