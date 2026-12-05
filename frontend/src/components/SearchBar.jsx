import { useCallback, useRef, useState } from 'react'
import { Loader2, Search } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { toast } from 'sonner'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import MicButton from '@/components/MicButton'
import { useRecorder } from '@/hooks/useRecorder'
import { transcribeAudio } from '@/lib/api'

export default function SearchBar({
  value,
  onChange,
  onSubmit,
  isPending = false,
}) {
  const { t } = useTranslation()
  const inputRef = useRef(null)
  const [voiceStatus, setVoiceStatus] = useState('idle')

  const handleRecordingComplete = useCallback(
    async (blob) => {
      if (!blob || blob.size === 0) {
        setVoiceStatus('idle')
        return
      }
      setVoiceStatus('processing')
      try {
        const data = await transcribeAudio(blob)
        const transcript = (data?.transcript || '').trim()
        if (!transcript) {
          setVoiceStatus('error')
          toast.error(t('search.voiceError'))
          inputRef.current?.focus()
          return
        }
        onChange(transcript)
        setVoiceStatus('idle')
        onSubmit(transcript)
      } catch {
        setVoiceStatus('error')
        toast.error(t('search.voiceError'))
        inputRef.current?.focus()
      }
    },
    [onChange, onSubmit, t]
  )

  const { isRecording, start, stop } = useRecorder({
    onStop: handleRecordingComplete,
  })

  const handleMicClick = async () => {
    if (isRecording) {
      stop()
      return
    }
    setVoiceStatus('idle')
    try {
      await start()
    } catch (err) {
      setVoiceStatus('error')
      if (err?.code === 'UNSUPPORTED') {
        toast.error(t('search.voiceUnsupported'))
      } else if (err?.code === 'PERMISSION_DENIED') {
        toast.error(t('search.voicePermissionDenied'))
      } else {
        toast.error(t('search.voiceError'))
      }
      inputRef.current?.focus()
    }
  }

  const handleSubmit = (event) => {
    event.preventDefault()
    const trimmed = value.trim()
    if (!trimmed || isPending) return
    onSubmit(trimmed)
  }

  const effectiveMicStatus = isRecording ? 'listening' : voiceStatus

  return (
    <form
      onSubmit={handleSubmit}
      className="flex items-center gap-2 w-full"
      role="search"
    >
      <Input
        ref={inputRef}
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={t('search.placeholder')}
        aria-label={t('search.inputLabel')}
        maxLength={300}
        disabled={isPending}
        className="min-h-[44px] flex-1 bg-background text-sm"
      />
      <MicButton
        status={effectiveMicStatus}
        disabled={isPending}
        onClick={handleMicClick}
      />
      <Button
        type="submit"
        disabled={isPending || !value.trim()}
        aria-label={t('search.submit')}
        className="min-h-[44px] min-w-[44px] px-4 shrink-0"
      >
        {isPending ? (
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        ) : (
          <Search className="h-4 w-4" aria-hidden="true" />
        )}
        <span className="hidden sm:inline ml-1.5">
          {isPending ? t('search.searching') : t('search.submit')}
        </span>
      </Button>
    </form>
  )
}
