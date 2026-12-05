import axios from 'axios'

export const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

export async function fetchHealth() {
  const { data } = await api.get('/health')
  return data
}

export async function fetchCategories() {
  const { data } = await api.get('/categories')
  return data
}

export async function fetchListings(params = {}) {
  const { data } = await api.get('/listings', { params })
  return data
}

export async function fetchListingById(id) {
  const { data } = await api.get(`/listings/${id}`)
  return data
}

export function getListingRedirectUrl(id, target = 'registration') {
  return `/api/listings/${encodeURIComponent(id)}/redirect?target=${encodeURIComponent(target)}`
}

export async function searchListings(query) {
  const { data } = await api.post('/search', { query })
  return data
}

export async function transcribeAudio(audioBlob, filename = 'recording.webm') {
  const formData = new FormData()
  formData.append('audio', audioBlob, filename)
  const { data } = await api.post('/voice/transcribe', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}
