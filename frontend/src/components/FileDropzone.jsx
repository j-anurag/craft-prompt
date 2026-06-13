import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, AlertCircle, CheckCircle2 } from 'lucide-react'
import clsx from 'clsx'

const ACCEPTED_TYPES = {
  'application/pdf': ['.pdf'],
  'text/markdown': ['.md'],
  'text/plain': ['.txt'],
  'text/x-markdown': ['.md'],
}

const MAX_SIZE_MB = 10
const MAX_SIZE_BYTES = MAX_SIZE_MB * 1024 * 1024

export default function FileDropzone({ onFilesAccepted, disabled = false, compact = false }) {
  const [dragError, setDragError] = useState(null)

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    setDragError(null)

    if (rejectedFiles.length > 0) {
      const reasons = rejectedFiles.map(({ file, errors }) => {
        const reason = errors[0]?.code === 'file-too-large'
          ? `${file.name} is too large (max ${MAX_SIZE_MB}MB)`
          : `${file.name} is not a supported format`
        return reason
      })
      setDragError(reasons.join('. '))
      return
    }

    if (acceptedFiles.length > 0) {
      onFilesAccepted(acceptedFiles)
    }
  }, [onFilesAccepted])

  const { getRootProps, getInputProps, isDragActive, isDragReject } =
    useDropzone({
      onDrop,
      accept: ACCEPTED_TYPES,
      maxSize: MAX_SIZE_BYTES,
      disabled,
      multiple: true,
    })

  const borderColor = clsx({
    'border-red-500 bg-red-900/10':   isDragReject || dragError,
    'border-brand-400 bg-brand-900/20': isDragActive && !isDragReject,
    'border-surface-600 hover:border-surface-500 hover:bg-surface-700/50':        !isDragActive && !dragError && !disabled,
    'border-surface-700 opacity-50 cursor-not-allowed': disabled,
  })

  return (
    <div className="w-full">
      <div
        {...getRootProps()}
        className={clsx(
          'border border-dashed rounded-xl text-center',
          'transition-all duration-300 cursor-pointer',
          compact ? 'p-3' : 'p-6 border-2',
          borderColor
        )}
      >
        <input {...getInputProps()} />

        <div className={clsx("flex items-center justify-center gap-3", !compact && "flex-col")}>
          {isDragActive && !isDragReject ? (
            <>
              <CheckCircle2 size={compact ? 16 : 28} className="text-brand-400" />
              <p className="text-brand-300 font-medium text-sm">
                Drop files here...
              </p>
            </>
          ) : isDragReject || dragError ? (
            <>
              <AlertCircle size={compact ? 16 : 28} className="text-red-400" />
              <p className="text-red-300 font-medium text-sm">
                {dragError || 'Unsupported file type'}
              </p>
            </>
          ) : (
            <>
              <div className={clsx("rounded-full bg-surface-700/50 flex items-center justify-center", compact ? "w-6 h-6" : "w-10 h-10")}>
                <Upload size={compact ? 12 : 18} className="text-surface-400" />
              </div>
              <div className={compact ? "flex items-center gap-2" : ""}>
                <p className="text-surface-300 font-medium text-sm">
                  {compact ? "Attach context files" : "Drop files here or"}
                  {!compact && <span className="text-brand-400 underline ml-1">browse</span>}
                </p>
                {!compact && (
                  <p className="text-surface-500 text-xs mt-1">
                    PDF, Markdown (.md), TXT — up to {MAX_SIZE_MB}MB each
                  </p>
                )}
              </div>
            </>
          )}
        </div>
      </div>

      {/* File type info row */}
      {!compact && (
        <div className="flex items-center gap-3 mt-2 px-1">
          {[
            { ext: 'PDF', color: 'text-red-400' },
            { ext: 'MD',  color: 'text-blue-400' },
            { ext: 'TXT', color: 'text-green-400' },
          ].map(({ ext, color }) => (
            <div key={ext} className="flex items-center gap-1">
              <FileText size={10} className={color} />
              <span className="text-xs text-surface-500">{ext}</span>
            </div>
          ))}
          <span className="text-xs text-surface-600 ml-auto">
            Multiple files supported
          </span>
        </div>
      )}
    </div>
  )
}
