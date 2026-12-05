import { Loader2, Mic, MicOff, Square } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'

export default function MicButton({
  status = 'idle',
  disabled = false,
  onClick,
}) {
  const { t } = useTranslation()

  const isListening = status === 'listening'
  const isProcessing = status === 'processing'
  const isError = status === 'error'

  const ariaLabel = isListening
    ? t('search.voiceStop')
    : isProcessing
      ? t('search.voiceProcessing')
      : t('search.voiceStart')

  return (
    <Button
      type="button"
      variant={isListening ? 'destructive' : isError ? 'outline' : 'secondary'}
      size="icon"
      onClick={onClick}
      disabled={disabled || isProcessing}
      aria-label={ariaLabel}
      aria-pressed={isListening}
      className={`min-h-[44px] min-w-[44px] shrink-0 ${
        isListening ? 'animate-pulse ring-2 ring-destructive/40' : ''
      } ${isError ? 'border-destructive text-destructive' : ''}`}
    >
      {isProcessing ? (
        <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
      ) : isListening ? (
        <Square className="h-4 w-4 fill-current" aria-hidden="true" />
      ) : isError ? (
        <MicOff className="h-4 w-4" aria-hidden="true" />
      ) : (
        <Mic className="h-4 w-4" aria-hidden="true" />
      )}
    </Button>
  )
}
