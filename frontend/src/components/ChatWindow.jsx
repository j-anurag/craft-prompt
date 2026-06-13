import { useEffect, useRef, useState } from 'react'
import { User, Sparkles, FileText, Pencil, RefreshCw, X, Check, Copy, Send } from 'lucide-react'
import TechniqueTag from './TechniqueTag.jsx'
import { formatScore, scoreColor, formatTimestamp } from '../utils/formatters.js'
import clsx from 'clsx'
import ReactMarkdown from 'react-markdown'

function UserTurn({ turn, onResubmit }) {
  const [isEditing, setIsEditing] = useState(false)
  const [editValue, setEditValue] = useState(turn.raw_prompt || turn.content)
  const [isHovered, setIsHovered] = useState(false)
  
  const content = turn.raw_prompt || turn.content

  const handleSave = () => {
    if (editValue.trim() && editValue !== content) {
      onResubmit(editValue)
    }
    setIsEditing(false)
  }

  if (isEditing) {
    return (
      <div className="flex justify-end animate-slide-up w-full">
        <div className="max-w-[75%] w-full flex flex-col items-end gap-2">
          <div className="w-full bg-surface-800 rounded-3xl p-4 shadow-sm">
            <textarea
              value={editValue}
              onChange={(e) => setEditValue(e.target.value)}
              className="w-full bg-transparent text-sm text-surface-100 placeholder-surface-500 border-none focus:ring-0 resize-none min-h-[80px] p-0"
              autoFocus
            />
            <div className="flex justify-end gap-2 mt-2">
              <button 
                onClick={() => setIsEditing(false)}
                className="btn-ghost text-xs px-3 py-1.5 bg-surface-700/50 rounded-full"
              >
                Cancel
              </button>
              <button 
                onClick={handleSave}
                className="btn-primary text-xs px-3 py-1.5 rounded-full"
              >
                Save
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div 
      className="flex justify-end animate-slide-up w-full group"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <div className="max-w-[75%] flex gap-2 items-center flex-row-reverse">
        <div className="bg-surface-800 text-sm text-surface-100
                        leading-relaxed font-sans whitespace-pre-wrap 
                        rounded-3xl px-5 py-3 shadow-sm">
          {content}
        </div>
        
        <button
          onClick={() => setIsEditing(true)}
          className={clsx(
            'p-1.5 rounded-full text-surface-400 hover:text-surface-100 hover:bg-surface-800 transition-all duration-200',
            isHovered ? 'opacity-100' : 'opacity-0'
          )}
          title="Edit prompt"
        >
          <Pencil size={14} />
        </button>
      </div>
    </div>
  )
}

// ... (UserTurn remains unchanged, so we'll just replace AssistantTurn) ...

function AssistantTurn({ turn, onRegenerate }) {
  const data = turn.result || turn
  const initialContent = data.enhanced_prompt || data.content
  const [content, setContent] = useState(initialContent)
  const [isEditing, setIsEditing] = useState(false)
  const [editValue, setEditValue] = useState(initialContent)
  const [copied, setCopied] = useState(false)

  const handleCopy = () => {
    navigator.clipboard.writeText(content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleSave = () => {
    setContent(editValue)
    setIsEditing(false)
  }

  if (isEditing) {
    return (
      <div className="flex justify-start animate-slide-up w-full group">
        <div className="max-w-[85%] w-full flex flex-col">
          <div className="w-full bg-[#1c1c1e] rounded-2xl shadow-sm border border-[rgba(255,255,255,0.05)] overflow-hidden">
            {/* Header */}
            <div className="flex justify-between items-center px-4 py-2 border-b border-[rgba(255,255,255,0.05)]">
              <div className="flex items-center gap-1.5 text-surface-300">
                <Pencil size={14} />
                <span className="text-xs font-medium">Editing</span>
              </div>
              <div className="flex items-center gap-2">
                <button 
                  onClick={() => setIsEditing(false)}
                  className="btn-ghost text-xs px-3 py-1 bg-surface-700/50 rounded-full text-surface-200"
                >
                  Cancel
                </button>
                <button 
                  onClick={handleSave}
                  className="btn-primary text-xs px-3 py-1 rounded-full"
                >
                  Save
                </button>
              </div>
            </div>
            
            {/* Content */}
            <div className="p-4">
              <textarea
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                className="w-full bg-transparent text-sm text-surface-100 placeholder-surface-500 border-none focus:ring-0 resize-none min-h-[150px] p-0"
                autoFocus
              />
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex justify-start animate-slide-up w-full group">
      <div className="max-w-[85%] w-full flex flex-col">
        <div className="w-full bg-[#1c1c1e] rounded-2xl shadow-sm border border-[rgba(255,255,255,0.05)] overflow-hidden">
          
          {/* Top Action Bar */}
          <div className="flex justify-between items-center px-4 py-2.5 border-b border-[rgba(255,255,255,0.05)]">
            <button
              onClick={() => {
                setEditValue(content)
                setIsEditing(true)
              }}
              className="flex items-center gap-1.5 text-surface-400 hover:text-surface-100 transition-colors duration-200 bg-surface-800/50 hover:bg-surface-700 px-3 py-1.5 rounded-full"
            >
              <Pencil size={13} />
              <span className="text-xs font-medium">Edit</span>
            </button>
            
            <div className="flex items-center gap-2 text-surface-400">
              <button
                onClick={handleCopy}
                className="p-1.5 rounded-md hover:text-surface-100 transition-colors duration-200"
                title="Copy to clipboard"
              >
                {copied ? <Check size={14} className="text-green-400" /> : <Copy size={14} />}
              </button>
              {data.original_prompt && (
                <button
                  onClick={() => onRegenerate(data.original_prompt)}
                  className="p-1.5 rounded-md hover:text-surface-100 transition-colors duration-200"
                  title="Regenerate response"
                >
                  <Send size={14} />
                </button>
              )}
            </div>
          </div>
          
          {/* Content Area */}
          <div className="p-5 text-sm text-surface-100 leading-relaxed font-sans">
            <ReactMarkdown
              components={{
                ul: ({node, ...props}) => <ul className="list-disc pl-5 my-2 space-y-1" {...props} />,
                ol: ({node, ...props}) => <ol className="list-decimal pl-5 my-2 space-y-1" {...props} />,
                li: ({node, ...props}) => <li className="pl-1 leading-relaxed" {...props} />,
                p: ({node, ...props}) => <p className="mb-4 last:mb-0 leading-relaxed" {...props} />,
                strong: ({node, ...props}) => <strong className="font-semibold text-surface-50" {...props} />
              }}
            >
              {content}
            </ReactMarkdown>
          </div>

        </div>
      </div>
    </div>
  )
}

export default function ChatWindow({ turns = [], onResubmit }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [turns.length])

  if (turns.length === 0) return null

  return (
    <div className="space-y-6 pb-4">
      <div className="space-y-8 flex flex-col">
        {turns.map((turn, i) => (
          turn.role === 'user'
            ? <UserTurn key={i} turn={turn} onResubmit={onResubmit} />
            : <AssistantTurn key={i} turn={turn} onRegenerate={onResubmit} />
        ))}
      </div>

      <div ref={bottomRef} />
    </div>
  )
}
