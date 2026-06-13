export function formatScore(score) {
  if (score === null || score === undefined) return 'N/A'
  return `${Math.round(score * 100)}%`
}

export function formatTimestamp(iso) {
  if (!iso) return ''
  return new Date(iso).toLocaleString('en-IN', {
    dateStyle: 'medium',
    timeStyle: 'short'
  })
}

export function truncateText(text, maxChars = 200) {
  if (!text) return ''
  if (text.length <= maxChars) return text
  return text.slice(0, maxChars) + '...'
}

export function techniqueLabel(technique) {
  const map = {
    role_prompting: 'Role Prompting',
    few_shot: 'Few-Shot',
    chain_of_thought: 'Chain of Thought',
    prompt_chaining: 'Prompt Chaining',
    constraints_formatting: 'Constraints & Formatting',
  }
  return map[technique] || technique || 'Unknown'
}

export function techniqueColor(technique) {
  const map = {
    role_prompting: 'badge-brand',
    few_shot: 'badge-success',
    chain_of_thought: 'badge-warning',
    prompt_chaining: 'badge-surface',
    constraints_formatting: 'badge-error',
  }
  return map[technique] || 'badge-surface'
}

export function scoreColor(score) {
  if (score === null || score === undefined) return 'text-surface-400'
  if (score >= 0.85) return 'text-green-400'
  if (score >= 0.70) return 'text-yellow-400'
  return 'text-red-400'
}

export function scoreBadgeClass(score) {
  if (score === null || score === undefined) return 'badge-surface'
  if (score >= 0.85) return 'badge-success'
  if (score >= 0.70) return 'badge-warning'
  return 'badge-error'
}
