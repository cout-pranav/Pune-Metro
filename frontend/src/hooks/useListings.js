import { useQuery } from '@tanstack/react-query'
import { fetchListings } from '@/lib/api'

export function useListings({ categories = [] } = {}) {
  const sortedCategories = [...categories].sort()

  return useQuery({
    queryKey: ['listings', { categories: sortedCategories }],
    queryFn: () => {
      const params =
        sortedCategories.length > 0
          ? { categories: sortedCategories.join(',') }
          : {}
      return fetchListings(params)
    },
    staleTime: 5 * 60 * 1000,
  })
}
