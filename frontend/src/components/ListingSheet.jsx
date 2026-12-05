import { Calendar, ExternalLink, MapPin, Share2 } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from 'react-router'
import { Badge } from '@/components/ui/badge'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from '@/components/ui/sheet'
import { getListingRedirectUrl } from '@/lib/api'
import { CATEGORIES } from '@/lib/categories'

function useIsDesktop() {
  const [isDesktop, setIsDesktop] = useState(() =>
    typeof window !== 'undefined' ? window.innerWidth >= 768 : false
  )

  useEffect(() => {
    const mq = window.matchMedia('(min-width: 768px)')
    const onChange = (e) => setIsDesktop(e.matches)
    setIsDesktop(mq.matches)
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])

  return isDesktop
}

export default function ListingSheet({ listing, open, onOpenChange }) {
  const { t } = useTranslation()
  const isDesktop = useIsDesktop()

  if (!listing) return null

  const categoryMeta = CATEGORIES[listing.category] || { color: '#2563eb' }
  const title = listing.title_mr || listing.title
  const costKey =
    listing.cost === 'free'
      ? 'listing.free'
      : listing.cost === 'paid'
        ? 'listing.paid'
        : 'listing.unknownCost'

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent
        side={isDesktop ? 'right' : 'bottom'}
        className="max-h-[85dvh] md:max-h-full overflow-y-auto p-5"
      >
        <SheetHeader className="p-0 pr-8 text-left space-y-2">
          <div className="flex flex-wrap items-center gap-1.5">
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
          <SheetTitle className="text-lg font-bold leading-snug">
            {title}
          </SheetTitle>
          {listing.title_mr && listing.title && listing.title_mr !== listing.title && (
            <SheetDescription className="text-xs text-muted-foreground">
              {listing.title}
            </SheetDescription>
          )}
        </SheetHeader>

        <div className="space-y-4 mt-2">
          <div className="space-y-2 text-sm">
            <div className="flex items-start gap-2">
              <MapPin className="h-4 w-4 shrink-0 mt-0.5 text-muted-foreground" aria-hidden="true" />
              <div>
                <span className="font-medium">{t('listing.area')}:</span>{' '}
                <span>{listing.area}</span>
                {listing.venue && (
                  <p className="text-muted-foreground text-xs mt-0.5">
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

          <div className="flex flex-col gap-2 pt-2">
            <a
              href={getListingRedirectUrl(listing.id, 'registration')}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex w-full items-center justify-center gap-2 min-h-[44px] px-4 py-2.5 rounded-md bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
              aria-label={`${t('listing.register')} — ${title}`}
            >
              <span>{t('listing.register')}</span>
              <ExternalLink className="h-4 w-4 shrink-0" aria-hidden="true" />
            </a>

            <div className="flex items-center justify-between gap-2 pt-1">
              {listing.source_url && (
                <a
                  href={getListingRedirectUrl(listing.id, 'source')}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 min-h-[44px] px-2 text-xs text-muted-foreground hover:text-foreground underline"
                >
                  <span>{t('listing.source')}</span>
                  <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              )}

              <Link
                to={`/community/${listing.id}`}
                className="inline-flex items-center gap-1 min-h-[44px] px-2 text-xs text-muted-foreground hover:text-foreground underline ml-auto"
              >
                <Share2 className="h-3.5 w-3.5" aria-hidden="true" />
                <span>{t('listing.viewDetails')}</span>
              </Link>
            </div>
          </div>
        </div>
      </SheetContent>
    </Sheet>
  )
}
