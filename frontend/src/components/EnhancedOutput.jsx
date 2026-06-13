import { useState } from 'react'
import {
  Copy, Check, ChevronDown, ChevronUp,
  Sparkles, RotateCcw
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import TechniqueTag from './TechniqueTag.jsx'
import {
  formatScore, scoreColor, scoreBadgeClass
} from '../utils/formatters.js'
import clsx from 'clsx'
import toast from 'react-hot-toast'

export default function EnhancedOutput({
  result,
  onReEnhance,
  loading = false,
}) {
  const [copied, setCopied] = useState(false)
  const [showExplanation, setShowExplanation] = useState(true)
  const [showOriginal, setShowOriginal] = useState(false)

  if (!result) return null

  const {
    enhanced_prompt,
    original_prompt,
    technique_used,
    technique_reason,
    reviewer_score,
    iterations,
    context_used,
    final_explanation,
  } = result

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(enhanced_prompt)
      setCopied(true)
      toast.success('Copied to clipboard')
      setTimeout(() => setCopied(false), 2000)
    } catch {
      toast.error('Failed to copy')
    }
  }

  return (
    <div className="space-y-3 animate-slide-up">

      {/* Header row */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Sparkles size={14} className="text-brand-400" />
          <span className="text-sm font-semibold text-surface-100">
            Enhanced Prompt
          </span>
        </div>

        <div className="flex items-center gap-2">
          {/* Score badge */}
          <span className={clsx('badge', scoreBadgeClass(reviewer_score))}>
            Score: {formatScore(reviewer_score)}
          </span>

          {/* Iterations badge */}
          <span className="badge badge-surface">
            {iterations} iteration{iterations !== 1 ? 's' : ''}
          </span>

          {/* Context used badge */}
          {context_used && (
            <span className="badge badge-brand">
              File Context Used
            </span>
          )}
        </div>
      </div>

      {/* Technique tag */}
      <TechniqueTag
        technique={technique_used}
        reason={technique_reason}
        showReason={true}
      />

      {/* Enhanced prompt box */}
      <div className="relative">
        <div className="card bg-surface-700/50 border-brand-900/50
                        font-mono text-sm text-surface-100 leading-relaxed
                        whitespace-pre-wrap min-h-[100px] p-4 pr-12">
          {enhanced_prompt}
        </div>

        {/* Copy button */}
        <button
          onClick={handleCopy}
          className="absolute top-3 right-3 p-1.5 rounded-md
                     bg-surface-600 hover:bg-surface-500
                     text-surface-300 hover:text-surface-100
                     transition-all duration-200"
          title="Copy to clipboard"
        >
          {copied
            ? <Check size={13} className="text-green-400" />
            : <Copy size={13} />}
        </button>
      </div>

      {/* Explanation accordion */}
      {final_explanation && (
        <div className="card py-2.5">
          <button
            onClick={() => setShowExplanation(!showExplanation)}
            className="flex items-center justify-between w-full
                       text-xs font-medium text-surface-300
                       hover:text-surface-100 transition-colors"
          >
            <span>Why this works</span>
            {showExplanation
              ? <ChevronUp size={12} />
              : <ChevronDown size={12} />}
          </button>
          {showExplanation && (
            <div className="mt-2 text-xs text-surface-400 leading-relaxed
                            prose prose-invert prose-sm max-w-none">
              <ReactMarkdown>{final_explanation}</ReactMarkdown>
            </div>
          )}
        </div>
      )}

      {/* Original prompt accordion */}
      <div className="card py-2.5">
        <button
          onClick={() => setShowOriginal(!showOriginal)}
          className="flex items-center justify-between w-full
                     text-xs font-medium text-surface-400
                     hover:text-surface-200 transition-colors"
        >
          <span>Original prompt</span>
          {showOriginal
            ? <ChevronUp size={12} />
            : <ChevronDown size={12} />}
        </button>
        {showOriginal && (
          <p className="mt-2 text-xs text-surface-500 leading-relaxed
                        font-mono">
            {original_prompt}
          </p>
        )}
      </div>

      {/* Re-enhance button */}
      {onReEnhance && (
        <button
          onClick={onReEnhance}
          disabled={loading}
          className="btn-ghost flex items-center gap-1.5 text-xs w-full
                     justify-center border border-surface-700
                     hover:border-surface-500"
        >
          <RotateCcw size={12} />
          Re-enhance with different approach
        </button>
      )}
    </div>
  )
}
