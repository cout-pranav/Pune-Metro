import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, Calendar, ExternalLink, MapPin } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Link, useNavigate, useParams } from 'react-router'
import AppHeader from '@/components/AppHeader'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { fetchListingById, getListingRedirectUrl } from '@/lib/api'
import { CATEGORIES } from '@/lib/categories'

export default function CommunityPage() {
  const { id } = useParams()
  const { t } = useTranslation()
  const navigate = useNavigate()

  const {
    data: listing,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ['listing', id],
    queryFn: () => fetchListingById(id),
    enabled: Boolean(id),
    retry: false,
  })

  const categoryMeta = listing
    ? CATEGORIES[listing.category] || { color: '#2563eb' }
    : null
  const title = listing ? listing.title_mr || listing.title : ''
  const costKey =
    listing?.cost === 'free'
      ? 'listing.free'
      : listing?.cost === 'paid'
        ? 'listing.paid'
        : 'listing.unknownCost'

  return (
    <div className="min-h-dvh flex flex-col bg-background text-foreground">
      <AppHeader />

      <main className="flex-1 w-full max-w-2xl mx-auto p-4 sm:p-6 space-y-4">
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 min-h-[44px] text-sm font-medium text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          <span>{t('listing.backToMap')}</span>
        </Link>

        {isLoading ? (
          <Card>
            <CardHeader>
              <Skeleton className="h-6 w-2/3" />
            </CardHeader>
            <CardContent className="space-y-3">
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-20 w-full" />
              <Skeleton className="h-11 w-full" />
            </CardContent>
          </Card>
        ) : isError || !listing ? (
          <Card>
            <CardContent className="p-6 text-center space-y-4">
              <p className="text-base font-medium text-muted-foreground">
                {t('listing.notFound')}
              </p>
              <Link
                to="/"
                className="inline-flex items-center justify-center min-h-[44px] px-4 py-2 rounded-md bg-primary text-primary-foreground text-sm font-medium"
              >
                {t('notFound.home')}
              </Link>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader className="space-y-2">
              <div className="flex flex-wrap items-center gap-2">
                <Badge
                  variant="secondary"
                  style={{
                    backgroundColor: `${categoryMeta.color}1a`,
                    color: categoryMeta.color,
                  }}
                >
                  {t(`categories.${listing.category}`)}
                </Badge>
                <Badge variant="outline">{t(costKey)}</Badge>
              </div>
              <CardTitle className="text-xl font-bold leading-snug">
                {title}
              </CardTitle>
              {listing.title_mr && listing.title && listing.title_mr !== listing.title && (
                <p className="text-sm text-muted-foreground">{listing.title}</p>
              )}
            </CardHeader>

            <CardContent className="space-y-4">
              <div className="space-y-2 text-sm">
                <div className="flex items-start gap-2">
                  <MapPin className="h-4 w-4 shrink-0 mt-0.5 text-muted-foreground" aria-hidden="true" />
                  <div>
                    <span className="font-medium">{t('listing.area')}:</span>{' '}
                    <span>{listing.area}</span>
                    {listing.venue && (
                      <p className="text-xs text-muted-foreground mt-0.5">
                        {t('listing.venue')}: {listing.venue}
                      </p>
                    )}
                  </div>
                </div>

                {listing.schedule && (
                  <div className="flex items-start gap-2">
                    <Calendar className="h-4 w-4 shrink-0 mt-0.5 text-muted-foreground" aria-hidden="true" />
                    <div>
                      <span className="font-medium">{t('listing.schedule')}:</span>{' '}
                      <span>{listing.schedule}</span>
                    </div>
                  </div>
                )}
              </div>

              {listing.accessibility_tags?.length > 0 && (
                <div className="space-y-1.5">
                  <p className="text-xs font-medium text-muted-foreground">
                    {t('listing.accessibility')}
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {listing.accessibility_tags.map((tag) => (
                      <Badge key={tag} variant="secondary" className="text-xs">
                        {t(`accessibility.${tag}`, { defaultValue: tag })}
                      </Badge>
                    ))}
                  </div>
                </div>
              )}

              {listing.description && (
                <p className="text-sm text-muted-foreground leading-relaxed">
                  {listing.description}
                </p>
              )}

              <div className="flex flex-col sm:flex-row gap-2 pt-2">
                <a
                  href={getListingRedirectUrl(listing.id, 'registration')}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex flex-1 items-center justify-center gap-2 min-h-[44px] px-4 py-2.5 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                  aria-label={`${t('listing.register')} — ${title}`}
                >
                  <span>{t('listing.register')}</span>
                  <ExternalLink className="h-4 w-4 shrink-0" aria-hidden="true" />
                </a>

                <Button
                  type="button"
                  variant="outline"
                  className="min-h-[44px] gap-1.5"
                  onClick={() => navigate('/', { state: { focusListing: listing } })}
                >
                  <MapPin className="h-4 w-4" aria-hidden="true" />
                  <span>{t('listing.viewOnMap')}</span>
                </Button>
              </div>

              {listing.source_url && (
                <div className="pt-1">
                  <a
                    href={getListingRedirectUrl(listing.id, 'source')}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 min-h-[44px] text-xs text-muted-foreground hover:text-foreground underline"
                  >
                    <span>{t('listing.source')}</span>
                    <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                  </a>
                </div>
              )}
            </CardContent>
          </Card>
        )}
      </main>
    </div>
  )
}
