import { useEffect } from 'react'
import { useMap } from 'react-leaflet'

export default function MapController({ mapTarget }) {
  const map = useMap()

  useEffect(() => {
    if (!mapTarget) return

    if (mapTarget.type === 'bounds' && Array.isArray(mapTarget.bounds)) {
      map.flyToBounds(mapTarget.bounds, {
        padding: [40, 40],
        duration: 0.9,
      })
    } else if (Array.isArray(mapTarget.center)) {
      map.flyTo(mapTarget.center, mapTarget.zoom ?? 14, {
        duration: 0.9,
      })
    }
  }, [map, mapTarget])

  return null
}
