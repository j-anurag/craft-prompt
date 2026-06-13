import { FileText, X, CheckCircle2, Loader2 } from 'lucide-react'
import clsx from 'clsx'

const TYPE_COLORS = {
  pdf: 'text-red-400 bg-red-900/30',
  md:  'text-blue-400 bg-blue-900/30',
  txt: 'text-green-400 bg-green-900/30',
}

function getExt(filename) {
  return filename?.split('.').pop()?.toLowerCase() || 'file'
}

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes}B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)}KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)}MB`
}

export default function FileList({
  files = [],
  uploadedFiles = [],
  onRemove,
  uploading = false,
}) {
  if (files.length === 0 && uploadedFiles.length === 0) return null

  const isUploaded = (filename) =>
    uploadedFiles.some(f => f.filename === filename)

  return (
    <div className="space-y-1.5">
      <p className="text-xs font-medium text-surface-400 uppercase
                    tracking-wider mb-2">
        Context Files ({files.length + uploadedFiles.length})
      </p>

      {/* Pending local files (selected but not yet uploaded) */}
      {files.map((file, i) => {
        const ext = getExt(file.name)
        const typeStyle = TYPE_COLORS[ext] || 'text-surface-400 bg-surface-700'
        const uploaded = isUploaded(file.name)

        return (
          <div
            key={`local-${i}`}
            className="flex items-center gap-3 card py-2.5 px-3
                       animate-slide-up"
          >
            <div className={clsx('p-1.5 rounded-md', typeStyle.split(' ')[1])}>
              <FileText size={12} className={typeStyle.split(' ')[0]} />
            </div>

            <div className="flex-1 min-w-0">
              <p className="text-sm text-surface-200 truncate font-medium">
                {file.name}
              </p>
              <p className="text-xs text-surface-500">
                {formatBytes(file.size)} · {ext.toUpperCase()}
              </p>
            </div>

            <div className="flex items-center gap-2 flex-shrink-0">
              {uploading && !uploaded ? (
                <Loader2 size={14} className="text-brand-400 animate-spin" />
              ) : uploaded ? (
                <CheckCircle2 size={14} className="text-green-400" />
              ) : null}

              {onRemove && !uploading && (
                <button
                  onClick={() => onRemove(i)}
                  className="p-1 rounded hover:bg-surface-600
                             text-surface-500 hover:text-surface-200
                             transition-colors">
                  <X size={12} />
                </button>
              )}
            </div>
          </div>
        )
      })}

      {/* Already uploaded server-side files (from session) */}
      {uploadedFiles
        .filter(uf => !files.some(f => f.name === uf.filename))
        .map((uf, i) => {
          const ext = uf.file_type || getExt(uf.filename)
          const typeStyle = TYPE_COLORS[ext] || 'text-surface-400 bg-surface-700'

          return (
            <div
              key={`server-${i}`}
              className="flex items-center gap-3 card py-2.5 px-3
                         border-green-900/40"
            >
              <div className={clsx('p-1.5 rounded-md', typeStyle.split(' ')[1])}>
                <FileText size={12} className={typeStyle.split(' ')[0]} />
              </div>

              <div className="flex-1 min-w-0">
                <p className="text-sm text-surface-200 truncate font-medium">
                  {uf.filename}
                </p>
                <p className="text-xs text-surface-500">
                  {uf.size_bytes ? formatBytes(uf.size_bytes) : ''}
                  {uf.size_bytes ? ' · ' : ''}
                  {ext.toUpperCase()} · Ingested
                </p>
              </div>

              <CheckCircle2 size={14} className="text-green-400 flex-shrink-0" />
            </div>
          )
        })}
    </div>
  )
}
