import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useLocation } from 'react-router'
import { toast } from 'sonner'
import AppHeader from '@/components/AppHeader'
import InterestChips from '@/components/InterestChips'
import ListingSheet from '@/components/ListingSheet'
import MapView from '@/components/MapView'
import ResultSummary from '@/components/ResultSummary'
import SearchBar from '@/components/SearchBar'
import { Skeleton } from '@/components/ui/skeleton'
import { useListings } from '@/hooks/useListings'
import { useSearch } from '@/hooks/useSearch'

const STORAGE_KEY = 'sahabhag_selected_categories'

function loadStoredCategories() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

export default function HomePage() {
  const { t } = useTranslation()
  const location = useLocation()

  const [selectedCategories, setSelectedCategories] = useState(loadStoredCategories)
  const [queryText, setQueryText] = useState('')
  const [searchResult, setSearchResult] = useState(null)
  const [mapTarget, setMapTarget] = useState(null)
  const [activeListing, setActiveListing] = useState(null)

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(selectedCategories))
    } catch {
      // ignore storage errors
    }
  }, [selectedCategories])

  // Support "View on map" navigation from CommunityPage
  useEffect(() => {
    const focused = location.state?.focusListing
    if (focused) {
      setActiveListing(focused)
      setMapTarget({
        type: 'point',
        center: [focused.lat, focused.lng],
        zoom: 15,
      })
    }
  }, [location.state])

  const {
    data: listingsData,
    isLoading,
    isError,
  } = useListings({ categories: selectedCategories })

  useEffect(() => {
    if (isError) {
      toast.error(t('status.error'))
    }
  }, [isError, t])

  const searchMutation = useSearch({
    onSuccess: (data) => {
      setSearchResult(data)
      if (data.filters?.categories?.length) {
        setSelectedCategories(data.filters.categories)
      }
      if (data.map_target) {
        setMapTarget(data.map_target)
      }
    },
    onError: () => {
      toast.error(t('search.error'))
    },
  })

  const handleChipChange = (nextCategories) => {
    setSelectedCategories(nextCategories)
    if (searchResult) {
      setSearchResult(null)
      setQueryText('')
      setMapTarget(null)
    }
  }

  const handleClearSearch = () => {
    setSearchResult(null)
    setQueryText('')
    setMapTarget(null)
  }

  const displayedListings = searchResult
    ? (searchResult.items ?? [])
    : (listingsData?.items ?? [])

  const isBusy = isLoading && !searchResult

  return (
    <div className="flex flex-col h-dvh w-full bg-background text-foreground">
      <a
        href="#map-region"
        className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:top-2 focus:left-2 focus:px-4 focus:py-2 focus:rounded-md focus:bg-primary focus:text-primary-foreground"
      >
        {t('app.skipToMap')}
      </a>

      <AppHeader count={displayedListings.length} isLoading={isBusy} />

      <div className="flex-1 min-h-0 flex flex-col lg:flex-row">
        <aside className="shrink-0 lg:w-96 border-b lg:border-b-0 lg:border-r bg-background p-3 sm:p-4 flex flex-col gap-3 z-10">
          <SearchBar
            value={queryText}
            onChange={setQueryText}
            onSubmit={(q) => searchMutation.mutate(q)}
            isPending={searchMutation.isPending}
          />

          <InterestChips
            selected={selectedCategories}
            onChange={handleChipChange}
          />

          {searchResult && (
            <ResultSummary
              summaryMr={searchResult.summary_mr}
              count={displayedListings.length}
              onClear={handleClearSearch}
            />
          )}

          {!isBusy && !isError && displayedListings.length === 0 && (
            <div
              role="status"
              className="rounded-lg border border-dashed p-4 text-center text-sm text-muted-foreground"
            >
              {t('status.empty')}
            </div>
          )}
        </aside>

        <main id="map-region" className="relative flex-1 min-h-0 w-full">
          {isBusy ? (
            <div className="h-full w-full p-4">
              <Skeleton className="h-full w-full rounded-lg" />
            </div>
          ) : (
            <MapView
              listings={displayedListings}
              mapTarget={mapTarget}
              onSelectListing={(listing) => setActiveListing(listing)}
            />
          )}
        </main>
      </div>

      <ListingSheet
        listing={activeListing}
        open={Boolean(activeListing)}
        onOpenChange={(open) => {
          if (!open) setActiveListing(null)
        }}
      />
    </div>
  )
}
