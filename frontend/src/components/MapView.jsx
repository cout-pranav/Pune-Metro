import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { ExternalLink } from 'lucide-react'
import { useMemo } from 'react'
import { useTranslation } from 'react-i18next'
import { MapContainer, Marker, Popup, TileLayer } from 'react-leaflet'
import { Badge } from '@/components/ui/badge'
import { CATEGORIES } from '@/lib/categories'

const PUNE_CENTER = [18.5204, 73.8567]
const PUNE_MAX_BOUNDS = [
  [18.4, 73.7],
  [18.75, 74.05],
]

function createCategoryIcon(color) {
  return L.divIcon({
    className: 'sahabhag-pin',
    html: `<span style="display:block;width:18px;height:18px;border-radius:9999px;background:${color};border:3px solid #ffffff;box-shadow:0 2px 6px rgba(0,0,0,0.35);"></span>`,
    iconSize: [18, 18],
    iconAnchor: [9, 9],
    popupAnchor: [0, -10],
  })
}

export default function MapView({ listings = [], onSelectListing }) {
  const { t } = useTranslation()

  const iconsByCategory = useMemo(() => {
    const map = {}
    for (const [key, meta] of Object.entries(CATEGORIES)) {
      map[key] = createCategoryIcon(meta.color)
    }
    return map
  }, [])

  const costLabelKey = (cost) => {
    if (cost === 'free') return 'listing.free'
    if (cost === 'paid') return 'listing.paid'
    return 'listing.unknownCost'
  }

  return (
    <MapContainer
      center={PUNE_CENTER}
      zoom={11}
      minZoom={10}
      maxBounds={PUNE_MAX_BOUNDS}
      maxBoundsViscosity={1.0}
      className="h-full w-full z-0"
      aria-label={t('app.name')}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {listings.map((listing) => {
        const categoryMeta = CATEGORIES[listing.category] || { color: '#2563eb' }
        const icon = iconsByCategory[listing.category] || createCategoryIcon(categoryMeta.color)
        const title = listing.title_mr || listing.title

        return (
          <Marker
            key={listing.id}
            position={[listing.lat, listing.lng]}
            icon={icon}
            eventHandlers={{
              click: () => {
                if (onSelectListing) onSelectListing(listing)
              },
            }}
          >
            <Popup maxWidth={280} minWidth={220}>
              <div className="space-y-2 text-sm leading-snug">
                <div className="flex items-start justify-between gap-2">
                  <h2 className="font-semibold text-foreground text-base leading-tight">
                    {title}
                  </h2>
                </div>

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
                  <Badge variant="outline">{t(costLabelKey(listing.cost))}</Badge>
                </div>

                <div className="text-xs text-muted-foreground space-y-0.5">
                  <p>
                    <span className="font-medium text-foreground">{t('listing.area')}:</span>{' '}
                    {listing.area}
                    {listing.venue ? ` — ${listing.venue}` : ''}
                  </p>
                  {listing.schedule && (
                    <p>
                      <span className="font-medium text-foreground">
                        {t('listing.schedule')}:
                      </span>{' '}
                      {listing.schedule}
                    </p>
                  )}
                </div>

                {listing.description && (
                  <p className="text-xs text-muted-foreground line-clamp-3">
                    {listing.description}
                  </p>
                )}

                <a
                  href={listing.registration_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex w-full items-center justify-center gap-1.5 min-h-[44px] px-3 py-2 rounded-md bg-primary text-primary-foreground text-xs font-medium hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
                  aria-label={`${t('listing.register')} — ${title}`}
                >
                  <span>{t('listing.register')}</span>
                  <ExternalLink className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                </a>
              </div>
            </Popup>
          </Marker>
        )
      })}
    </MapContainer>
  )
}
