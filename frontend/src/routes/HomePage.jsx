import { useTranslation } from 'react-i18next'
import MapView from '@/components/MapView'
import { Skeleton } from '@/components/ui/skeleton'
import { useListings } from '@/hooks/useListings'

export default function HomePage() {
  const { t } = useTranslation()
  const { data, isLoading, isError } = useListings()

  const listings = data?.items ?? []

  return (
    <div className="flex flex-col h-dvh w-full bg-background text-foreground">
      <a
        href="#map-region"
        className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:top-2 focus:left-2 focus:px-4 focus:py-2 focus:rounded-md focus:bg-primary focus:text-primary-foreground"
      >
        {t('app.skipToMap')}
      </a>

      <header className="shrink-0 border-b bg-background px-4 py-3 flex items-center justify-between gap-4">
        <div className="min-w-0">
          <h1 className="text-lg sm:text-xl font-bold leading-tight truncate">
            {t('app.name')}
          </h1>
          <p className="text-xs sm:text-sm text-muted-foreground truncate">
            {t('app.tagline')}
          </p>
        </div>

        <div className="shrink-0 text-xs sm:text-sm font-medium text-muted-foreground">
          {isLoading
            ? t('status.loading')
            : t('status.resultsCount', { count: listings.length })}
        </div>
      </header>

      <main id="map-region" className="relative flex-1 min-h-0 w-full">
        {isLoading ? (
          <div className="h-full w-full p-4 flex flex-col gap-3">
            <Skeleton className="h-full w-full rounded-lg" />
          </div>
        ) : isError ? (
          <div
            role="alert"
            className="h-full w-full flex items-center justify-center p-6 text-center text-destructive"
          >
            <p>{t('status.error')}</p>
          </div>
        ) : (
          <MapView listings={listings} />
        )}
      </main>
    </div>
  )
}
