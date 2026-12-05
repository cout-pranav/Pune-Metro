import { MapPin } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router'

export default function AppHeader({ count, isLoading }) {
  const { t } = useTranslation()

  return (
    <header className="shrink-0 border-b bg-background px-3 py-2.5 sm:px-4 sm:py-3 flex items-center justify-between gap-3">
      <Link
        to="/"
        className="flex items-center gap-2.5 min-w-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring rounded-md"
      >
        <span
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground"
          aria-hidden="true"
        >
          <MapPin className="h-5 w-5" />
        </span>
        <div className="min-w-0">
          <h1 className="text-base sm:text-lg font-bold leading-tight truncate">
            {t('app.name')}
          </h1>
          <p className="text-xs text-muted-foreground truncate hidden sm:block">
            {t('app.tagline')}
          </p>
        </div>
      </Link>

      {typeof count === 'number' && (
        <div className="shrink-0 text-xs sm:text-sm font-medium text-muted-foreground">
          {isLoading
            ? t('status.loading')
            : t('status.resultsCount', { count })}
        </div>
      )}
    </header>
  )
}
