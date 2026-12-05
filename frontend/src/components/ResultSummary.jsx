import { X } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'

export default function ResultSummary({ summaryMr, count, onClear }) {
  const { t } = useTranslation()

  if (!summaryMr) return null

  return (
    <div
      role="status"
      aria-live="polite"
      className="flex items-center justify-between gap-2 rounded-lg border bg-muted/60 px-3 py-2 text-sm"
    >
      <div className="min-w-0">
        <p className="font-medium text-foreground leading-snug">{summaryMr}</p>
        <p className="text-xs text-muted-foreground">
          {t('status.resultsCount', { count })}
        </p>
      </div>
      <Button
        type="button"
        variant="ghost"
        size="sm"
        onClick={onClear}
        aria-label={t('search.clear')}
        className="min-h-[44px] shrink-0 gap-1"
      >
        <X className="h-4 w-4" aria-hidden="true" />
        <span>{t('search.clear')}</span>
      </Button>
    </div>
  )
}
