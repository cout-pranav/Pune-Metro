import { useMutation } from '@tanstack/react-query'
import { searchListings } from '@/lib/api'

export function useSearch(options = {}) {
  return useMutation({
    mutationFn: (query) => searchListings(query),
    ...options,
  })
}
