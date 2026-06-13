import { useState, useRef, useEffect, useCallback } from 'react'
import { Send, Sparkles, Paperclip } from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'
import clsx from 'clsx'

const MAX_SIZE_MB = 10
const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024

export default function PromptInput({
  onSubmit,
  onFilesAccepted,
  loading = false,
  disabled = false,
  placeholder = "Type your raw prompt here...",
  initialValue = "",
}) {
  const [prompt, setPrompt] = useState(initialValue)
  const [context, setContext] = useState('')
  const [showContext, setShowContext] = useState(false)
  const textareaRef = useRef(null)

  useEffect(() => {
    if (initialValue) {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setPrompt(initialValue)
      textareaRef.current?.focus()
    }
  }, [initialValue])

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current
    if (!ta) return
    ta.style.height = 'auto'
    ta.style.height = Math.min(ta.scrollHeight, 280) + 'px'
  }, [prompt])

  const handleSubmit = () => {
    const trimmed = prompt.trim()
    if (!trimmed || loading || disabled) return
    onSubmit(trimmed, context.trim() || null)
    setPrompt('')
    setContext('')
    setShowContext(false)
  }

  const handleKeyDown = (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault()
      handleSubmit()
    }
  }

  // Dropzone setup
  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    if (rejectedFiles.length > 0) {
      const reason = rejectedFiles[0].errors[0]?.code === 'file-too-large'
        ? `File too large (max ${MAX_SIZE_MB}MB)`
        : `Unsupported file format`
      toast.error(reason)
      return
    }
    if (acceptedFiles.length > 0 && onFilesAccepted) {
      onFilesAccepted(acceptedFiles)
    }
  }, [onFilesAccepted])

  const { getRootProps, getInputProps, isDragActive, open } = useDropzone({
    onDrop,
    noClick: true,
    disabled: loading || disabled,
    accept: {
      'application/pdf': ['.pdf'],
      'text/markdown': ['.md'],
      'text/plain': ['.txt'],
    },
    maxSize: MAX_SIZE_BYTES,
  })

  const charCount = prompt.length
  const maxChars = 5000
  const isOverLimit = charCount > maxChars
  const isEmpty = !prompt.trim()
  const canSubmit = !isEmpty && !isOverLimit && !loading && !disabled

  return (
    <div {...getRootProps()} className="relative rounded-2xl">
      <input {...getInputProps()} />

      {/* Drag Overlay */}
      {isDragActive && (
        <div className="absolute inset-0 z-50 rounded-2xl bg-brand-900/40 backdrop-blur-sm 
                        border-2 border-dashed border-brand-400 flex items-center justify-center">
          <p className="text-brand-300 font-medium tracking-wide">Drop files to attach to this prompt...</p>
        </div>
      )}

      <div className="w-full relative">
        {/* Main prompt textarea */}
        <div className="relative flex flex-col bg-surface-800 border border-[rgba(255,255,255,0.05)] rounded-3xl focus-within:border-[rgba(255,255,255,0.15)] focus-within:ring-1 focus-within:ring-[rgba(255,255,255,0.05)] transition-all duration-300 shadow-sm">
          <textarea
            ref={textareaRef}
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={loading || disabled}
            rows={1}
            className={clsx(
              'w-full bg-transparent text-surface-100 placeholder-surface-500 text-sm leading-relaxed min-h-[56px] resize-none outline-none border-none py-3.5 px-5',
              isOverLimit && 'text-red-400'
            )}
          />

          {/* Action Row inside the bottom of the container */}
          <div className="flex items-center justify-between px-2 pb-2">
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={open}
                disabled={loading || disabled}
                className="p-1.5 rounded-lg text-surface-400 hover:text-surface-100 
                           hover:bg-surface-700/50 transition-colors"
                title="Attach files (PDF, TXT, MD)"
              >
                <Paperclip size={16} />
              </button>
              
              <button
                type="button"
                onClick={() => setShowContext(!showContext)}
                className={clsx(
                  "px-2 py-1 rounded-md text-xs font-medium transition-colors border border-transparent",
                  showContext ? "bg-surface-700/50 text-brand-300 border-[rgba(99,102,241,0.2)]" : "text-surface-400 hover:text-surface-200 hover:bg-surface-700/30"
                )}
              >
                + Context
              </button>
            </div>
            <div className="flex items-center gap-2">
              <div className={clsx(
                'text-[10px] font-mono mr-1',
                isOverLimit ? 'text-red-400' : 'text-surface-500'
              )}>
                {charCount}/{maxChars}
              </div>
              
              <button
                onClick={handleSubmit}
                disabled={!canSubmit}
                className={clsx(
                  'p-1.5 rounded-lg transition-all duration-200',
                  canSubmit 
                    ? 'bg-brand-600 text-white hover:bg-brand-500 shadow-md shadow-brand-500/20' 
                    : 'bg-surface-700/50 text-surface-500 cursor-not-allowed',
                  loading && 'cursor-wait'
                )}
                title="Enhance Prompt (Ctrl+Enter)"
              >
                {loading ? (
                  <Sparkles size={16} className="animate-pulse" />
                ) : (
                  <Send size={16} />
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Optional context toggle */}
        {showContext && (
          <div className="animate-slide-up mt-2">
            <textarea
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder="Add extra context about your use case, audience, tone..."
              rows={2}
              disabled={loading || disabled}
              className="textarea-base text-sm text-surface-300 placeholder-surface-600 bg-surface-800/30 border-transparent shadow-none"
            />
          </div>
        )}
      </div>
    </div>
  )
}
