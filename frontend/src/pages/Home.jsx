import { useNavigate } from 'react-router-dom'
import { Sparkles, Zap, Brain, FileText, ArrowRight } from 'lucide-react'

const TECHNIQUES = [
  { name: "Role Prompting", desc: "Expert persona assignment",
    color: "text-purple-400", bg: "bg-purple-900/30" },
  { name: "Chain of Thought", desc: "Step-by-step reasoning",
    color: "text-blue-400", bg: "bg-blue-900/30" },
  { name: "Few-Shot", desc: "Example-anchored output",
    color: "text-green-400", bg: "bg-green-900/30" },
  { name: "Prompt Chaining", desc: "Sequential sub-tasks",
    color: "text-orange-400", bg: "bg-orange-900/30" },
  { name: "Constraints", desc: "Precise output control",
    color: "text-pink-400", bg: "bg-pink-900/30" },
]

export default function Home() {
  const navigate = useNavigate()

  const handleStart = () => {
    // Navigate to a new session page
    // Session ID will be assigned after first upload or enhance call
    navigate('/session/new')
  }

  return (
    <div className="animate-fade-in">

      {/* Hero section */}
      <div className="text-center mb-12 pt-8">
        <div className="inline-flex items-center gap-2 badge-brand mb-4">
          <Sparkles size={12} />
          <span>Powered by LangGraph Multi-Agent Pipeline</span>
        </div>
        <h1 className="text-4xl font-bold text-surface-50 mb-4 leading-tight">
          Transform Weak Prompts into
          <span className="text-brand-400"> Precision Prompts</span>
        </h1>
        <p className="text-surface-400 text-lg max-w-2xl mx-auto mb-8">
          Upload context files, type your raw prompt, and let five
          specialized AI agents analyse, plan, enhance, review, and
          deliver a production-ready prompt engineered for maximum output quality.
        </p>
        <button
          onClick={handleStart}
          className="btn-primary flex items-center gap-2 mx-auto text-base px-6 py-3">
          <Zap size={18} />
          Start Enhancing
          <ArrowRight size={16} />
        </button>
      </div>

      {/* Techniques grid */}
      <div className="mb-12">
        <h2 className="text-center text-sm font-medium text-surface-400
                       uppercase tracking-wider mb-4">
          Prompt Engineering Techniques
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          {TECHNIQUES.map((t) => (
            <div key={t.name}
                 className={`card text-center p-3 ${t.bg} border-surface-700`}>
              <p className={`text-sm font-semibold ${t.color} mb-1`}>
                {t.name}
              </p>
              <p className="text-xs text-surface-400">{t.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Pipeline steps */}
      <div className="mb-8">
        <h2 className="text-center text-sm font-medium text-surface-400
                       uppercase tracking-wider mb-4">
          5-Agent Pipeline
        </h2>
        <div className="flex items-center justify-center gap-2 flex-wrap">
          {[
            { label: "Context Agent", icon: FileText, color: "text-blue-400" },
            { label: "Planner Agent", icon: Brain, color: "text-purple-400" },
            { label: "Enhancer Agent", icon: Zap, color: "text-yellow-400" },
            { label: "Reviewer Agent", icon: Sparkles, color: "text-green-400" },
            { label: "Output Agent", icon: ArrowRight, color: "text-pink-400" },
          ].map((step, i) => (
            <div key={step.label} className="flex items-center gap-2">
              <div className="card p-3 flex flex-col items-center gap-1
                              min-w-[100px]">
                <step.icon size={16} className={step.color} />
                <span className="text-xs text-surface-300 text-center">
                  {step.label}
                </span>
              </div>
              {i < 4 && (
                <ArrowRight size={14} className="text-surface-600
                                                 flex-shrink-0" />
              )}
            </div>
          ))}
        </div>
      </div>

    </div>
  )
}
