import { Brain, Zap, Link, FileText, Users } from 'lucide-react'
import { techniqueLabel, techniqueColor } from '../utils/formatters.js'
import clsx from 'clsx'

const ICONS = {
  role_prompting:        Users,
  few_shot:              FileText,
  chain_of_thought:      Brain,
  prompt_chaining:       Link,
  constraints_formatting: Zap,
}

export default function TechniqueTag({
  technique,
  reason,
  showReason = false,
  size = 'md'
}) {
  if (!technique) return null

  const Icon = ICONS[technique] || Brain
  const badgeClass = techniqueColor(technique)
  const label = techniqueLabel(technique)

  const iconSize = size === 'sm' ? 10 : 12

  return (
    <div className="inline-flex flex-col gap-1">
      <span className={clsx('badge', badgeClass)}>
        <Icon size={iconSize} />
        {label}
      </span>
      {showReason && reason && (
        <p className="text-xs text-surface-400 max-w-xs leading-relaxed">
          {reason}
        </p>
      )}
    </div>
  )
}
