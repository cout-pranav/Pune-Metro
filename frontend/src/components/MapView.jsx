import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { useMemo } from 'react'
import { useTranslation } from 'react-i18next'
import { MapContainer, Marker, TileLayer } from 'react-leaflet'
import MapController from '@/components/MapController'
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

export default function MapView({ listings = [], mapTarget = null, onSelectListing }) {
  const { t } = useTranslation()

  const iconsByCategory = useMemo(() => {
    const map = {}
    for (const [key, meta] of Object.entries(CATEGORIES)) {
      map[key] = createCategoryIcon(meta.color)
    }
    return map
  }, [])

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
      <MapController mapTarget={mapTarget} />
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
            title={title}
            eventHandlers={{
              click: () => {
                if (onSelectListing) onSelectListing(listing)
              },
            }}
          />
        )
      })}
    </MapContainer>
  )
}
